"""THE CONVERSATION IS CACHED AS IT GROWS, AND THE TURN SAYS HOW LONG IT TOOK.
Run: python3 tests/assist_turn_speed_bench.py

17 Sep 2026, register 484. Dave: "everything is taking so long, this needs to be
a lot quicker -- it sometimes gets up to 7-8 steps then does something then
voice comes like 10 seconds later saying what it did."

TWO THINGS, AND THE SECOND ONE IS WHY THIS BUILD IS SMALL.

1. NOTHING IN CORE HAS EVER RECORDED HOW LONG A TURN TAKES. Not the rounds, not
   the wait on the model, not the time in tools. So every answer about speed --
   including any I might give -- was a guess. It is measured now, and printed
   once per turn to the add-on log: how long, never what was said.

2. A TURN THAT USES TOOLS IS NOT ONE REQUEST. It is up to _MAX_TOOL_ROUNDS of
   them, each carrying the whole conversation so far plus the last round's tool
   results. A5 cache-marked the two STATIC blocks -- the tool list and the
   doctrine -- and nothing after them. So from round two on, every one of those
   growing tool results was re-read at full price and full time-to-first-token.
   One rolling breakpoint on the newest message fixes that: round N reads what
   round N-1 wrote out of the cache. The API documents this exact pattern for
   this exact shape, and the breakpoint moves forward by itself.

WHAT THIS BUILD DOES NOT CLAIM: a number of seconds. The rounds are sequential
calls to a model and that is what dominates a long turn; caching cuts what each
round re-reads, not how many there are. The log line is how we find out which
of the two to attack next, FROM DAVE'S OWN BOX rather than from my opinion.

PINNED:
 1. the rolling breakpoint is on the LAST block of the NEWEST message
 2. it MOVES as the conversation grows -- every round, not just the first
 3. THE STORED CONVERSATION IS NEVER MARKED. A cache marker is a fact about
    one request; the session history outlives the request
 4. three breakpoints of the four allowed, so this cannot break a request
 5. the odd shapes cannot throw -- empty, a bare string, an empty block list
 6. the stopwatch records rounds, model time, tool time and cache tokens
 7. it is stamped on EVERY way out of the loop, including running out of steps
 8. and the turn's words are never in it
"""
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_speed_")

from proos import assist as A                                    # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


def marks(x, n=0):
    """Every cache_control anywhere inside a request payload."""
    if isinstance(x, dict):
        n += 1 if "cache_control" in x else 0
        for v in x.values():
            n = marks(v, n)
    elif isinstance(x, list):
        for v in x:
            n = marks(v, n)
    return n


if not hasattr(A, "_with_cache_tail"):            # the OLD file runs RED
    A._with_cache_tail = lambda m: m


def tailmark(msgs):
    """The breakpoint on the newest message's last block, or None. Written to
    survive the OLD file, which hands back a message whose content is a bare
    string -- a bench that CRASHES against the previous build proves nothing;
    it has to FAIL against it, check by check."""
    try:
        return msgs[-1]["content"][-1].get("cache_control")
    except Exception:                                            # noqa: BLE001
        return None

# -- 1 . THE MARKER GOES ON THE NEWEST MESSAGE, AND ONLY THE COPY ----------
MSGS = [
    {"role": "user", "content": "turn the office music down"},
    {"role": "assistant", "content": [{"type": "tool_use", "id": "t1", "name": "x", "input": {}}]},
    {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "t1", "content": "ok"}]},
]
import copy                                                      # noqa: E402
KEEP = copy.deepcopy(MSGS)
OUT = A._with_cache_tail(MSGS)
check("the newest message's last block carries the breakpoint",
      tailmark(OUT), {"type": "ephemeral"})
check("  ...and it is the ONLY one in the conversation", marks(OUT), 1)
check("THE STORED CONVERSATION IS NOT MARKED", MSGS, KEEP)
check("  ...not even the block the marker went on",
      "cache_control" in (MSGS[-1]["content"][-1] or {}), False)
check("  ...and the untouched messages are not copied needlessly",
      OUT[0] is MSGS[0] and OUT[1] is MSGS[1])

# -- 2 . THE ODD SHAPES CANNOT THROW --------------------------------------
# This runs on every round of every turn. A crash here would take out Assist
# entirely, so the shapes that are not a list of blocks are pinned as
# behaviour rather than left to luck.
check("a first turn whose content is a bare string is still marked",
      tailmark(A._with_cache_tail([{"role": "user", "content": "hello"}])),
      {"type": "ephemeral"})
check("  ...and the caller's string is left alone",
      [{"role": "user", "content": "hello"}][0]["content"], "hello")
check("no messages at all is no marker", A._with_cache_tail([]), [])
check("an empty block list is handed back untouched",
      marks(A._with_cache_tail([{"role": "user", "content": []}])), 0)
check("a block that is not an object is handed back untouched",
      marks(A._with_cache_tail([{"role": "user", "content": ["raw"]}])), 0)

# -- 3 . DRIVEN: THE MARKER MOVES, ROUND BY ROUND -------------------------
# The whole point. A breakpoint that is written once and never moves leaves
# every later round re-reading the rounds after it.
SENT = []


class FakeRunner:
    def __init__(self):
        self.actions, self.trace, self.timing = [], [], None

    def run(self, name, args):
        self.trace.append({"tool": name, "kind": "read"})
        return {"ok": True, "padding": "x" * 200}


def fake_http(url, body, headers):
    SENT.append(copy.deepcopy(body))
    n = len(SENT)
    if n < 3:                                    # two rounds of tool calls
        return {"content": [{"type": "tool_use", "id": "c%d" % n,
                             "name": "home_status", "input": {}}],
                "stop_reason": "tool_use",
                "usage": {"cache_read_input_tokens": 1000 * n,
                          "cache_creation_input_tokens": 50}}
    return {"content": [{"type": "text", "text": "The office is quieter now."}],
            "stop_reason": "end_turn",
            "usage": {"cache_read_input_tokens": 9000, "cache_creation_input_tokens": 7}}


# RE-PINNED WITH CAUSE, REGISTER 487, AND THE GATE WAS RIGHT TO STOP THE BUILD.
# The provider round is READ AS IT ARRIVES now (_http_stream_claude), so a bench
# that replaced _http_json no longer replaced anything -- it reached the real
# network and came back 401 Unauthorized. That failure was the truth: the thing
# under test had moved. The fake goes on the streaming reader, whose signature
# carries one extra argument (on_text, the hook that starts the home's voice on
# the first sentence), and the RETURN SHAPE IS IDENTICAL -- which is the point
# of register 487's design and is worth a bench of its own.
_real_http, _real_tools = A._http_json, A._claude_tools
_real_stream = getattr(A, "_http_stream_claude", None)
A._http_json = fake_http


def _fake_stream(url, body, headers, on_text=None):
    """The streaming reader, faked. Same return shape as _http_json ever had --
    that equivalence is what lets everything above it stay unchanged."""
    return fake_http(url, body, headers)


if _real_stream is not None:
    A._http_stream_claude = _fake_stream
# The real _claude_tools marks its LAST tool (A5). The fake must do the same,
# or the breakpoint budget below is counted against a fiction. That the real
# one really does it is pinned separately, straight from the source.
A._claude_tools = lambda runner: [{"name": "home_status", "description": "d",
                                   "input_schema": {"type": "object"},
                                   "cache_control": {"type": "ephemeral"}}]
runner = FakeRunner()
reply, full = A._chat_claude({"model": "m", "api_key": "k"}, "DOCTRINE", "context",
                             [{"role": "user", "content": "turn the office down"}], runner)
A._http_json, A._claude_tools = _real_http, _real_tools

check("the turn answered", reply, "The office is quieter now.")
check("  ...over three rounds", len(SENT), 3)
check("the loop ran at all against this build", len(SENT) >= 1)
for i, body in enumerate(SENT):
    check("round %d marks its newest message, and only that one" % (i + 1),
          marks(body["messages"]), 1)
    check("  ...round %d's marker is on the LAST message" % (i + 1),
          marks(body["messages"][-1]), 1)
check("THE MARKER MOVED -- each round marks a later message than the last",
      [len(b["messages"]) for b in SENT], [1, 3, 5])
check("the static breakpoints are still there beside it",
      marks(SENT[-1]["system"]) + marks(SENT[-1]["tools"]), 2)
check("  ...and the real tool list is what marks its last tool",
      'ts[-1] = {**ts[-1], "cache_control": {"type": "ephemeral"}}' in
      open(os.path.join(HERE, "..", "proos", "assist.py"), encoding="utf-8").read())
check("  ...three of the four the API allows, never more",
      max(marks(b) for b in SENT), 3)

# -- 4 . AND NOTHING THE MODEL SEES CHANGED -------------------------------
# A cache marker must not alter the conversation itself. Strip the markers
# back off and what is sent has to be exactly what was stored.
def bare(x):
    if isinstance(x, dict):
        return {k: bare(v) for k, v in x.items() if k != "cache_control"}
    if isinstance(x, list):
        return [bare(v) for v in x]
    return x


SENT_LAST = bare(SENT[-1]["messages"])
check("what the model is sent is the conversation, marker aside",
      SENT_LAST, bare(full[:len(SENT_LAST)]))
check("  ...all of it, not a window onto the end of it", len(SENT_LAST), 5)
check("THE STORED SESSION CARRIES NO MARKERS AT ALL", marks(full), 0)

# -- 5 . THE STOPWATCH ----------------------------------------------------
T = runner.timing
check("the turn was timed", isinstance(T, dict))
T = T if isinstance(T, dict) else {}      # the OLD file times nothing: FAIL, never crash
check("  ...the rounds are counted", T.get("rounds"), 3)
check("  ...the wait on the model is recorded", "model_ms" in T)
check("  ...the time in tools is recorded separately", "tool_ms" in T)
check("  ...and the total is at least the two of them",
      T.get("total_ms", 0) >= T.get("model_ms", 0) + T.get("tool_ms", 0) - 2)
check("  ...what came from cache is recorded", T.get("cache_read"), 1000 + 2000 + 9000)
check("  ...and what was written to it", T.get("cache_written"), 50 + 50 + 7)
check("  ...with the model that answered", T.get("model"), "m")
# THE SAME LAW THE VOICE JOURNAL FOLLOWS: how much, never what.
check("NOT ONE WORD OF THE TURN IS IN THE TIMING",
      any("office" in str(v).lower() for v in T.values()), False)

# -- 6 . EVERY WAY OUT OF THE LOOP IS STAMPED -----------------------------
# Including the one that matters most for speed: running out of rounds. An
# unstamped exit is a turn that took forever and left no trace of it.
SRC = open(os.path.join(HERE, "..", "proos", "assist.py"), encoding="utf-8").read()
BODY = SRC[SRC.index("def _chat_claude("):SRC.index("_OPENAI_RESPONSES")]
# RE-PINNED WITH CAUSE, REGISTER 491. There is a FOURTH way out of
# _chat_claude now -- the turn budget, the outer wall on a runaway -- and an
# exit without a stamp is a turn that took forever and left no trace of having
# done so, which is precisely the exit where the trace matters most. The count
# is four exits plus the definition itself ("def _stamp()").
check("the stopwatch is stamped on every exit from the loop",
      BODY.count("_stamp()"), 5)
check("  …including the turn that ran out of TIME rather than steps",
      "_stamp()\n            return _ran_out(runner, _partial, why=\"time\")" in BODY)
# RE-PINNED with cause, 1.0.1084 (citation links leave the sentence: the plain answer goes through _unlink) — re-made
# 4 Nov 2026 after the cloud copy was lost. The rule is the same: the stopwatch is stamped before the plain answer leaves.
check("  ...on the plain answer", "_stamp()\n            return _unlink(runner, text.strip())" in BODY)
check("  ...on the round that ran out of room mid tool call",
      "_stamp()\n            return (text.strip()" in BODY)
check("  ...including running out of steps",
      "_stamp()\n    return _ran_out(" in BODY)

runner2 = FakeRunner()
_spin = lambda *a, **k: {"content": [{"type": "tool_use", "id": "z",
                                     "name": "home_status", "input": {}}],
                         "stop_reason": "tool_use", "usage": {}}
A._http_json = _spin
if _real_stream is not None:
    A._http_stream_claude = _spin
A._claude_tools = lambda r: []
A._chat_claude({"model": "m", "api_key": "k"}, "D", "c",
               [{"role": "user", "content": "go"}], runner2)
A._http_json, A._claude_tools = _real_http, _real_tools
check("a turn that runs out of steps is still timed",
      (runner2.timing or {}).get("rounds"), A._MAX_TOOL_ROUNDS)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

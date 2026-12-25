"""THE ANSWER IS READ AS IT ARRIVES, AND THE VOICE STARTS BEFORE IT ENDS.
Run: python3 tests/assist_streams_and_speaks_early_bench.py

Register 487, 17 Sep 2026. Stage 2 of the plan of 17 Sep. Dave: "it sometimes
gets up to 7-8 steps then does something then voice comes like 10 seconds later
saying what it did."

NOTHING IN CORE STREAMED. _http_json called r.read() and did not return until
the whole reply had landed, so the earliest moment ProOS could know ANY of its
answer was the moment it knew ALL of it. Then four more hops ran, in order,
after the work was already done: the page posted the text, Core asked the engine
to render a file, Core downloaded it, the page played it.

Now: Core reads the provider's event stream, and the moment the answer's first
complete sentence exists it starts the home's voice on that sentence. On the
direct path (register 486) the whole answer is one sentence and is known the
instant the room is switched, so the voice starts in the same breath. By the
time the page asks for it, it is a cache read rather than a render.

PINNED:
 1. the stream is accumulated into exactly the shape the loop already handled --
    content, stop_reason, usage -- so nothing above it knows the difference
 2. a tool call's arguments arrive as PARTIAL JSON and are parsed once, whole
 3. a half-written sentence is never spoken
 4. text that arrives BEFORE a tool call is the model thinking out loud, and
    the voice is never started on it
 5. the lead is per ROUND, not per turn -- otherwise a preamble takes the head
    start and the real answer, five rounds later, gets none
 6. and it is CAPPED, so a long turn cannot spend the home's voice on thinking
 7. a lead the reply does not actually begin with is DROPPED, never spoken
 8. the audio is never made twice for the same words
 9. a head start that failed is not a silent answer -- the page is told
10. and with no head start at all, everything behaves exactly as it did
"""
import json
import os
import sys
import tempfile
import time

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_stream_")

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


HAVE = hasattr(A, "_http_stream_claude")
check("Core can read a reply as it arrives", HAVE)
if not HAVE:                       # the OLD file: fail every check, never crash
    A._http_stream_claude = lambda *a, **k: {"content": [], "stop_reason": None,
                                             "usage": {}}
    A._first_sentence = lambda t: None
    A._fire_prerender = lambda t: None
    A.set_prerender = lambda fn: None


def sse(events):
    return b"".join(("event: %s\ndata: %s\n\n" % (e["type"], json.dumps(e))).encode()
                    for e in events)


class _Resp:
    def __init__(self, b):
        self.b = b

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def __iter__(self):
        return iter([ln + b"\n" for ln in self.b.split(b"\n")])


def drive(events, on_text=None):
    A.urllib.request.urlopen = lambda req, timeout=None: _Resp(sse(events))
    return A._http_stream_claude("https://x/y", {"model": "m"}, {}, on_text=on_text)


# ── 1 · THE STREAM BECOMES THE SHAPE THE LOOP ALREADY HANDLED ────────────────
LEAD = "The Family Room amplifier is offline and has been since 6:12 this morning."
REST = " Everything else in that room answered normally."
EV = [{"type": "message_start",
       "message": {"usage": {"input_tokens": 10, "cache_read_input_tokens": 900}}},
      {"type": "ping"},
      {"type": "content_block_start", "index": 0, "content_block": {"type": "text", "text": ""}}]
for chunk in (LEAD[:30], LEAD[30:], REST):
    EV.append({"type": "content_block_delta", "index": 0,
               "delta": {"type": "text_delta", "text": chunk}})
EV += [{"type": "content_block_stop", "index": 0},
       {"type": "content_block_start", "index": 1,
        "content_block": {"type": "tool_use", "id": "t1", "name": "home_status", "input": {}}},
       {"type": "content_block_delta", "index": 1,
        "delta": {"type": "input_json_delta", "partial_json": '{"area'}},
       {"type": "content_block_delta", "index": 1,
        "delta": {"type": "input_json_delta", "partial_json": '_id":"family_room"}'}},
       {"type": "content_block_stop", "index": 1},
       {"type": "message_delta", "delta": {"stop_reason": "tool_use"},
        "usage": {"output_tokens": 42}},
       {"type": "message_stop"}]

SEEN = []
R = drive(EV, on_text=lambda t: SEEN.append(t))


def blk(i):
    """The OLD file returns no blocks at all. A bench that CRASHES against the
    previous build proves nothing -- it has to fail, check by check."""
    try:
        return R["content"][i] or {}
    except Exception:                                            # noqa: BLE001
        return {}


check("the text block is whole again", blk(0).get("text"), LEAD + REST)
check("the tool call is there beside it", blk(1).get("name"), "home_status")
check("  …and its arguments came as PARTIAL json, parsed once and whole",
      blk(1).get("input"), {"area_id": "family_room"})
check("the stop reason is carried", R["stop_reason"], "tool_use")
check("  …and the usage, for the stopwatch and the cache count",
      (R["usage"].get("cache_read_input_tokens"), R["usage"].get("output_tokens")),
      (900, 42))
check("a ping is not an event that means anything", len(R["content"]), 2)

# ── 2 · A HALF-WRITTEN SENTENCE IS NEVER SPOKEN ──────────────────────────────
check("a complete sentence is a sentence",
      A._first_sentence("The Kitchen is off now, and the lights are out."),
      "The Kitchen is off now, and the lights are out.")
check("  …half of one is not", A._first_sentence("The Family Room amp is off"), None)
check("  …and a fragment too short to be worth a seam is not",
      A._first_sentence("Yes."), None)
check("  …a question counts, it is still a whole thought",
      bool(A._first_sentence("Did you mean the Family Room or the Family Room TV?")))
check("nothing at all is not a sentence", A._first_sentence(""), None)
check("  …and neither is nothing", A._first_sentence(None), None)

# ── A FULL STOP IS NOT ALWAYS THE END OF A THOUGHT (register 488) ────────────
# "I spoke to Mr. Smith about the amplifier" split after "Mr." and would have
# said those three words aloud and then started again mid-name. The length
# floor alone cannot catch that; the word in front of the stop is looked at.
check("an abbreviation is not the end of a sentence",
      A._first_sentence("I spoke to Mr. Smith about the amplifier. It is fine."),
      "I spoke to Mr. Smith about the amplifier.")
check("  …nor an initial", A._first_sentence("Ask R. J. Neill about it. He knows."),
      "Ask R. J. Neill about it.")
check("  …nor a decimal point",
      A._first_sentence("The amp went off at 6.12 this morning. It is back."),
      "The amp went off at 6.12 this morning.")
check("a brisk opener IS a sentence, and is worth saying first",
      A._first_sentence("Both are off. And here is why."), "Both are off.")
check("  …which the first draft's floor of 25 characters silently threw away",
      A._SENT_MIN <= 13)
check("a fragment too short on its own does not stop a later one qualifying",
      A._first_sentence("Yes. The Kitchen is off."), "Yes. The Kitchen is off.")

# ── 3 · THE VOICE IS NEVER STARTED ON THE MODEL THINKING OUT LOUD ────────────
# Text that arrives before a tool call is a preamble. It is handed to on_text
# only while the round has produced no tool call.
AFTER = []
EV2 = [{"type": "message_start", "message": {"usage": {}}},
       {"type": "content_block_start", "index": 0,
        "content_block": {"type": "tool_use", "id": "t", "name": "home_status", "input": {}}},
       {"type": "content_block_stop", "index": 0},
       {"type": "content_block_start", "index": 1, "content_block": {"type": "text", "text": ""}},
       {"type": "content_block_delta", "index": 1,
        "delta": {"type": "text_delta", "text": "This text follows a tool call. It should never be spoken."}},
       {"type": "content_block_stop", "index": 1},
       {"type": "message_delta", "delta": {"stop_reason": "tool_use"}, "usage": {}},
       {"type": "message_stop"}]
drive(EV2, on_text=lambda t: AFTER.append(t))
check("once a tool call has started, no text reaches the voice", AFTER, [])

# ── 4 · THE LEAD IS PER ROUND, AND CAPPED ────────────────────────────────────
SRC = open(os.path.join(HERE, "..", "proos", "assist.py"), encoding="utf-8").read()
BODY = SRC[SRC.index("def _chat_claude("):SRC.index("_OPENAI_RESPONSES")]
check("a new round may start a new voice", '_lead["text"] = None' in BODY)
def _order(a, b):
    """a appears before b. Missing is not an ordering, it is a failure -- and it
    must read as one rather than raising, so the OLD file fails check by check."""
    ia, ib = BODY.find(a), BODY.find(b)
    return ia >= 0 and ib >= 0 and ia < ib


check("  …because a preamble must not keep the head start from the answer",
      _order('_lead["text"] = None', "_http_stream_claude"))
check("and the number of voices one turn may start is capped",
      "_LEAD_MAX" in BODY and '_lead["fired"] >= _LEAD_MAX' in BODY)

# ── 5 · A LEAD THE REPLY DOES NOT BEGIN WITH IS DROPPED ──────────────────────
CHAT = SRC[SRC.index("def chat("):]
check("a lead that drifted from the reply is never handed to the page",
      "if _lead and not reply.startswith(_lead):" in CHAT)
check("  …and what is handed over is named for what it is",
      '"speak_lead"' in CHAT)

# ── 6 · THE DIRECT PATH STARTS THE VOICE WHEN IT ACTS ────────────────────────
check("the direct path starts the voice on its own answer",
      "_fire_prerender(reply)" in CHAT)
# REGISTER 498 RE-PINNED THIS CHECK RATHER THAN DELETING IT. It used to read
# '"speak_lead": reply' -- a byte pattern, and the byte changed. THE RULE IT WAS
# PROTECTING SURVIVES: the direct path starts the voice on its own answer, and
# the page is told which sentence that is so the answer is never rendered twice.
# What 498 added is that when the act-time confirmation IS that same sentence --
# which on this road it always is, one phrasebook, register 489 -- the page is
# told to say nothing at the end instead. THE HEAD START IS NOT LOST: it is
# collected by the line that speaks at the moment the lights move, off the same
# cache entry, because it is the same string.
check("  …and hands that answer over as the lead, unless it would be said twice",
      '"speak_lead": None if _suppress else reply' in CHAT)
check("  …and BOTH roads tell the page whether it was already said aloud",
      CHAT.count('"speak_suppress"'), 2)

# ── 7 · FIRING THE VOICE CAN NEVER BREAK A TURN ──────────────────────────────
FIRED = []
A.set_prerender(lambda t: FIRED.append(t))
A._fire_prerender("The Kitchen is off.")
check("the renderer is called with the sentence", FIRED, ["The Kitchen is off."])


def _boom(t):
    raise RuntimeError("the voice engine is not there")


A.set_prerender(_boom)
A._fire_prerender("anything")
check("a renderer that throws does NOT break the turn", True)
A.set_prerender(None)
A._fire_prerender("anything")
check("  …and with no renderer at all, nothing happens and nothing fails", True)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

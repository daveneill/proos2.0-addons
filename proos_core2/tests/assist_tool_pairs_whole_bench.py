"""A CALL AND ITS RESULTS TRAVEL TOGETHER, OR NEITHER STAYS.
Run: python3 tests/assist_tool_pairs_whole_bench.py

15 Sep 2026, register 467. Dave, on 1.0.658 — the timeouts gone, a long turn
run through to a real answer — typed "okay" and got: "I couldn't reach my
assistant service just then." The box said why:

    provider HTTP 400 … messages.16: `tool_use` ids were found without
    `tool_result` blocks immediately after: toolu_01HT7hPn…

HIS "okay" WAS NEVER READ. The conversation's own record was broken, so the
whole thing was refused before the question in it was looked at — and it would
have been refused for every message after that too, until the rolling window
happened to scroll past the damage.

HOW THE PAIR CAME APART. Every stored turn holds "I called this tool" and
"here is what it answered", and they must travel together. _chat_claude asked
the provider's stop_reason whether a tool was wanted. That question and "is
there a tool call in this message?" disagree in exactly ONE case: the reply ran
into max_tokens PART-WAY THROUGH writing a tool call. The content then holds a
tool_use while the stop_reason says max_tokens — so it returned, having already
stored an assistant message whose call had nothing behind it. Dave's previous
turn was a long one, which is precisely when a round runs into the cap.

AND _safe_trim COULD NOT SAVE IT. That function exists for this exact failure —
its own comment says the session is otherwise "bricked" — but it guarded only
the HEAD of the window, on the reading that a slice can only orphan the front.
The orphan was at the BACK.

DAVE: "it's supposed to be exactly like you, so why don't you have this issue?"
It is the same model; it is the harness around it that differs. Mine decides by
what is IN the message, never commits half a pair, and compacts rather than
cuts. Rules 1 and 2 below are Core's harness being made to match. (Cutting
versus compacting is named, not built — Dave's ruling to make.)

DRIVEN (the real functions; the provider faked):
 1. the branch is taken on the CONTENT, not on why the reply stopped
 2. a round that hit the cap mid-call stores NOTHING half-written, runs
    nothing half-written, and says so plainly
 3. _safe_trim guards BOTH ENDS and the middle — and keeps a whole exchange
    whichever provider's shape it is in
 4. a normal tool round is completely unchanged
"""
from __future__ import annotations

import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_pairs_"))

from proos import assist  # noqa: E402

PASS = 0
FAIL = []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  %s  wanted %r got %r" % (name, want, got))


# ── the provider, faked: a scripted list of replies ─────────────────────────
class FakeRunner:
    def __init__(self):
        self.ran = []
        self.trace = []
        self.actions = []

    def run(self, name, args):
        self.ran.append(name)
        return {"ok": True, "name": name}


def drive(replies):
    """Run _chat_claude against a scripted provider. Returns (reply, messages,
    which tools actually ran)."""
    seq = list(replies)
    runner = FakeRunner()

    def fake_http(url, payload, headers):
        return seq.pop(0)

    real_http, real_tools, real_sys = assist._http_json, assist._claude_tools, assist._claude_system
    real_stream = getattr(assist, "_http_stream_claude", None)
    assist._http_json = fake_http
    # REGISTER 487: the round is streamed now. Same return shape, one extra
    # argument on the way in.
    if real_stream is not None:
        assist._http_stream_claude = lambda u, b, h, on_text=None: fake_http(u, b, h)
    assist._claude_tools = lambda r: []
    assist._claude_system = lambda d, c: "sys"
    try:
        reply, msgs = assist._chat_claude(
            {"model": "claude-opus-5", "api_key": "k"}, "doc", "ctx",
            [{"role": "user", "content": "schedule channels at 6pm"}], runner)
    finally:
        assist._http_json, assist._claude_tools, assist._claude_system = real_http, real_tools, real_sys
        if real_stream is not None:
            assist._http_stream_claude = real_stream
    return reply, msgs, runner.ran


CALL = {"type": "tool_use", "id": "toolu_1", "name": "area_control", "input": {"area": "family_room"}}
SAID = {"type": "text", "text": "Reading the room now."}

# ── 1 & 2 · THE ROUND THAT RAN OUT OF ROOM ──────────────────────────────────
reply, msgs, ran = drive([
    {"content": [SAID, CALL], "stop_reason": "max_tokens"},
])
check("a call cut off at the cap is NOT run", ran, [])
check("  …and nothing half-written is stored",
      any(isinstance(m.get("content"), list)
          and any(b.get("type") == "tool_use" for b in m["content"]) for m in msgs), False)
check("  …the record is left whole — the question and nothing else",
      [m["role"] for m in msgs], ["user"])
check("  …and the turn says plainly that it ran out of room",
      "ran out of room" in reply)
check("  …keeping whatever it had managed to say", reply.startswith("Reading the room now."))

# THE PROOF THAT IT WAS THE STOP REASON, NOT THE CALL. The very same message
# with the normal stop_reason still works exactly as it always did.
reply, msgs, ran = drive([
    {"content": [SAID, CALL], "stop_reason": "tool_use"},
    {"content": [{"type": "text", "text": "Done — 6pm it is."}], "stop_reason": "end_turn"},
])
check("the same message with the normal stop reason runs the tool", ran, ["area_control"])
check("  …and stores the call WITH its results",
      [m["role"] for m in msgs], ["user", "assistant", "user", "assistant"])
check("  …the results sitting immediately behind the call",
      msgs[2]["content"][0]["type"], "tool_result")
check("  …and the answer comes back", reply, "Done — 6pm it is.")

# A PLAIN answer cut off at the cap is still a whole message — it goes in.
reply, msgs, ran = drive([
    {"content": [{"type": "text", "text": "The Family Room has four devi"}],
     "stop_reason": "max_tokens"},
])
check("a plain answer that ran long is still stored and served",
      ([m["role"] for m in msgs], reply),
      (["user", "assistant"], "The Family Room has four devi"))

# ── 3 · _safe_trim GUARDS BOTH ENDS ─────────────────────────────────────────
U = {"role": "user", "content": "hello"}
A = {"role": "assistant", "content": "hi"}
CCALL = {"role": "assistant", "content": [{"type": "tool_use", "id": "t1", "name": "x", "input": {}}]}
CRES = {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "t1", "content": "{}"}]}
OCALL = {"role": "assistant", "content": None,
         "tool_calls": [{"id": "c1", "type": "function", "function": {"name": "x", "arguments": "{}"}},
                        {"id": "c2", "type": "function", "function": {"name": "y", "arguments": "{}"}}]}
ORES1 = {"role": "tool", "tool_call_id": "c1", "content": "{}"}
ORES2 = {"role": "tool", "tool_call_id": "c2", "content": "{}"}


def roles(ms):
    return [m["role"] for m in ms]


# THE FAULT ITSELF: a window ending on a call whose results were never written,
# with the next question already behind it. This is Dave's session.
poisoned = [U, A, CCALL, U]
check("the orphan at the BACK is removed — the fault Dave hit",
      assist._safe_trim(poisoned, 24), [U, A, U])
check("  …and an orphan at the FRONT still is, as it always was",
      assist._safe_trim([CRES, U, A], 24), [U, A])
check("  …and one in the MIDDLE, wherever the cut landed",
      assist._safe_trim([U, CCALL, U, A], 24), [U, U, A])
check("a whole exchange is kept, untouched",
      assist._safe_trim([U, CCALL, CRES, A], 24), [U, CCALL, CRES, A])
# THE SHAPE TRAP: Claude answers a round in ONE message, OpenAI writes one per
# call. A rule that assumed either shape would throw the other's away.
check("the other provider's whole exchange survives too — one result per call",
      assist._safe_trim([U, OCALL, ORES1, ORES2, A], 24), [U, OCALL, ORES1, ORES2, A])
check("  …and its orphaned call goes",
      roles(assist._safe_trim([U, OCALL], 24)), ["user"])
# THE HALF-ANSWERED CALL. A message can ask for three tools at once; a window
# holding it with only two answers behind it is refused exactly like one with
# none, and the provider names the id it is missing. So the pairing is checked
# BY ID. (This case was found by this bench, on its first run.)
check("a call with only SOME of its answers behind it is not kept",
      roles(assist._safe_trim([U, OCALL, ORES1], 24)), ["user"])
check("  …and the same call with ALL of them is",
      roles(assist._safe_trim([U, OCALL, ORES2, ORES1], 24)),
      ["user", "assistant", "tool", "tool"])
check("the slice still happens — this is still a rolling window",
      len(assist._safe_trim([U] * 40, 24)), 24)
check("a plain conversation is never touched",
      assist._safe_trim([U, A, U, A], 24), [U, A, U, A])
check("  …and rubbish in the store cannot crash a turn",
      assist._safe_trim([None, U, "nonsense", A], 24), [U, A])

# ── 4 · THE RULE IS READ OFF THE CONTENT, IN BOTH PROVIDERS ─────────────────
SRC = open(os.path.join(ROOT, "proos", "assist.py"), encoding="utf-8").read()
cl = SRC[SRC.index("def _chat_claude("):SRC.index("_OPENAI_RESPONSES =")]
check("the Claude branch is taken on the content",
      "calls = [b for b in content if b.get(\"type\") == \"tool_use\"]" in cl
      and "if not calls:" in cl)
check("  …and stop_reason is only ever asked about the cap",
      cl.count('resp.get("stop_reason")'), 1)
check("  …that being the one question it can answer",
      'resp.get("stop_reason") == "max_tokens"' in cl)
op = SRC[SRC.index("def _chat_openai("):SRC.index("def _room_vol_targets(")]
check("the other provider's branch was always taken on the content",
      "if not calls:" in op)
check("  …and it appends the results in the same round it stores the call",
      op.index('stored.append({"role": "tool"') > op.index("for c in calls:"))

print("\n%d checks passed, %d failed%s" % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

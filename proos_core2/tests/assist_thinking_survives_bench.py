"""THE MODEL'S THINKING IS PART OF THE MESSAGE.
Run: python3 tests/assist_thinking_survives_bench.py

Register 492, 17 Sep 2026. Dave, on 1.0.681, on his own box: every request came
back "I couldn't reach my assistant service just then."

THE ADD-ON LOG SAID EXACTLY WHAT IT WAS:

    [assist] provider error: provider HTTP 400: invalid_request_error —
    messages.3.content.0.thinking: each thinking block must contain thinking

REGISTER 487'S STREAMING READER DROPPED TWO DELTA TYPES. It accumulated
text_delta and input_json_delta and silently ignored thinking_delta and
signature_delta — both of which the API documentation lists, and both of which I
read and did not handle. So every thinking block was rebuilt EMPTY. The first
round was fine, because nothing sends an assistant message back on the first
round. The SECOND round sent it back, and the API refused it.

WHICH MEANS EVERY TURN THAT USED A TOOL DIED ON ITS SECOND ROUND — that is,
every turn that does anything. Only the direct path (register 486) still worked,
because it never reaches the model at all, and Dave's phrase happened to miss
its grammar.

AND THE DAMAGE OUTLIVED THE FIX. A session is kept across restarts (register
426), so the empty blocks already written to disk would have gone on being sent
back after the reader was mended — every existing conversation refusing every
message until its window happened to roll past the damage. That is the bricked
session of register 467 in a new costume, and it is healed here rather than
waited out.

PINNED:
 1. thinking_delta is accumulated, and the block is whole again
 2. so is the signature, which a thinking block is not valid without
 3. text and tool arguments still work beside it, in any order
 4. a message with an EMPTY thinking block is healed on its way through
 5. the healing DROPS the empty block rather than inventing one — a thinking
    block's content and signature are the model's, not Core's
 6. a REAL thinking block is never touched
 7. and a message is never emptied by the healing
"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_think_")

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


HAVE = hasattr(A, "_no_empty_thinking")
check("a poisoned session can be healed at all", HAVE)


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


def drive(events):
    A.urllib.request.urlopen = lambda req, timeout=None: _Resp(sse(events))
    return A._http_stream_claude("https://x/y", {"model": "m"}, {})


def blk(r, i):
    try:
        return r["content"][i] or {}
    except Exception:                                            # noqa: BLE001
        return {}


# ── 1 · THE BLOCK IS WHOLE AGAIN ────────────────────────────────────────────
THINK = "The office light is light.office_lamp, and it is on."
SIG = "EqQBCgIYAhIM1gbcDa9GJwZA2b3hGgxBdjrkzLoky3dl1pkiMOYds"
EV = [{"type": "message_start", "message": {"usage": {}}},
      {"type": "content_block_start", "index": 0,
       "content_block": {"type": "thinking", "thinking": ""}},
      {"type": "content_block_delta", "index": 0,
       "delta": {"type": "thinking_delta", "thinking": THINK[:22]}},
      {"type": "content_block_delta", "index": 0,
       "delta": {"type": "thinking_delta", "thinking": THINK[22:]}},
      {"type": "content_block_delta", "index": 0,
       "delta": {"type": "signature_delta", "signature": SIG}},
      {"type": "content_block_stop", "index": 0},
      {"type": "content_block_start", "index": 1,
       "content_block": {"type": "tool_use", "id": "t1", "name": "area_control", "input": {}}},
      {"type": "content_block_delta", "index": 1,
       "delta": {"type": "input_json_delta", "partial_json": '{"area_id":"office"}'}},
      {"type": "content_block_stop", "index": 1},
      {"type": "message_delta", "delta": {"stop_reason": "tool_use"}, "usage": {}},
      {"type": "message_stop"}]
R = drive(EV)
check("the thinking block is rebuilt from its deltas", blk(R, 0).get("thinking"), THINK)
check("  …and it is NOT empty, which is what the API refused",
      bool(str(blk(R, 0).get("thinking") or "").strip()))
check("  …the signature rides with it, because the block is invalid without one",
      blk(R, 0).get("signature"), SIG)
check("  …and it is still a thinking block", blk(R, 0).get("type"), "thinking")
check("the tool call beside it is untouched", blk(R, 1).get("input"),
      {"area_id": "office"})

# Text after thinking, which is the ordinary shape of a final answer.
EV2 = [{"type": "message_start", "message": {"usage": {}}},
       {"type": "content_block_start", "index": 0,
        "content_block": {"type": "thinking", "thinking": ""}},
       {"type": "content_block_delta", "index": 0,
        "delta": {"type": "thinking_delta", "thinking": "Working it out."}},
       {"type": "content_block_stop", "index": 0},
       {"type": "content_block_start", "index": 1, "content_block": {"type": "text", "text": ""}},
       {"type": "content_block_delta", "index": 1,
        "delta": {"type": "text_delta", "text": "The Office light is off."}},
       {"type": "content_block_stop", "index": 1},
       {"type": "message_delta", "delta": {"stop_reason": "end_turn"}, "usage": {}},
       {"type": "message_stop"}]
R2 = drive(EV2)
check("thinking then text: both survive",
      (blk(R2, 0).get("thinking"), blk(R2, 1).get("text")),
      ("Working it out.", "The Office light is off."))

# ── 2 · THE SESSIONS ALREADY ON DISK ARE HEALED ─────────────────────────────
# This is the half that matters on the day. The reader is mended, but a session
# is kept across restarts, so the empty blocks already written would go on being
# sent back — every existing conversation refusing every message until its
# window happened to roll past the damage.
POISONED = [
    {"role": "user", "content": "turn office light off"},
    {"role": "assistant", "content": [
        {"type": "thinking", "thinking": "", "signature": ""},
        {"type": "tool_use", "id": "t1", "name": "area_control", "input": {}}]},
    {"role": "user", "content": [
        {"type": "tool_result", "tool_use_id": "t1", "content": "ok"}]},
    {"role": "assistant", "content": [
        {"type": "thinking", "thinking": "   "},
        {"type": "text", "text": "Done."}]},
]
import copy                                                      # noqa: E402
KEEP = copy.deepcopy(POISONED)
HEALED = A._safe_trim(POISONED, 24)


def empties(msgs):
    return sum(1 for m in msgs if isinstance(m.get("content"), list)
               for b in m["content"] if isinstance(b, dict)
               and b.get("type") == "thinking"
               and not str(b.get("thinking") or "").strip())


def has(msgs, kind):
    return any(b.get("type") == kind for m in msgs
               if isinstance(m.get("content"), list) for b in m["content"]
               if isinstance(b, dict))


check("a poisoned session really did have empty thinking blocks", empties(KEEP), 2)
check("HEALED: not one empty thinking block survives", empties(HEALED), 0)
check("  …whitespace-only counts as empty, because the API counts it so",
      empties(HEALED), 0)
check("  …the tool call survived", has(HEALED, "tool_use"))
check("  …the answer survived", has(HEALED, "text"))
check("  …the tool result survived", has(HEALED, "tool_result"))
check("  …and every message is still there", len(HEALED), len(KEEP))
check("the stored list handed in is not mutated", POISONED, KEEP)

# ── 3 · IT DROPS, IT DOES NOT INVENT ────────────────────────────────────────
# A thinking block's content and its signature are the model's. Core making one
# up would be a forged signature on the model's own reasoning.
import inspect                                                   # noqa: E402
if not hasattr(A, "_no_empty_thinking"):     # the OLD file: fail, never crash
    A._no_empty_thinking = lambda m: m
SRC = inspect.getsource(A._no_empty_thinking)
check("the healing never writes a thinking block",
      '"thinking":' in SRC and 'b["thinking"] =' in SRC, False)
check("  …it only drops", "kept = [b for b in c" in SRC)

# ── 4 · A REAL THINKING BLOCK IS NEVER TOUCHED ──────────────────────────────
GOOD = [{"role": "assistant", "content": [
    {"type": "thinking", "thinking": "A real thought.", "signature": SIG},
    {"type": "text", "text": "hi"}]}]
OUT = A._safe_trim(copy.deepcopy(GOOD), 24)
check("a real thinking block is kept, word for word",
      OUT[0]["content"][0].get("thinking"), "A real thought.")
check("  …with its signature", OUT[0]["content"][0].get("signature"), SIG)
check("  …and the message object is not needlessly rebuilt",
      A._no_empty_thinking(GOOD[0]) is GOOD[0])

# ── 5 · IT CANNOT THROW ON THE WAY THROUGH ──────────────────────────────────
# _safe_trim runs on every turn, on both the load and the save side. A crash
# here would take out Assist entirely.
for odd in ({"role": "user", "content": "plain text"},
            {"role": "assistant", "content": []},
            {"role": "assistant", "content": [None, "raw", 7]},
            {"role": "assistant"},
            {}):
    check("odd shape does not throw: %r" % (odd,),
          isinstance(A._no_empty_thinking(odd), dict))
check("a message of ONLY an empty thinking block is left alone, never emptied",
      A._no_empty_thinking(
          {"role": "assistant", "content": [{"type": "thinking", "thinking": ""}]}
      )["content"] != [])

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

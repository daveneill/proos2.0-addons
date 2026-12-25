"""A cut tool result SAYS it was cut — Assist never reasons from a silent half.
Run: python3 tests/assist_truncation_marker_bench.py

STAGE 6 BUILD 1 (16 Aug 2026). The audit: "tool results are silently cut
at 8,000 characters (assist.py:3116) — the model reasons from a broken
half-house with no marker anything is missing." Both provider paths did
`json.dumps(out)[:8000]`: a raw slice that (a) drops arbitrary tail
content with no sign it existed, and (b) can cut mid-token, handing the
model unparseable JSON. A device absent from a truncated room list reads
exactly like a device absent from the HOME — silence presented as
evidence, inside the assistant's own eyes.

THE RULE: the cap stays (a full-house dump can flood the context — the
cap was never the lie; the silence was), but a cut result DECLARES
itself: a parseable envelope stating that it is partial, both sizes, and
that absence from it is not absence from the home.

DRIVEN — the real _tool_payload:
 1. a small result passes through verbatim, byte for byte
 2. an oversized result arrives as PARSEABLE JSON that declares the
    truncation, states kept and original sizes, and carries the partial
 3. the envelope's instruction says absence here is not absence there
 4. the cap itself is unchanged (~8000): honesty did not open the flood
 5. SOURCE PIN: no bare silent slice survives in either provider path —
    both run through the one helper
"""
import json
import os
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import assist                                        # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


fn = getattr(assist, "_tool_payload", None)      # absent pre-fix -> red

# 1 · a small result passes through verbatim
small = {"ok": True, "rooms": ["Bedroom", "Study"]}
check("a small result passes through verbatim",
      fn(small) if fn else None, json.dumps(small))

# 2 · an oversized result declares itself, parseably
big = {"devices": [{"n": i, "name": "device_%04d" % i} for i in range(600)]}
raw = json.dumps(big)
payload = fn(big) if fn else "null"
try:
    env = json.loads(payload)
except Exception:
    env = None
check("an oversized result is still PARSEABLE JSON (a raw slice is not)",
      isinstance(env, dict))
env = env if isinstance(env, dict) else {}
check("  …and DECLARES the truncation", env.get("proos_truncated"), True)
note = str(env.get("note") or "")
check("  …stating the original size so the scale of the cut is known",
      str(len(raw)) in note)
check("  …and carrying the partial content",
      bool(env.get("partial")) and str(env.get("partial")).startswith(raw[:50]))

# 3 · the instruction: absence here is not absence there
check("the envelope says absence from the cut is NOT absence from the home",
      "not" in note.lower() and ("absen" in note.lower()
                                 or "missing" in note.lower()))

# 4 · the cap is unchanged — honesty did not open the flood
check("the cap is still ~8000 (the cap was never the lie)",
      getattr(assist, "_TOOL_RESULT_CAP", None), 8000)
check("  …and an oversized payload stays near the cap, never the full dump",
      fn is not None and len(payload) < 9500)

# 5 · SOURCE PIN: no silent slice survives
src = open(os.path.join(HERE, "..", "proos", "assist.py"),
           encoding="utf-8").read()
# CODE only — the deletion note quotes the old slice, and a record of a
# dead slice must never read as a dead slice (the standing rule).
import re                                                        # noqa: E402
src_code = re.sub(r"^\s*#.*$", "", src, flags=re.M)
bare = src_code.count("json.dumps(out)[:8000]")
check("no bare silent slice survives in any provider path (found %d)" % bare,
      bare, 0)
check("  …both provider paths run through the one helper",
      src.count("_tool_payload(out)") >= 2)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

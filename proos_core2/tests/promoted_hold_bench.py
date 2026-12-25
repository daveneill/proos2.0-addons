"""The anti-flap HOLD, driven. Run: python3 tests/promoted_hold_bench.py

AUDIT FINDING A-4 (15 Aug 2026). `hold_promoted()` is the mechanism that stops a
confirmed activity flapping back to "The TV is on" when the traffic witness dips
for a sweep. Dave, 7 Aug, watching it flap:

    "Watching Apple TV" <-> "The TV is on" as the traffic witness dipped and
    recovered.

The hold was built to fix that, and **nothing drove it**. A regression here shows
up as a room dropping its verdict mid-film — precisely the failure the hold
exists to prevent, and precisely the kind of thing that makes an owner distrust
his own product.

This bench CALLS `ctlbridge.hold_promoted()` and `promote_external_inference()`.
No source text is read.

THE RULES PINNED
----------------
 1. a confirmed promotion latches, and is published
 2. the witness dipping (no promotion this sweep) while the display is LIT
    keeps the held activity — the blip never drops it
 3. a DIFFERENT activity being confirmed replaces the latch
 4. the display going off releases the latch, back to the honest device fact
 5. once released, a dip does NOT resurrect it
 6. promotion itself is EVIDENCE-GATED: an external room is only promoted when
    the inference is verified AND corroborated — never on inference alone
"""
import os
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))

from proos.ctlbridge import hold_promoted, promote_external_inference  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


# ── the hold ───────────────────────────────────────────────────────────────
mem = {}

s, l = hold_promoted(mem, "watch_apple_tv", "Watch Apple TV", True)
check("a confirmed promotion is published", (s, l),
      ("watch_apple_tv", "Watch Apple TV"))
check("  …and latches into memory", mem.get("ext", {}).get("state"),
      "watch_apple_tv")

# the witness dips: no promotion this sweep, display still lit
s, l = hold_promoted(mem, None, None, True)
check("THE BLIP: witness dips, display lit -> the activity HOLDS",
      (s, l), ("watch_apple_tv", "Watch Apple TV"))

# it holds across repeated dips, not just one
for _ in range(5):
    s, l = hold_promoted(mem, None, None, True)
check("  …and keeps holding across repeated dips", s, "watch_apple_tv")

# a DIFFERENT activity confirmed replaces it
s, l = hold_promoted(mem, "watch_shield", "Watch Shield", True)
check("a different confirmed activity replaces the held one",
      (s, l), ("watch_shield", "Watch Shield"))

# display goes off -> release
s, l = hold_promoted(mem, None, None, False)
check("the display going off RELEASES the hold", (s, l), (None, None))
check("  …and the latch is dropped", "ext" in mem, False)

# once released, a dip must not resurrect it
s, l = hold_promoted(mem, None, None, True)
check("after release, a dip does not resurrect the old activity",
      (s, l), (None, None))

# a room that was never confirmed holds nothing
mem2 = {}
s, l = hold_promoted(mem2, None, None, True)
check("a room never confirmed holds nothing", (s, l), (None, None))


# ── the gate in front of it: promotion must be EARNED ──────────────────────
# promote_external_inference(state, external, inferred, verified, evidence)
p = promote_external_inference("on", True, "watch_apple_tv", True, "traffic")
check("verified + traffic corroboration -> promoted", p, "watch_apple_tv")

p = promote_external_inference("on", True, "watch_apple_tv", False, "traffic")
check("NOT verified -> not promoted (a claim must be earned)", p, None)

p = promote_external_inference("on", True, None, True, "traffic")
check("no inference to promote -> nothing", p, None)

p = promote_external_inference("off", True, "watch_apple_tv", True, "traffic")
check("a dark room is never promoted", p, None)

p = promote_external_inference("on", False, "watch_apple_tv", True, "traffic")
check("a COMMANDED room is not promoted — it already knows what it started",
      p, None)

p = promote_external_inference("on", True, "watch_apple_tv", True, "display")
check("display power ALONE does not name an activity — it only proves the "
      "screen is lit", p, None)

p = promote_external_inference("on", True, "listen_spotify", True, "traffic")
check("only a WATCH activity is promoted this way; audio has its own path",
      p, None)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

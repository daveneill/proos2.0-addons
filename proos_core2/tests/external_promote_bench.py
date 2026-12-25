"""Evidence-gated inference promotion — run: python3 tests/external_promote_bench.py

Dave, 7 Aug (live Bedroom): the verdict read state on / external, inference
watch_apple_tv VERIFIED, evidence traffic @10.65 — the box KNEW it was the Apple
TV and could see it genuinely playing — yet the homeowner line said "The TV is
on". The 2 Aug reset retired UN-backed inference from the homeowner state; this
narrow gate lets a verified inference speak ONLY when a TRAFFIC witness
corroborates real playback (the witness doctrine raising the ceiling). Anything
less stays the honest device fact.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos.ctlbridge import promote_external_inference as P     # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


# 1. THE BEDROOM CASE: external on + verified inference + traffic -> name it
check("external on + verified watch_apple_tv + traffic -> promote",
      P("on", True, "watch_apple_tv", True, "traffic"), "watch_apple_tv")
check("watch_shield likewise (brand-agnostic)",
      P("on", True, "watch_shield_2", True, "traffic"), "watch_shield_2")

# 2. NO WITNESS -> stay honest ('The TV is on')
check("verified but NO evidence -> None", P("on", True, "watch_apple_tv", True, None), None)
check("verified but evidence is DISPLAY (readback, not trusted) -> None",
      P("on", True, "watch_apple_tv", True, "display"), None)

# 3. UNVERIFIED inference -> None (even with traffic, it must be verified)
check("unverified inference -> None", P("on", True, "watch_apple_tv", False, "traffic"), None)

# 4. COMMANDED (not external) -> None (cmdstate already names commanded rooms)
check("commanded room (external False) -> None",
      P("on", False, "watch_apple_tv", True, "traffic"), None)

# 5. not an 'on' room -> None
check("off room -> None", P("off", True, "watch_apple_tv", True, "traffic"), None)
check("a commanded activity state (not bare 'on') -> None",
      P("watch_apple_tv", True, "watch_apple_tv", True, "traffic"), None)

# 6. inference isn't a watch_ activity -> None (music/idle/junk never promote)
check("music inference -> None", P("on", True, "playing", True, "traffic"), None)
check("None inference -> None", P("on", True, None, True, "traffic"), None)

# ── ANTI-FLAP HOLD: once confirmed, hold through witness blips ──────────────
from proos.ctlbridge import hold_promoted as H                  # noqa: E402

m = {}
check("confirmed -> latch + publish the activity",
      H(m, "watch_apple_tv", "Watch Apple TV", True), ("watch_apple_tv", "Watch Apple TV"))
check("witness blip (no promote) but display on -> HOLD, no flap",
      H(m, None, None, True), ("watch_apple_tv", "Watch Apple TV"))
check("still held after several blips",
      H(m, None, None, True), ("watch_apple_tv", "Watch Apple TV"))
check("a DIFFERENT activity confirmed -> supersedes the hold",
      H(m, "watch_shield_2", "Watch Shield", True), ("watch_shield_2", "Watch Shield"))
check("display goes OFF -> release (drop back to the device fact)",
      H(m, None, None, False), (None, None))
check("…and the latch is cleared", m.get("ext"), None)
check("never confirmed -> nothing to hold", H({}, None, None, True), (None, None))

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

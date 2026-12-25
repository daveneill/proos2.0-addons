"""
Session-stability bench — run: python3 tests/sessmon_bench.py

MOTIVATING FAILURE (recorder, 2 Aug 2026): the Family Room Apple TV's
entity dropped idle->off within SECONDS of hands-off all day (14:42:22
idle -> 14:42:44 off — 22 seconds), and the Shield's session flapped in
3-second blips (7 cycles 14:38-14:54). Dave: "we need to focus on the
actual devices and their reliability — Apple TV dropping info etc and it
being able to reload the integration."

PINS REWRITTEN 16 Aug 2026 (Stage 3 build 2, Core 1.0.444), not weakened.
This bench's drop transitions used "off" — under Dave's actual-state
ruling a person's power-off is a healthy reading, never a failure, so a
DROP is now a transition to LINK-LOST states only (unavailable/unknown/
absent — states no remote control causes). The 22-second phantom-off case
this file was written for is reassigned to the frozen-session check,
where the witness's traffic is the evidence. The mechanics pinned here
(rolling window, ageing, threshold, heal cooldown) are unchanged; only
the transition vocabulary moved. See sessmon_link_drop_bench.py for the
new law driven both ways.

RULES PINNED
------------
1. A DROP is a transition from alive (on/playing/paused/idle) to a
   LINK-LOST state (unavailable/unknown/absent). Dead->alive is a
   recovery, not a drop. A power-off is neither.
2. UNSTABLE = >= THRESHOLD drops inside the rolling WINDOW. Old drops
   age out; a device that settles stops being unstable.
3. The reload heal is COOLED DOWN per entity — a flapping device can
   never trigger reload storms.
4. Pure and mem-driven: nothing here touches HA.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from proos.sessmon import (observe, drop_count, unstable,     # noqa: E402
                           heal_due, WINDOW_S, THRESHOLD,
                           RELOAD_COOLDOWN_S)

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(f"{name}: wanted {want!r} got {got!r}")
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


E = "media_player.family_room_atv"
T0 = 1000000.0

# ── 1. drops are alive->dead only ──────────────────────────────────────────
mem = {}
observe(mem, E, "idle", T0)
ev = observe(mem, E, "unavailable", T0 + 22)      # link lost
check("alive->link-lost counts as a drop", ev, "drop")
ev = observe(mem, E, "idle", T0 + 60)
check("dead->alive is a recovery, not a drop", ev, "recover")
ev = observe(mem, E, "idle", T0 + 90)
check("no transition, no event", ev, None)
ev = observe(mem, E, "unavailable", T0 + 120)
check("second collapse counts again", ev, "drop")
check("drop count is accurate", drop_count(mem, E, T0 + 121), 2)

# ── 2. unstable at the threshold, settles as drops age out ─────────────────
mem = {}
t = T0
for i in range(THRESHOLD):
    observe(mem, E, "idle", t)
    observe(mem, E, "unavailable", t + 5)
    t += 60
check("threshold drops inside the window -> unstable",
      unstable(mem, E, t), True)
check("  drops age out of the rolling window",
      unstable(mem, E, t + WINDOW_S + 10), False)

mem = {}
observe(mem, E, "idle", T0)
observe(mem, E, "unavailable", T0 + 5)
check("one drop is life, not instability", unstable(mem, E, T0 + 6), False)

# ── 3. heal cooldown: no reload storms ─────────────────────────────────────
mem = {}
check("first heal is due", heal_due(mem, E, T0), True)
check("  immediately after, it is not", heal_due(mem, E, T0 + 60), False)
check("  due again after the cooldown",
      heal_due(mem, E, T0 + RELOAD_COOLDOWN_S + 1), True)

# ── 4. unavailable counts as dead too ──────────────────────────────────────
mem = {}
observe(mem, E, "playing", T0)
ev = observe(mem, E, "unavailable", T0 + 10)
check("alive->unavailable is a drop", ev, "drop")

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

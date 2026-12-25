"""A certification is EARNED — the badge can never outrun the record again.
Run: python3 tests/certification_truth_bench.py

STAGE 5 BUILD 4 (16 Aug 2026). The audit: four integrations certified
beyond their evidence, and the generator making real decisions off the
badge (Display On waits on a state the record says cannot be trusted):

  apple_tv         — certified `reliable_state` while the product's own
                     record documents Companion flakiness everywhere: the
                     traffic-witness option exists BECAUSE its sessions
                     drop ("Apple TV Companion flakiness", config.yaml);
                     the two-signal system exists because its state lies;
                     the input map exists because "an Apple TV that
                     falsely reports 'off'" (dashboard) is normal.
  samsungtv_smart  — certified `reliable_state` while the watcher's own
                     doctrine says "integration state lags, goes stale,
                     or settles to 'off' within seconds of a real
                     outage", and the Frame's art-mode makes even
                     on/off ambiguous (A-8, D-2 history).
  androidtv_remote — certified `reliable_state` while the display-input
                     map exists because a Shield "mis-reports its own
                     power" (dashboard), and its sleep path needed the
                     paired-remote resolution because ids lie.
  heos             — certified `reliable_state` while the record shows
                     media_pause/media_play_pause both 500 live, and it
                     stops to 'idle' instead of pausing.

All four are DEMOTED to compatible — still usable, still commissioned,
still monitored; just no longer wearing a claim the record contradicts.
sonos and denonavr keep the badge: nothing in the record contradicts
their reporting. Proving any of the four back UP is an on-box
capability validation plus Dave's approval, not an edit to a set.

RULES DRIVEN / PINNED:
 1. the four are compatible, not certified
 2. none of them claims reliable_state (the generator's Display On for a
    Samsung panel now uses the honest warm-up delay, not a wait on a
    state the record distrusts)
 3. sonos / denonavr keep their earned badges
 4. THE STANDING LAW, machine-checked: every certified integration meets
    REQUIRED_CAPABILITIES for its role — "certified beyond evidence"
    structurally cannot ship again
 5. no orphan capability claims: only certified integrations carry
    validated-capability entries
"""
import os
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import discovery as d                              # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


DEMOTED = ["apple_tv", "samsungtv_smart", "androidtv_remote", "heos"]

# 1-2 · the four are compatible and claim no reliable_state
for i in DEMOTED:
    check("%s is COMPATIBLE — usable, monitored, not badge-certified" % i,
          d.tier(i), "compatible")
    check("  …and claims no reliable_state anywhere",
          d.has_capability(i, "reliable_state"), False)

# 3 · the earned badges stay
for i in ["sonos", "denonavr"]:
    check("%s keeps its earned certification" % i, d.tier(i), "certified")

# 4 · THE STANDING LAW: certified => meets the role bar, machine-checked
bad = []
for i in sorted(d.CERTIFIED_INTEGRATIONS):
    role = d.device_class(i)
    req = d.REQUIRED_CAPABILITIES.get(role, set())
    have = set(d.CERTIFIED_CAPABILITIES.get(i, set()))
    if not req or not req.issubset(have):
        bad.append("%s(%s)" % (i, role))
check("every certified integration MEETS its role's bar  %s" % (bad or ""),
      bad, [])

# 5 · no orphan capability claims
orphans = sorted(set(d.CERTIFIED_CAPABILITIES) - set(d.CERTIFIED_INTEGRATIONS))
check("no capability claims outside the certified set  %s" % (orphans or ""),
      orphans, [])

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

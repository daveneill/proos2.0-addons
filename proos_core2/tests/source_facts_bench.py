"""
Source-facts bench — run: python3 tests/source_facts_bench.py

THE CONTRACT THIS PINS (Dave, 2 Aug 2026 — a same-day withdrawal)
-----------------------------------------------------------------
CEC one-touch-play is a FEATURE, not a fault: "a Shield or any media player
turning on and starting the TV is no different from using the native remote,
so it's not an issue and should not be reported as one." The correct
handling is the external_control JOURNAL line (information in the logs,
shipped in ctlbridge) — NOTHING in Prepare ever advises disabling it.

RULES PINNED
------------
1. No committed source ever produces a CEC-wake entry in a room's Prepare
   output — any display, any room shape.
2. SOURCE_FACTS stays an EMPTY mechanism: future GENUINE source facts may
   use it; CEC behaviour never returns to it.
3. The display audit is unaffected either way.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from proos import prepare                                      # noqa: E402
from proos.prepare import audit_room                           # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(f"{name}: wanted {want!r} got {got!r}")
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


SHIELD = "media_player.family_room_shield_2"
ATV = "media_player.family_room_atv"
TV = "media_player.family_room_tv"

REC = {"name": "Family Room", "area_id": "family_room", "committed": True,
       "display": TV, "sources": [SHIELD, ATV], "audio": [], "speakers": [],
       "meta": {TV: {"integration": "samsungtv_smart"},
                SHIELD: {"integration": "androidtv_remote"},
                ATV: {"integration": "apple_tv"}}}
SNAP = {TV: {"state": "on", "attributes": {}},
        SHIELD: {"state": "off", "attributes": {}},
        ATV: {"state": "off", "attributes": {}}}


def cec_checks(audit):
    return [c for c in audit.get("checks") or []
            if "cec" in str(c.get("id", "")).lower()]


# ── 1. CEC is a feature: never a Prepare entry, anywhere ───────────────────
a = audit_room(REC, SNAP, {"data": {}, "options": {}})
check("no CEC entries for a full AV room", cec_checks(a), [])
a = audit_room(dict(REC, meta={**REC["meta"], TV: {"integration": "webostv"}}),
               SNAP, None)
check("no CEC entries with a factless display either", cec_checks(a), [])
a = audit_room(dict(REC, display=None, sources=[SHIELD]), SNAP, None)
check("no CEC entries in a display-less room", cec_checks(a), [])

# ── 2. the table is an empty mechanism, kept for genuine facts only ────────
check("SOURCE_FACTS ships empty", prepare.SOURCE_FACTS, {})
check("the machinery still exists for future genuine facts",
      callable(getattr(prepare, "_source_checks", None)), True)
check("  and yields nothing today", prepare._source_checks(REC, SNAP), [])

# ── 3. display audit unaffected ────────────────────────────────────────────
a = audit_room(REC, SNAP, {"data": {"is_frame_tv": True}, "options": {}})
check("display checks still audit normally",
      len(a.get("checks") or []) > 0, True)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

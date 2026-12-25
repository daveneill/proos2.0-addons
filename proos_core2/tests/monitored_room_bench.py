"""A MONITORED room publishes. Run: python3 tests/monitored_room_bench.py

MOTIVATING FAILURE (Dave, 4 Aug 2026, live, after the factory reset):
"Monitored devices that were in a room were still to show in media page
etc but no activities" — and they showed nothing. Measured on the box the
same hour: **not one `sensor.proos_activity_*` entity existed.** Only
`sensor.proos_home_summary`.

CAUSE: `_sweep_rooms` opened with

    if not (rec and rec.get("committed")):
        continue

so a room with members but no commission published NOTHING — and, worse,
a room that was never committed has no project record at all, so it was
not even in the loop to be skipped.

That silently voided two of Dave's own rulings:
  * 2 Aug — "devices may be ADDED to rooms without being committed —
    monitoring is membership, commissioning earns activities."
  * 3 Aug — "committed is activities; anything assigned to the room is in
    the room." Implemented by publishing `assigned{}` ON THE VERDICT
    SENSOR, which for these rooms does not exist. The rule was
    unreachable for exactly the rooms it was written for.

RULES PINNED
------------
* a room with assigned media members publishes, committed or not
* a MONITORED room never claims an activity — on/off + device truth only
  (the `awareness_mode: monitor` shape, already sanctioned 2 Aug)
* it publishes NO devices{} — that map is the COMMITTED record's contract
* assigned{} carries the members with real states; dead states are out
* a room with nothing assigned publishes nothing (no empty chrome)
* committed rooms are untouched (Room Status Spec §4 regression gate)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from proos import ctlbridge                                  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


TV = "media_player.family_room_tv"
ATV = "media_player.family_room_apple_tv"
SON = "media_player.family_room_sonos"
LIGHT = "light.family_room_lamp"

ms = getattr(ctlbridge, "monitored_state", None)
check("monitored_state() exists (a monitored room can be computed)",
      callable(ms), True)
if not callable(ms):
    print(f"\n{PASS} checks passed, {len(FAIL)} failed")
    sys.exit(1)

SNAP = {TV: {"state": "on"}, ATV: {"state": "off"},
        SON: {"state": "playing"}, LIGHT: {"state": "on"}}

st, asn = ms([TV, ATV, SON, LIGHT], SNAP)
check("a room with a lit member is ON", st, "on")
check("…and every media member rides assigned{}",
      sorted(asn), sorted([TV, ATV, SON]))
check("…a light is never a media member", LIGHT in asn, False)
check("…assigned carries each member's own state", asn[TV]["state"], "on")
check("…including a member that is off (it is still IN the room)",
      asn[ATV]["state"], "off")

# ALL DARK -> off
st2, asn2 = ms([TV, ATV], {TV: {"state": "off"}, ATV: {"state": "off"}})
check("every member dark -> the room is off", st2, "off")
check("…but the members are still in the room", sorted(asn2),
      sorted([TV, ATV]))

# paused / idle
check("a paused member lights the room",
      ms([TV], {TV: {"state": "paused"}})[0], "on")
check("an idle source does NOT light the room on its own (session state)",
      ms([TV], {TV: {"state": "idle"}})[0], "off")

# DEAD STATES are not membership evidence
_st3, asn3 = ms([TV, ATV], {TV: {"state": "unavailable"},
                            ATV: {"state": "unknown"}})
check("unavailable / unknown members never ride assigned{}", asn3, {})
check("…and a room of only dead members reads off", _st3, "off")

# NOTHING ASSIGNED -> nothing to say
check("an empty room yields no members", ms([], {})[1], {})
check("junk input is safe", ms(None, None), ("off", {}))

# ── THE PUBLISHER ────────────────────────────────────────────────────────
_src = open(os.path.join(os.path.dirname(__file__), "..", "proos",
                         "ctlbridge.py"), encoding="utf-8").read()
_sw = _src[_src.index("def _sweep_rooms"):_src.index("def _env_map")]

check("the sweep publishes monitored rooms too",
      "_publish_monitored" in _sw, True)
check("…driven by the LIVE registry, not the project record "
      "(an uncommitted room has no record)",
      "_env_map()" in _sw, True)
check("…and never twice for one room (committed wins)",
      "_seen_areas" in _sw, True)

_pm = _src[_src.index("def _publish_monitored"):
           _src.index("def _sweep_rooms")]
check("a MONITORED room never claims an activity",
      '"commanded_key": None' in _pm, True)
check("…is never marked provisional (nothing is labelled absent, 2 Aug)",
      "provisional" in _pm, False)
check("…publishes NO devices{} (that is the committed record's contract)",
      '"devices"' in _pm, False)
check("…but DOES publish assigned{} (the 3 Aug membership ruling)",
      '"assigned"' in _pm, True)
check("…and speaks with the ONE voice (Core serves the words)",
      ("area_sentence" in _pm and "home_clause" in _pm
       and "env_line" in _pm), True)
check("…publishing nothing when the room has no members",
      "if not _asn:" in _pm, True)

# ── REGRESSION GATE (Room Status Spec §4) ───────────────────────────────
check("the committed path still runs first and is unchanged",
      'if (rec.get("kind") or "").lower() == "music":' in _sw, True)
check("committed rooms still publish through the verdict path",
      'self._publish("sensor.proos_activity_%s" % area_slug' in _src, True)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

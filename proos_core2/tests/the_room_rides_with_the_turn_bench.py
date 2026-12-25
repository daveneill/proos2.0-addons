"""THE ROOM RIDES WITH THE TURN — each device's id and what it is doing now — register 1136 (1 Nov 2026).
Run: python3 tests/the_room_rides_with_the_turn_bench.py

Dave 10:02 "we need to get this sorted once and for all", 10:07 "Yes" (to: tell the AI the room up front). MEASURED on
his box (1135): "how bright are the bedroom lamps", asked on the Bedroom page, took four cloud rounds — rooms_overview →
area_entities → get_states → the answer — 11.2 s of a 13.4 s turn, because the model was handed the room's device NAMES
but no ids and no readings. ProOS's own tools took 0.21 s.

DRIVEN: the real _room_contents and _where_prompt, on a Bedroom built like Dave's (Bec's Lamp on 20 %, Dave's Lamp off,
the main light, a speaker playing, a lamp that is not responding, and one the house has never heard of).
  1. every device carries its id, and what it was doing when the turn began, read in ONE call to the platform
  2. a device that is not responding says so; one the house does not have claims nothing (unknown is not "off")
  3. the model is told each id and reading, told to act on them directly, and told "the lamps" means the lamps
  4. a reading that fails entirely still leaves the names (nothing invented, nothing lost)
MANUAL GATE (on the box, not here): the same question, timed — rounds and seconds before and after.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import assist, roomdevices  # noqa: E402

passed = failed = 0


def ok(c, m):
    global passed, failed
    if c:
        passed += 1
        print("  ok  " + m)
    else:
        failed += 1
        print("  FAIL " + m)


STATES = {"light.bedroom_becs_lamp": {"state": "on", "attributes": {"brightness": 51}},
          "light.bedroom_daves_lamp": {"state": "off", "attributes": {}},
          "light.bedroom_main": {"state": "on", "attributes": {"brightness": 255}},
          "light.bedroom_strip": {"state": "unavailable", "attributes": {}},
          "light.bedroom_ghost": {"state": "unavailable", "attributes": {}, "missing": True},
          "media_player.bedroom_sonos": {"state": "playing", "attributes": {"media_title": "Triple M 80s", "volume_level": 0.04}}}
calls = []


class Cl:
    def snapshot(self, ids):
        calls.append(list(ids))
        return {i: dict(STATES[i]) for i in ids if i in STATES}


class Pj:
    @staticmethod
    def load():
        return {"areas": {"bedroom": {"area_id": "bedroom", "speakers": ["media_player.bedroom_sonos"],
                                      "sources": [], "audio": [], "tvaudio": []}}}


_orig = roomdevices.available
roomdevices.available = lambda client, aid: [
    {"entity_id": "light.bedroom_becs_lamp", "domain": "light", "name": "Bec's Lamp"},
    {"entity_id": "light.bedroom_daves_lamp", "domain": "light", "name": "Dave's Lamp"},
    {"entity_id": "light.bedroom_main", "domain": "light", "name": "Bedroom Main Lights"},
    {"entity_id": "light.bedroom_strip", "domain": "light", "name": "Bed Strip"},
    {"entity_id": "light.bedroom_ghost", "domain": "light", "name": "Old Lamp"}]
try:
    c = assist._room_contents(Cl(), Pj, "bedroom")
    by = {d["name"]: d for d in (c or [])}
    ok(by.get("Bec's Lamp", {}).get("entity_id") == "light.bedroom_becs_lamp" and by["Bec's Lamp"].get("now") == "on 20%",
       "1 · Bec's Lamp carries its id and its reading: %s %s" % (by.get("Bec's Lamp", {}).get("entity_id"), by.get("Bec's Lamp", {}).get("now")))
    ok(by.get("Dave's Lamp", {}).get("now") == "off" and by.get("Bedroom Main Lights", {}).get("now") == "on 100%",
       "  …Dave's Lamp off, the main light on 100%")
    sp = next((d for d in c if d.get("role") == "speaker"), {})
    ok(sp.get("entity_id") == "media_player.bedroom_sonos" and sp.get("now") == "playing Triple M 80s, volume 4%",
       "  …the speaker: %s" % sp.get("now"))
    last = calls[-1] if calls else []
    ok(len(last) == 6 and set(last) == set(STATES), "  …all of it read in ONE call to the platform (%d ids)" % len(last))
    ok(by.get("Bed Strip", {}).get("now") == "not responding", "2 · a lamp that is not responding says so")
    ok("now" not in by.get("Old Lamp", {"now": 1}), "  …one the house has never heard of claims nothing")

    w = {"area_id": "bedroom", "area_name": "Bedroom", "confidence": "certain", "contents": c}
    p = assist._where_prompt(w)
    ok("Bec's Lamp [light.bedroom_becs_lamp] on 20%" in p and "Dave's Lamp [light.bedroom_daves_lamp] off" in p,
       "3 · the model is told each id and reading (\"Bec's Lamp [light.bedroom_becs_lamp] on 20%\")")
    ok("Act on these directly by their id" in p and "'the lamps' means the ones named lamp" in p,
       "  …told to act on them directly, and that 'the lamps' means the lamps")
    ok("VERIFY" in p and "rooms_overview" in p, "  …and still to verify anything NOT in the list (register 108 unchanged)")

    class Broken(Cl):
        def snapshot(self, ids):
            raise RuntimeError("no reading")
    c2 = assist._room_contents(Broken(), Pj, "bedroom")
    ok(c2 and all("now" not in d for d in c2) and any(d["name"] == "Bec's Lamp" for d in c2),
       "4 · a reading that fails leaves the names and claims no state")
finally:
    roomdevices.available = _orig

print("\n%d checks passed, %d failed" % (passed, failed))
sys.exit(1 if failed else 0)

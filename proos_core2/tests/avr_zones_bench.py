"""
AVR zone detection bench — run: python3 tests/avr_zones_bench.py

B1 of the AVR-zones feature (design 5 Aug): detect an AVR's amplified second zone
so it can drive another room. Brand-agnostic — keys off HA's device grouping (a
zone is a media_player on the SAME device as the main zone), and tells a real
amplified zone (shares the AVR's inputs) from a streaming sub-player (HEOS: its
own/empty source list). The installer confirms; nothing keys off "Marantz".
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import avrzones                                      # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


AVR = "media_player.marantz_sr5014"
ZONE2 = "media_player.marantz_sr5014_zone2"
HEOS = "media_player.marantz_sr5014_2"
OTHER = "media_player.living_room_tv"
AVR_SL = ["Apple TV", "Blu-ray", "TV Audio", "CBL/SAT"]


class FakeClient:
    def __init__(self, reg, states):
        self._reg = reg
        self._states = states

    def entity_registry(self):
        return self._reg

    def _req(self, method, path, payload=None):
        if method == "GET" and path.startswith("/api/states/"):
            return self._states.get(path.split("/api/states/", 1)[1], {})
        return {}


# main + a real Zone 2 + a HEOS sub-player, all on device d1; a TV on d2.
REG = [
    {"entity_id": AVR, "device_id": "d1"},
    {"entity_id": ZONE2, "device_id": "d1"},
    {"entity_id": HEOS, "device_id": "d1"},
    {"entity_id": "remote.marantz", "device_id": "d1"},        # not a media_player
    {"entity_id": OTHER, "device_id": "d2"},                    # different device
]
STATES = {
    AVR:   {"attributes": {"friendly_name": "Marantz SR5014", "source_list": AVR_SL}},
    ZONE2: {"attributes": {"friendly_name": "Marantz Zone2", "source_list": AVR_SL}},   # shares inputs
    HEOS:  {"attributes": {"friendly_name": "Heos", "source_list": []}},                # streaming, none
    OTHER: {"attributes": {"friendly_name": "Living Room TV", "source_list": ["HDMI 1"]}},
}
cl = FakeClient(REG, STATES)

res = avrzones.zones_of(cl, AVR)
ents = {z["entity"]: z for z in res["zones"]}
check("only same-device media_players are considered (TV on d2 excluded)", OTHER not in ents)
check("the remote (not a media_player) is excluded", "remote.marantz" not in ents)
check("the main zone itself is not listed as its own zone", AVR not in ents)
check("Zone 2 (shares the AVR inputs) is flagged as a likely zone",
      ents.get(ZONE2, {}).get("likely_zone") is True)
check("the HEOS sub-player is NOT flagged as a zone",
      ents.get(HEOS, {}).get("likely_zone") is False)
check("has_bindable_zone is True when a real zone exists",
      avrzones.has_bindable_zone(cl, AVR) is True)

# an AVR with only a HEOS sub-player (no real zone) -> nothing to bind, guide instead
cl2 = FakeClient([{"entity_id": AVR, "device_id": "d1"},
                  {"entity_id": HEOS, "device_id": "d1"}], STATES)
check("no bindable zone when only a streaming sub-player is present",
      avrzones.has_bindable_zone(cl2, AVR) is False)

# unknown / uncommitted AV switch -> empty, never crashes
check("an unknown AV switch returns no device / no zones",
      avrzones.zones_of(cl, "media_player.nope")["device"] is None)
check("blank AV switch is safe", avrzones.zones_of(cl, "")["zones"] == [])

# Core exposes the detector to Pro (GET /avr/zones?entity=)
_srv = open(os.path.join(os.path.dirname(__file__), "..", "server.py"), encoding="utf-8").read()
check("Core imports avrzones", "from proos import avrzones as _avrzones" in _srv)
check("Core exposes GET /avr/zones", 'parts == ["avr", "zones"]' in _srv
      and "_avrzones.zones_of(_client, ent)" in _srv)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

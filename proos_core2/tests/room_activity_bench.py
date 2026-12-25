"""Device activity for EVERY room device in the Master Log, by the platform's own activity-log rule (register 1028).
Run: python3 tests/room_activity_bench.py

Dave, 27 Oct 10:41/12:02: ProOS's logs report what the platform's logs report; the Master Log's device activity covered
only watched devices and committed room members. DRIVEN — the real _activity_scope / _activity_record with a stand-in
platform (registries + a state stream) and journal:
 1. a light, a motion sensor and a text sensor of a device assigned to a room each land as activity rows, named as the
    platform names them, in that room
 2. a sensor with a continuous reading (it carries a unit) writes nothing — the platform's own activity log leaves it out
 3. a disabled entity and an entity of a device in NO room write nothing
 4. an entity's own area beats its device's area (the platform's own precedence)
 5. the first sighting is silent and a repeat writes nothing (unchanged)
 6. no row names the platform
 7. after a Core restart the FIRST change of a device is recorded (seeded from the live stream — register 1028a)
"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_ra_"))
import server as srv                                               # noqa: E402
from proos import project as _project                              # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


EMITTED = []


class J:
    @staticmethod
    def emit(room, etype, data=None):
        EMITTED.append({"room": room, "type": etype, "data": dict(data or {})})


ATTR = {
    "light.study_main": {"friendly_name": "Study Main"},
    "binary_sensor.hall_motion": {"friendly_name": "Hall Motion", "device_class": "motion"},
    "sensor.washer_status": {"friendly_name": "Washer Status"},
    "sensor.study_temperature": {"friendly_name": "Study Temperature", "unit_of_measurement": "°C", "state_class": "measurement"},
    "switch.old_relay": {"friendly_name": "Old Relay"},
    "light.spare_bulb": {"friendly_name": "Spare Bulb"},
    "binary_sensor.door_contact": {"friendly_name": "Garage Door"},
}


class Stream:
    def __init__(self):
        self.states = {}

    def snapshot(self, eids):
        return {e: {"state": self.states.get(e), "attributes": ATTR.get(e, {}), "missing": False} for e in eids}


class Client:
    def device_registry(self):
        return [{"id": "d_study", "area_id": "study"}, {"id": "d_hall", "area_id": "hall"},
                {"id": "d_laundry", "area_id": "laundry"}, {"id": "d_spare", "area_id": None},
                {"id": "d_door", "area_id": "hall"}]

    def entity_registry(self):
        return [{"entity_id": "light.study_main", "device_id": "d_study"},
                {"entity_id": "sensor.study_temperature", "device_id": "d_study"},
                {"entity_id": "binary_sensor.hall_motion", "device_id": "d_hall"},
                {"entity_id": "sensor.washer_status", "device_id": "d_laundry"},
                {"entity_id": "switch.old_relay", "device_id": "d_study", "disabled_by": "user"},
                {"entity_id": "light.spare_bulb", "device_id": "d_spare"},
                {"entity_id": "binary_sensor.door_contact", "device_id": "d_door", "area_id": "garage"}]


class W:
    watches = []


stream = Stream()
srv._journal_mod = J
srv._ha_stream = stream
srv._client = Client()
srv._watcher = W()
_project.load = lambda: {"areas": {}}
srv._act_last.clear()
srv._act_scope.update({"ts": 0.0, "map": {}})


def flip(eid, a, b):
    stream.states[eid] = a
    srv._activity_record(eid)
    stream.states[eid] = b
    srv._activity_record(eid)


flip("light.study_main", "off", "on")
flip("binary_sensor.hall_motion", "off", "on")
flip("sensor.washer_status", "idle", "washing")
rows = {e["data"]["entity"]: e for e in EMITTED}
check("1 · a room's light lands as an activity row, named as the platform names it, in its room",
      (rows.get("light.study_main") or {}).get("room") == "study"
      and rows["light.study_main"]["data"]["name"] == "Study Main"
      and (rows["light.study_main"]["data"]["from"], rows["light.study_main"]["data"]["to"]) == ("off", "on"))
check("1 · …a motion sensor too (the hall)", (rows.get("binary_sensor.hall_motion") or {}).get("room"), "hall")
check("1 · …and a text sensor with no unit (the laundry)", (rows.get("sensor.washer_status") or {}).get("room"), "laundry")
n = len(EMITTED)
flip("sensor.study_temperature", "21.5", "21.6")
check("2 · a sensor with a continuous reading writes nothing (the platform's activity log leaves it out)", len(EMITTED), n)
flip("switch.old_relay", "off", "on")
check("3 · a disabled entity writes nothing", len(EMITTED), n)
flip("light.spare_bulb", "off", "on")
check("3 · an entity of a device in no room writes nothing", len(EMITTED), n)
flip("binary_sensor.door_contact", "off", "on")
check("4 · an entity's own area beats its device's (garage, not hall)", EMITTED[-1]["room"], "garage")
m = len(EMITTED)
stream.states["light.study_main"] = "on"
srv._activity_record("light.study_main")
check("5 · a repeat of the same state writes nothing", len(EMITTED), m)
check("6 · no row names the platform", "home assistant" in json.dumps(EMITTED).lower(), False)

# 7 · REGISTER 1028a — after a restart the FIRST change is recorded: the recorder is seeded from the live stream
srv._act_last.clear()
srv._act_scope.update({"ts": 0.0, "map": {}})
stream.states["binary_sensor.hall_motion"] = "off"
seeded = srv._activity_seed()
k = len(EMITTED)
stream.states["binary_sensor.hall_motion"] = "on"
srv._activity_record("binary_sensor.hall_motion")
check("7 · seeded from the stream at start (%d states)" % seeded, seeded > 0)
check("7 · …so the first change after a restart lands as a row (off → on)",
      (len(EMITTED) == k + 1) and (EMITTED[-1]["data"]["from"], EMITTED[-1]["data"]["to"]) == ("off", "on"))

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

"""ASSIST MAY ONLY RUN, CREATE OR CONTROL WHAT IS ASSIGNED TO A ROOM — register 874 (Dave 14 Oct 2026 15:29: "assist can only
run or create activities, scenes or automations using what is assigned to each room/area"; "go" 15:37).
Run: python3 tests/assist_only_what_a_room_holds_bench.py
DRIVEN: the assistant's own tools with a stand-in registry — an unassigned entity is refused BY NAME in device_control,
scene_create and automation_create (however deep it is nested); an assigned one passes the gate.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_room_")

from proos import assist as A  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


class Box:
    def __init__(self):
        self.calls = []

    def area_registry(self):
        return [{"area_id": "lounge", "name": "Lounge"}, {"area_id": "office", "name": "Office"}]

    def device_registry(self):
        return [{"id": "d-lamp", "area_id": "lounge"}, {"id": "d-garage", "area_id": None}]

    def entity_registry(self):
        return [{"entity_id": "light.lounge_lamp", "device_id": "d-lamp", "area_id": None},
                {"entity_id": "light.garage_x", "device_id": "d-garage", "area_id": None},
                {"entity_id": "switch.loose", "device_id": None, "area_id": None},
                {"entity_id": "media_player.office_office", "device_id": None, "area_id": "office", "platform": "sonos"}]

    def _req(self, m, p, b=None):
        self.calls.append((m, p, b))
        if m == "GET" and p.startswith("/api/states/"):
            return {"entity_id": p.rsplit("/", 1)[1], "state": "off", "attributes": {}}
        return {}

    def call_service(self, *a, **k):
        self.calls.append(("svc",) + a)
        return {}

    def snapshot(self, eids):
        return {e: {"state": "off", "attributes": {}} for e in eids}


class P:
    def load(self):
        return {"areas": {"office": {"area_id": "office", "committed": True, "audio": ["media_player.office_office"]}}}


A.ToolRunner._rooms_of_kept = (0.0, {}, None)
rn = A.ToolRunner(Box(), lambda t, **f: {}, P(), {"id": "u", "is_owner": True, "is_admin": True, "role": "developer"})
check("1 · the table: an entity's own area, else its device's area; the loose ones are unassigned",
      (rn._rooms_of().get("light.lounge_lamp"), rn._rooms_of().get("media_player.office_office"), rn._unassigned(["light.garage_x", "switch.loose", "light.lounge_lamp"])),
      ("lounge", "office", ["light.garage_x", "switch.loose"]))
check("1 · the refusal names them", [rn._unassigned_words(["light.garage_x"]), rn._unassigned_words(["a.b", "c.d", "e.f", "g.h", "i.j"])],
      ["light.garage_x isn't assigned to a room — assign it in Pro first", "a.b, c.d, e.f, g.h and 1 more aren't assigned to a room — assign them in Pro first"])
r = rn.t_device_control({"entity_id": "light.garage_x", "action": "turn_on"})
check("2 · device_control: an unassigned light is refused by name, nothing sent",
      (r.get("error"), any(c[0] == "svc" or (c[0] == "POST" and "services" in c[1]) for c in rn.client.calls)), ("light.garage_x isn't assigned to a room — assign it in Pro first", False))
r = rn.t_device_control({"entity_id": "light.lounge_lamp", "action": "turn_on"})
check("2 · an assigned light passes the gate", "assigned to a room" in str(r.get("error") or ""), False)
r = rn.t_scene_create({"name": "Garage Glow", "states": [{"entity_id": "light.garage_x", "state": "on"}, {"entity_id": "light.lounge_lamp", "state": "on"}]})
check("3 · scene_create: a scene naming an unassigned entity is refused by name before anything is saved",
      (r.get("error"), any("scene" in str(c[1]) and c[0] == "POST" for c in rn.client.calls)), ("light.garage_x isn't assigned to a room — assign it in Pro first", False))
r = rn.t_automation_create({"alias": "Garage at dusk", "trigger": [{"platform": "sun", "event": "sunset"}],
                            "action": [{"service": "light.turn_on", "target": {"entity_id": ["light.lounge_lamp", "light.garage_x"]}}]})
check("4 · automation_create: an unassigned entity nested in target.entity_id is found and refused; nothing saved",
      (r.get("error"), any("automation/config" in str(c[1]) for c in rn.client.calls)), ("light.garage_x isn't assigned to a room — assign it in Pro first", False))
check("4 · the walk finds entity ids however nested (entity_id, entity_ids, target, lists)",
      sorted(A.ToolRunner._entity_ids_in([{"trigger": {"entity_id": "binary_sensor.door"}}, {"action": [{"target": {"entity_id": ["light.a", "light.b"]}}, {"data": {"entity_ids": "switch.c"}}]}])),
      ["binary_sensor.door", "light.a", "light.b", "switch.c"])
r = rn.t_automation_create({"alias": "Lounge at dusk", "trigger": [{"platform": "sun", "event": "sunset"}],
                            "action": [{"service": "light.turn_on", "target": {"entity_id": "light.lounge_lamp"}}]})
check("4 · all assigned: saved", (r.get("ok"), any("automation/config" in str(c[1]) for c in rn.client.calls)), (True, True))

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

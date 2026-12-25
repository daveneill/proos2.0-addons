"""ROOM OFF SAYS WHAT THE DEVICES READ BACK — register 1147 (1 Nov 2026).
Run: python3 tests/room_off_reads_back_bench.py

Dave 14:28: "document the change as this is crucial to the ProOS structure of how assist works and what is logged not
being virtual .. has to be actual"; Device Truth ruling 3 (30 Oct): Assist states a result only after reading the
devices back, else "sent". Room Off answered ok:true for what it SENT and read back only the room's activity verdict;
the lights it switched were never read.

DRIVEN: the real ToolRunner room_off / room_on on a Bedroom built like Dave's — three lamps, the TV's own Power switch,
TV Off — with the platform stood in (each light takes the command, or one does not).
  1. every light answers: "confirmed" true, each named as off, the TV's own switch named as left to its activities
  2. one lamp does not answer: "confirmed" false and it is NAMED in not_confirmed — never claimed off
  3. the TV Off ran and the room's verdict read off is part of the confirmation; a verdict still on is not confirmed
  4. the quick road's words follow: _act_confirmed reads room_off's own answer (done-words only when confirmed)
  5. Room On reads back "on" the same way, and never touches the TV
"""
import os
import sys
import tempfile

os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_rb_")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import assist as A, roomdevices as rd  # noqa: E402

passed = failed = 0


def ok(c, m):
    global passed, failed
    if c:
        passed += 1
        print("  ok  " + m)
    else:
        failed += 1
        print("  FAIL " + m)


A.READBACK_S = 0.2
A.READBACK_STEP_S = 0.05
DEVS = [{"entity_id": "light.becs_lamp", "domain": "light", "name": "Bec's Lamp", "excluded": False},
        {"entity_id": "light.daves_lamp", "domain": "light", "name": "Dave's Lamp", "excluded": False},
        {"entity_id": "light.main", "domain": "light", "name": "Main", "excluded": False},
        {"entity_id": "switch.bedroom_tv_power", "domain": "switch", "name": "Bedroom TV — Power", "excluded": False,
         "av_part": "Bedroom TV"}]


class Box:
    def __init__(self, deaf=(), verdict_after="off"):
        self.state = {"light.becs_lamp": "on", "light.daves_lamp": "on", "light.main": "on",
                      "switch.bedroom_tv_power": "on", "sensor.proos_activity_bedroom": "watch_tv"}
        self.deaf, self.verdict_after, self.calls = set(deaf), verdict_after, []

    def call_service(self, domain, service, eid=None, data=None):
        self.calls.append((domain, service, eid))
        if domain == "script" and eid == "script.proos_bedroom_tv_off":
            self.state["sensor.proos_activity_bedroom"] = self.verdict_after
        elif eid in self.state and eid not in self.deaf:
            self.state[eid] = "on" if service == "turn_on" else "off"
        return {}

    def snapshot(self, ids):
        return {i: {"state": self.state.get(i), "attributes": {}} for i in ids}


class Proj:
    @staticmethod
    def load():
        return {"areas": {"bedroom": {"area_id": "bedroom", "display": "media_player.bedroom_tv"}}}

    @staticmethod
    def activities_status(client, proj, aid):
        return {"activities": [{"key": "tv_off", "entity_id": "script.proos_bedroom_tv_off"}]}


rd.discover = lambda client, aid: {"area_id": aid, "devices": [dict(d) for d in DEVS]}


def run(box, tool):
    r = A.ToolRunner(box, None, Proj(), {"id": "u", "name": "Dave", "is_owner": True})
    r._resolve_area_id = lambda a: a
    r._stop_targets = lambda rec: []
    return getattr(r, "t_" + tool)({"area_id": "bedroom"})


b = Box()
o = run(b, "room_off")
ok(o.get("confirmed") is True and sorted(o.get("confirmed_off") or []) == ["Bec's Lamp", "Dave's Lamp", "Main"] and not o.get("not_confirmed"),
   "1 · every light answers: confirmed, each named off (%s)" % o.get("confirmed_off"))
ok(o.get("left_to_activities") == ["Bedroom TV — Power"] and b.state["switch.bedroom_tv_power"] == "on",
   "  …the TV's own Power switch named as left to its activities, and untouched")
b = Box(deaf={"light.main"})
o = run(b, "room_off")
ok(o.get("confirmed") is False and o.get("not_confirmed") == ["Main"] and "Main" not in (o.get("confirmed_off") or []),
   "2 · one lamp does not answer: not confirmed, and it is NAMED (%s)" % o.get("not_confirmed"))
b = Box(verdict_after="watch_tv")
o = run(b, "room_off")
ok(o.get("av_confirmed_off") is False and o.get("confirmed") is False, "3 · the TV Off ran but the room still reads on: not confirmed")
ok(A._act_confirmed(None, "room_off", {"area_id": "bedroom"}, {"confirmed": True}) is True
   and A._act_confirmed(None, "room_off", {"area_id": "bedroom"}, {"confirmed": False}) is False,
   "4 · the quick road's done-words follow room_off's own read-back")
b = Box()
b.state.update({"light.becs_lamp": "off", "light.daves_lamp": "off", "light.main": "off", "switch.bedroom_tv_power": "off"})
o = run(b, "room_on")
ok(o.get("confirmed") is True and len(o.get("confirmed_on") or []) == 3 and b.state["switch.bedroom_tv_power"] == "off"
   and not [c for c in b.calls if c[0] == "script"],
   "5 · Room On reads back on the same way, and never touches the TV")

print("\n%d checks passed, %d failed" % (passed, failed))
sys.exit(1 if failed else 0)

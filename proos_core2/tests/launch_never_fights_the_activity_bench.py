"""
A launch that fires the room's Watch activity waits for it to finish and never drives the TV itself.
run: python3 tests/launch_never_fights_the_activity_bench.py

REGISTER 920 (Dave, 17 Oct 10:11: "with tv off it turns the TV on then off again then on again then launches app").
Read on the box (logbook, Bedroom): Watch Apple TV started 10:07:41 and ran 26 s; the TV came on 10:07:49; at 10:07:52 the
launch's own media_player.select_source reached the still-booting Samsung and it went OFF (context: select_source); the
activity turned it back on at 10:07:59. This bench drives shortcuts.launch with a room whose activity takes time and a TV
that turns OFF if anything else switches its input while the activity is running — the way the Bedroom's did.
Fails on 1.0.964: the launch sends select_source to the display while the activity is still running.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp()
from proos import shortcuts, readback                     # noqa: E402

shortcuts.time.sleep = lambda *_a, **_k: None
readback.time.sleep = lambda *_a, **_k: None
_t = [0.0]
readback.time.time = lambda: _t.__setitem__(0, _t[0] + 1.0) or _t[0]

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


TV, ATV, SCRIPT = "media_player.bedroom_tv", "media_player.bedroom_bedroom_apple_tv", "script.proos_bedroom_watch_apple_tv"


class Room:
    """The activity runs for `runs` reads after it is started; while it runs, anything else that switches the TV's input
    or presses its power turns it OFF (the Samsung booting). The activity itself turns the TV and the Apple TV on."""
    def __init__(self, runs=5):
        self.runs, self.left, self.tv, self.atv, self.log, self.tv_offs = runs, 0, "off", "off", [], 0

    def _row(self, eid):
        if eid == SCRIPT:
            if self.left > 0:
                self.left -= 1
                if self.left == 0:
                    self.tv, self.atv = "on", "on"           # the activity has done its job
                return {"state": "on"}
            return {"state": "off"}
        if eid == TV:
            return {"state": self.tv, "attributes": {}}
        if eid == ATV:
            return {"state": self.atv, "attributes": {"supported_features": 0xFFFFF}}
        if eid.startswith("sensor.proos_activity_"):
            return {"state": "off"}
        return {"state": "off", "attributes": {}}

    def snapshot(self, eids):
        return {e: self._row(e) for e in eids}

    def _req(self, m, path, payload=None):
        if m == "GET":
            return self._row(path.split("/api/states/", 1)[1])
        self.log.append(("POST", path, payload))
        if (payload or {}).get("entity_id") == TV and self.left > 0:
            self.tv, self.tv_offs = "off", self.tv_offs + 1  # the booting Samsung turns off
        return {}

    def call_service(self, domain, service, entity):
        self.log.append(("call", domain, service, entity))
        if entity == SCRIPT:
            self.left = self.runs
            self.tv = "on"                                   # the activity powers the TV first…
        elif entity == TV and self.left > 0:
            self.tv, self.tv_offs = "off", self.tv_offs + 1
        return {}


class Proj:
    def load(self):
        return {"areas": {"bedroom": {"area_id": "bedroom", "display": TV, "inputs": {ATV: "HDMI 1"}}}}

    def activities_status(self, client, proj, area_id):
        return {"activities": [{"key": "watch_apple_tv", "source_eid": ATV, "entity_id": SCRIPT}]}


room = Room()
r = shortcuts.launch(room, Proj(), "bedroom", shortcuts.make_shortcut("HBO Max", ATV, "apple_tv"))
i_script = next((i for i, e in enumerate(room.log) if e[0] == "call" and e[3] == SCRIPT), None)
i_app = next((i for i, e in enumerate(room.log) if e[0] == "POST" and (e[2] or {}).get("entity_id") == ATV), None)
check("the room's Watch activity is fired", i_script is not None)
check("nothing else touches the TV — no input switch, no power", not any(
    (e[0] == "POST" and (e[2] or {}).get("entity_id") == TV) or (e[0] == "call" and e[3] == TV) for e in room.log))
check("the TV never turned off during the launch (was on, off, on — 920)", room.tv_offs == 0 and room.tv == "on")
check("the app is sent after the activity finished", i_app is not None and i_app > i_script and room.left == 0)
check("the launch is ok", r.get("ok") is True)

# A room with no Watch activity for the target still gets its display on and routed by the launch (867)
class P2(Proj):
    def activities_status(self, client, proj, area_id):
        return {"activities": []}


room = Room()
shortcuts.launch(room, P2(), "bedroom", shortcuts.make_shortcut("HBO Max", ATV, "apple_tv"))
check("no activity: the launch turns the display on itself", any(e[0] == "call" and e[2] == "turn_on" and e[3] == TV for e in room.log))
check("no activity: the launch routes the input itself",
      any(e[0] == "POST" and "select_source" in e[1] and (e[2] or {}).get("source") == "HDMI 1" for e in room.log))

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

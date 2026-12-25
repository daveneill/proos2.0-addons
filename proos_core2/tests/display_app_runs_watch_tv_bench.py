"""
An app on the TV itself runs the room's Watch TV activity first, so the room knows it is watching the TV.
run: python3 tests/display_app_runs_watch_tv_bench.py

REGISTER 922 (Dave, 17 Oct 11:05): "the tv app works but its not triggering the watch TV activity its just sending command
so when I then try and use Apple TV shortcuts it stays on the TV app shortcut on the tv as it thinks it is still in watch
Apple TV". Read on the box: /rooms/bedroom/activities — watch_apple_tv source media_player.bedroom_bedroom_apple_tv,
watch_shield source media_player.bedroom_shield_2, watch_tv source null, tv_off source null. A shortcut targeting the
display matched no activity (source_eid == target only), so nothing fired and sensor.proos_activity_bedroom stayed
watch_apple_tv. This bench drives shortcuts.launch with that room.
Fails on 1.0.966: the display shortcut fires no activity; the Apple TV tap after it fires none either.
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


TV, ATV = "media_player.bedroom_tv", "media_player.bedroom_bedroom_apple_tv"
SCRIPTS = {"script.proos_bedroom_watch_tv": "watch_tv", "script.proos_bedroom_watch_apple_tv": "watch_apple_tv",
           "script.proos_bedroom_tv_off": "off"}


class Room:
    """The activity sensor follows the last activity script run — as the generated scripts set it on the box."""
    def __init__(self, sensor):
        self.sensor, self.log = sensor, []

    def _row(self, eid):
        if eid.startswith("sensor.proos_activity_"):
            return {"state": self.sensor}
        if eid in SCRIPTS:
            return {"state": "off"}
        a = {"supported_features": 0xFFFFF}
        if eid == TV and getattr(self, "tv_source", None):
            a["source"] = self.tv_source
        return {"state": "on", "attributes": a}

    def snapshot(self, eids):
        return {e: self._row(e) for e in eids}

    def _req(self, m, path, payload=None):
        if m == "GET":
            return self._row(path.split("/api/states/", 1)[1])
        self.log.append(("POST", path, payload))
        return {}

    def call_service(self, domain, service, entity):
        self.log.append(("call", domain, service, entity))
        if entity in SCRIPTS:
            self.sensor = SCRIPTS[entity]
        return {}


class Proj:
    def load(self):
        return {"areas": {"bedroom": {"area_id": "bedroom", "display": TV, "inputs": {ATV: "HDMI 1"}}}}

    def activities_status(self, client, proj, area_id):
        return {"activities": [   # as the box reports them (922)
            {"key": "watch_apple_tv", "source_eid": ATV, "entity_id": "script.proos_bedroom_watch_apple_tv"},
            {"key": "watch_tv", "source_eid": None, "entity_id": "script.proos_bedroom_watch_tv"},
            {"key": "tv_off", "source_eid": None, "entity_id": "script.proos_bedroom_tv_off"}]}


room = Room("watch_apple_tv")                     # Dave had been watching the Apple TV
r = shortcuts.launch(room, Proj(), "bedroom", shortcuts.make_shortcut("Netflix", TV, "samsungtv_smart"))
fired = [e[3] for e in room.log if e[0] == "call" and e[3] in SCRIPTS]
check("an app on the TV runs the room's Watch TV first", fired == ["script.proos_bedroom_watch_tv"])
check("…never the TV Off activity", "script.proos_bedroom_tv_off" not in fired)
check("…the room now reads Watch TV", room.sensor == "watch_tv")
check("…and the TV's app is sent after it", r.get("ok") is True and room.log[-1][0] == "POST" and "play_media" in room.log[-1][1])

room.log = []
r = shortcuts.launch(room, Proj(), "bedroom", shortcuts.make_shortcut("Netflix", ATV, "apple_tv"))
fired = [e[3] for e in room.log if e[0] == "call" and e[3] in SCRIPTS]
check("the Apple TV tap after it runs Watch Apple TV (the room is no longer 'already watching')",
      fired == ["script.proos_bedroom_watch_apple_tv"] and room.sensor == "watch_apple_tv")

# Re-pinned 17 Oct (register 924): "already watching" needs the TV to confirm it — here the TV reports its own app.
room = Room("watch_tv")                           # already watching the TV: nothing re-fired
room.tv_source = "Netflix"
shortcuts.launch(room, Proj(), "bedroom", shortcuts.make_shortcut("Netflix", TV, "samsungtv_smart"))
check("already on Watch TV (the TV confirms its own app): the activity is not re-run",
      not any(e[0] == "call" and e[3] in SCRIPTS for e in room.log))

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

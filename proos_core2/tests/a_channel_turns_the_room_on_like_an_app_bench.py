"""A channel turns the room on like an app does — run: python3 tests/a_channel_turns_the_room_on_like_an_app_bench.py

Register 1107. Dave 31 Oct 07:41: "make sure all the TVs channels are setup like the streaming apps as it needs to allow for
turning the TV on if not on like the apps do and if already on then changes". READ: an app shortcut runs the room's power
step first (shortcuts.launch — the room's Watch activity for that device unless the TV confirms it is already on it, then
waits for the activity to finish; with no activity, the TV's own turn_on), but a channel was sent straight to the TV.
DRIVEN: the ONE power step, shortcuts.power_room, now shared by apps and channels, on a fake house (the launch bench's):
a room that is off runs Watch TV; a room watching the Apple TV runs Watch TV; a room the TV confirms is already on TV
changes nothing; a room with no Watch TV activity has its TV turned on. WIRING (source read, named as such): the room's
channel send runs power_room before the channel command, and shortcuts.launch uses the same step.
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp()
from proos import shortcuts                               # noqa: E402
shortcuts.time.sleep = lambda *_a, **_k: None
PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


class FakeClient:
    def __init__(self, disp_state="off", verdict="off", source=None):
        self.log, self.disp_state, self.verdict, self.source = [], disp_state, verdict, source

    def _req(self, method, path, payload=None):
        self.log.append((method, path, payload))
        if method == "GET" and path.startswith("/api/states/"):
            eid = path.split("/api/states/", 1)[1]
            if eid.startswith("sensor.proos_activity_"):
                return {"state": self.verdict}
            if eid.startswith("script."):
                return {"state": "off"}
            return {"state": self.disp_state, "attributes": ({"source": self.source} if self.source else {})}
        return {}

    def call_service(self, domain, service, entity, data=None):
        self.log.append(("call_service", domain, service, entity))
        if domain == "media_player" and service == "turn_on":
            self.disp_state = "on"
        return {}


class FakeProject:
    def __init__(self, rec, acts):
        self._rec, self._acts = rec, acts

    def load(self):
        return {"areas": {self._rec.get("area_id"): self._rec}}

    def activities_status(self, client, proj, area_id):
        return {"activities": self._acts}


DISP, ATV, AREA = "media_player.family_room_tv", "media_player.family_room_apple_tv", "family_room"
REC = {"area_id": AREA, "display": DISP, "inputs": {ATV: "HDMI 1"}}
WATCH_TV = {"key": "watch_tv", "source_eid": DISP, "entity_id": "script.fr_watch_tv"}
WATCH_ATV = {"key": "watch_apple_tv", "source_eid": ATV, "entity_id": "script.fr_watch_apple_tv"}
fired = lambda cl, s: any(e[0] == "call_service" and e[3] == s for e in cl.log)

check("there is one power step to share", callable(getattr(shortcuts, "power_room", None)))
pr = getattr(shortcuts, "power_room", lambda *a, **k: None)
cl = FakeClient("off", "off")
pr(cl, FakeProject(REC, [WATCH_TV, WATCH_ATV]), AREA, DISP)
check("the room is off: a channel runs the room's Watch TV first, like an app", fired(cl, "script.fr_watch_tv"))
cl = FakeClient("on", "watch_apple_tv", source="HDMI 1")
pr(cl, FakeProject(REC, [WATCH_TV, WATCH_ATV]), AREA, DISP)
check("the room is watching the Apple TV: a channel switches the room to Watch TV", fired(cl, "script.fr_watch_tv") and not fired(cl, "script.fr_watch_apple_tv"))
cl = FakeClient("on", "watch_tv", source="TV")
pr(cl, FakeProject(REC, [WATCH_TV, WATCH_ATV]), AREA, DISP)
check("the TV confirms it is already on TV: nothing is fired — the channel just changes", not any(e[0] == "call_service" for e in cl.log))
cl = FakeClient("off", "off")
pr(cl, FakeProject(REC, []), AREA, DISP)
check("a room with no Watch TV activity: the TV itself is turned on", fired(cl, DISP))

src = open(os.path.join(os.path.dirname(__file__), "..", "server.py"), encoding="utf-8").read()
seg = src[src.find('parts[0] == "areas" and parts[2] == "channels" and parts[3] == "send"'):][:3200]
i_pow, i_cmd = seg.find("_shortcuts.power_room("), seg.find("_client.call_service(call[0]")
check("wiring: the room's channel send runs the power step BEFORE the channel command", 0 <= i_pow < i_cmd)
ssrc = open(os.path.join(os.path.dirname(__file__), "..", "proos", "shortcuts.py"), encoding="utf-8").read()
lseg = ssrc[ssrc.find("def launch(client, project, area_id"):][:2400]
check("wiring: an app launch uses the same step (one mechanism)", "power_room(client, project, area_id, target)" in lseg)
print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

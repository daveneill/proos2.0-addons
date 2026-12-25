"""
Shortcut launch bench — run: python3 tests/shortcut_launch_bench.py

Stage 2 of the widget model. Pins the single launch path: `command_for` (pure —
the exact HA service per method) and `launch` (power-on + route via the room's
watch activity, THEN the app command). No device exposure is read anywhere.
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp()
from proos import shortcuts                               # noqa: E402

shortcuts.time.sleep = lambda *_a, **_k: None             # no real waits in the bench

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


DISP = "media_player.family_room_tv"          # the Frame (samsung, is the display)
SHIELD = "media_player.family_room_shield"    # a source on an input
ATV = "media_player.family_room_apple_tv"


# 1. command_for is pure and correct for every method
c = shortcuts.command_for(shortcuts.make_shortcut("Netflix", DISP, "samsungtv_smart"))
check("samsung -> play_media app id",
      c["service"] == "play_media" and c["data"]["media_content_type"] == "app"
      and c["data"]["media_content_id"] == "3201907018807"
      and c["data"]["entity_id"] == DISP)
c = shortcuts.command_for(shortcuts.make_shortcut("Netflix", SHIELD, "androidtv_remote"))
# Re-pinned 17 Oct (register 918j, seen on Dave's Shield): an Android TV box refuses launch-by-package (the Play Store
# change — market://launch is rejected and the connection drops); it opens the app's OWN declared link. Netflix on a
# Shield is therefore play_media type url, netflix://, read back by its package com.netflix.ninja.
check("android -> the app's own link (play_media url), read back by its package",
      c["data"]["media_content_type"] == "url"
      and c["data"]["media_content_id"] == "netflix://")
c = shortcuts.command_for(shortcuts.make_shortcut("Netflix", ATV, "apple_tv"))
check("apple tv -> select_source by name",
      c["service"] == "select_source" and c["data"]["source"] == "Netflix")
c = shortcuts.command_for(shortcuts.make_shortcut("Netflix", ATV, "apple_tv",
                          token="https://www.netflix.com/title/80234304",
                          method="play_media_url"))
check("deep-link override -> play_media url",
      c["service"] == "play_media" and c["data"]["media_content_type"] == "url"
      and c["data"]["media_content_id"].startswith("https://"))


class FakeClient:
    """Records every call in order, so we can assert power-BEFORE-launch."""
    def __init__(self, disp_state="off", verdict="off"):
        self.log = []
        self.disp_state = disp_state
        self.verdict = verdict

    def _req(self, method, path, payload=None):
        self.log.append((method, path, payload))
        if method == "GET" and path.startswith("/api/states/"):
            eid = path.split("/api/states/", 1)[1]
            if eid.startswith("sensor.proos_activity_"):
                return {"state": self.verdict}
            return {"state": self.disp_state, "attributes": dict(getattr(self, "disp_attrs", {}) or {})}
        return {}

    def call_service(self, domain, service, entity):
        self.log.append(("call_service", domain, service, entity))
        return {}


class FakeProject:
    def __init__(self, rec, acts):
        self._rec, self._acts = rec, acts

    def load(self):
        return {"areas": {self._rec.get("area_id"): self._rec}}

    def activities_status(self, client, proj, area_id):
        return {"activities": self._acts}


AREA = "family_room"
REC_DISPLAY = {"area_id": AREA, "display": DISP, "inputs": {SHIELD: "HDMI 3"}}
WATCH_TV = {"key": "watch_tv", "source_eid": DISP, "entity_id": "script.fr_watch_tv"}
WATCH_SHIELD = {"key": "watch_shield", "source_eid": SHIELD,
                "entity_id": "script.fr_watch_shield"}

# 2. cold room, app on the display: activity script fires BEFORE the app command
cl = FakeClient(disp_state="off", verdict="off")
pr = FakeProject(REC_DISPLAY, [WATCH_TV])
sc = shortcuts.make_shortcut("Netflix", DISP, "samsungtv_smart")
res = shortcuts.launch(cl, pr, AREA, sc)
idx_script = next((i for i, e in enumerate(cl.log)
                   if e[0] == "call_service" and e[3] == "script.fr_watch_tv"), None)
idx_play = next((i for i, e in enumerate(cl.log)
                 if e[0] == "POST" and "play_media" in e[1]), None)
check("launch reports success", res.get("ok") and res.get("method") == "play_media_app")
check("cold room powers the activity on first",
      idx_script is not None and idx_play is not None and idx_script < idx_play)
check("the app command is the Frame's Tizen id",
      cl.log[idx_play][2]["media_content_id"] == "3201907018807")

# 3. app on a SOURCE: display is routed to that source's input before launch
cl = FakeClient(disp_state="on", verdict="off")
pr = FakeProject(REC_DISPLAY, [WATCH_SHIELD])
sc = shortcuts.make_shortcut("Netflix", SHIELD, "androidtv_remote")
shortcuts.launch(cl, pr, AREA, sc)
routed = [e for e in cl.log if e[0] == "POST" and "select_source" in e[1]
          and (e[2] or {}).get("entity_id") == DISP]
idx_route = next((i for i, e in enumerate(cl.log)
                  if e[0] == "POST" and "select_source" in e[1]
                  and (e[2] or {}).get("entity_id") == DISP), None)
idx_play = next((i for i, e in enumerate(cl.log)
                 if e[0] == "POST" and "play_media" in e[1]), None)
# Re-pinned 17 Oct (register 920, seen on the box: the launch's own select_source hit a Samsung still booting from the
# Watch activity and turned it OFF — on, off, on). When the room HAS a Watch activity for the source, the activity is
# the room's power and input: it fires, the launch waits for it to finish, and sends NO select_source of its own.
idx_act = next((i for i, e in enumerate(cl.log)
                if e[0] == "call_service" and e[3] == "script.fr_watch_shield"), None)
check("with a Watch activity for the source, the activity routes the room (fired before the app)",
      idx_act is not None and idx_play is not None and idx_act < idx_play)
check("…and the launch sends no input switch of its own (920: two things never drive one TV)", not routed)
# With NO activity committed for the source, the launch still routes the display itself (register 867).
cl = FakeClient(disp_state="on", verdict="off")
pr = FakeProject(REC_DISPLAY, [])
shortcuts.launch(cl, pr, AREA, shortcuts.make_shortcut("Netflix", SHIELD, "androidtv_remote"))
routed = [e for e in cl.log if e[0] == "POST" and "select_source" in e[1] and (e[2] or {}).get("entity_id") == DISP]
idx_route = next((i for i, e in enumerate(cl.log) if e[0] == "POST" and "select_source" in e[1]
                  and (e[2] or {}).get("entity_id") == DISP), None)
idx_play = next((i for i, e in enumerate(cl.log) if e[0] == "POST" and "play_media" in e[1]), None)
check("with no activity, a source target routes the display to its input",
      bool(routed) and routed[0][2]["source"] == "HDMI 3")
check("routing happens before the app command", idx_route is not None and idx_play is not None and idx_route < idx_play)

# 4. power=False fires the app command alone — no script, no routing
cl = FakeClient(disp_state="on", verdict="off")
pr = FakeProject(REC_DISPLAY, [WATCH_TV])
shortcuts.launch(cl, pr, AREA, shortcuts.make_shortcut("Netflix", DISP, "samsungtv_smart"),
                 power=False)
check("power=False fires no activity script",
      not any(e[0] == "call_service" for e in cl.log))
check("power=False still fires the app command",
      any(e[0] == "POST" and "play_media" in e[1] for e in cl.log))

# 5. already watching the target: activity is NOT re-fired (plan says do nothing)
# Re-pinned 17 Oct (register 924, Dave: "the state based is quick reliable and the standard … the other control … is the
# backup"): "already watching" now needs the TV to CONFIRM it (here: on, and on its own content — not a box's input).
# A TV that reports no input can't confirm, so the activity runs (asserted just below).
cl = FakeClient(disp_state="on", verdict="watch_tv")
cl.disp_attrs = {"source": "TV"}
pr = FakeProject(REC_DISPLAY, [WATCH_TV])
shortcuts.launch(cl, pr, AREA, shortcuts.make_shortcut("Disney+", DISP, "samsungtv_smart"))
check("no needless power when the TV confirms it is already on the target activity",
      not any(e[0] == "call_service" for e in cl.log))
cl = FakeClient(disp_state="on", verdict="watch_tv")      # same room, but the TV reports no input: can't confirm
shortcuts.launch(cl, FakeProject(REC_DISPLAY, [WATCH_TV]), AREA, shortcuts.make_shortcut("Disney+", DISP, "samsungtv_smart"))
check("a TV that can't confirm its input: the activity runs (924 — never the marker alone)",
      any(e[0] == "call_service" and e[3] == "script.fr_watch_tv" for e in cl.log))

# 6. an invalid shortcut never calls the device
cl = FakeClient()
pr = FakeProject(REC_DISPLAY, [WATCH_TV])
bad = shortcuts.launch(cl, pr, AREA, {"app": "x", "target": "light.lamp",
                                      "method": "select_source", "token": "x"})
check("invalid target is refused before any HA call",
      bad.get("error") and not cl.log)

# REGISTER 867: a room with NO committed watch activity for the target still gets its display turned on — the platform's own
# turn_on, a bounded wait, then the app (the person asked for the app; the TV coming on is part of that).
from proos import readback as _rbm  # noqa: E402
_rbm.confirm = lambda client, eid, want, wait=None, attrs=(): {"confirmed": True, "state": "on"}
from proos import appctl as _ac  # noqa: E402
_ac.DISPLAY_ON_WAIT_S = 0.01


class OnClient(FakeClient):
    def call_service(self, domain, service, entity):
        self.log.append(("call_service", domain, service, entity))
        if service == "turn_on":
            self.disp_state = "on"
        return {}


cl = OnClient(disp_state="off", verdict="off")
pr = FakeProject(REC_DISPLAY, [])                       # nothing committed
sc = shortcuts.make_shortcut("Netflix", DISP, "samsungtv_smart")
res = shortcuts.launch(cl, pr, AREA, sc)
i_on = next((i for i, e in enumerate(cl.log) if e[0] == "call_service" and e[2] == "turn_on" and e[3] == DISP), None)
i_play = next((i for i, e in enumerate(cl.log) if e[0] == "POST" and "play_media" in e[1]), None)
check("867 · no watch activity, display off: the display is turned on by the platform's own turn_on BEFORE the app command",
      i_on is not None and i_play is not None and i_on < i_play and res.get("ok"))

# REGISTER 869 (seen on the box 14 Oct 13:41): the Apple TV asleep reports no app features; select_source was refused. The TARGET
# is woken and the command waits until the device's own supported_features say it can take it; a refusal while waking gets one retry.
check("869 · can_take: off → no; on without the feature bit → no; on with SELECT_SOURCE (2048) → yes",
      [shortcuts.can_take({"state": "off", "attributes": {"supported_features": 2048}}, "select_source"),
       shortcuts.can_take({"state": "on", "attributes": {"supported_features": 1024}}, "select_source"),
       shortcuts.can_take({"state": "paused", "attributes": {"supported_features": 450487}}, "select_source")] == [False, False, True])


class SleepyATV(OnClient):
    """The display is on; the Apple TV (a source) is asleep and refuses select_source until woken."""
    def __init__(self):
        super().__init__(disp_state="on", verdict="off")
        self.atv = "off"

    def _req(self, method, path, payload=None):
        self.log.append((method, path, payload))
        if method == "GET" and path.startswith("/api/states/"):
            eid = path.split("/api/states/", 1)[1]
            if eid == SHIELD:
                return {"state": self.atv, "attributes": {"supported_features": 450487 if self.atv == "on" else 0}}
            if eid.startswith("sensor.proos_activity_"):
                return {"state": self.verdict}
            return {"state": self.disp_state, "attributes": {}}
        if method == "POST" and "select_source" in path and (payload or {}).get("entity_id") == SHIELD and self.atv != "on":
            raise RuntimeError("HTTP 400: Entity does not support action media_player.select_source")
        return {}

    def call_service(self, domain, service, entity):
        self.log.append(("call_service", domain, service, entity))
        if service == "turn_on" and entity == SHIELD:
            self.atv = "on"
        return {}


_rbm.confirm = lambda client, eid, want, wait=None, attrs=(): {"confirmed": bool(want(client._req("GET", "/api/states/" + eid))), "state": "on"}
cl = SleepyATV()
pr = FakeProject({"area_id": AREA, "display": DISP, "inputs": {SHIELD: "HDMI 3"}}, [])
sc = shortcuts.make_shortcut("Netflix", SHIELD, "apple_tv")
sc["method"], sc["token"] = "select_source", "Netflix"
res = shortcuts.launch(cl, pr, AREA, sc)
i_wake = next((i for i, e in enumerate(cl.log) if e[0] == "call_service" and e[2] == "turn_on" and e[3] == SHIELD), None)
i_cmd = next((i for i, e in enumerate(cl.log) if e[0] == "POST" and "select_source" in e[1] and (e[2] or {}).get("entity_id") == SHIELD), None)
check("869 · the asleep Apple TV is woken by the platform's own turn_on BEFORE the app command, and the launch succeeds",
      i_wake is not None and i_cmd is not None and i_wake < i_cmd and res.get("ok"))

# REGISTER 871 — DAVE'S RULING 14 Oct 14:11 (after 870: the Apple TV took the command and kept reporting Channels): "it just needs to
# confirm it's on then send the command. There is no need to confirm if a device is on an app if the command works." So the
# launch is DONE when the device is awake and the platform took the command; what the device says it shows rides along.
class StaysOnChannels(OnClient):
    def __init__(self):
        super().__init__(disp_state="on", verdict="off")
        self.sent = 0

    def _req(self, method, path, payload=None):
        self.log.append((method, path, payload))
        if method == "GET" and path.startswith("/api/states/"):
            eid = path.split("/api/states/", 1)[1]
            if eid == SHIELD:
                return {"state": "paused", "attributes": {"supported_features": 450487, "app_name": "Channels"}}
            if eid.startswith("sensor.proos_activity_"):
                return {"state": self.verdict}
            return {"state": self.disp_state, "attributes": {}}
        if method == "POST" and "select_source" in path and (payload or {}).get("entity_id") == SHIELD:
            self.sent += 1
        return {}


_rbm.confirm = lambda client, eid, want, wait=None, attrs=(): {"confirmed": None, "state": "paused", "attributes": {"app_name": "Channels"}}
cl = StaysOnChannels()
res = shortcuts.launch(cl, FakeProject({"area_id": AREA, "display": DISP, "inputs": {SHIELD: "HDMI 3"}}, []), AREA, sc)
check("871 · device awake, command taken once → DONE (confirmed, taken), sent exactly once, what it shows carried as information",
      cl.sent == 1 and res.get("ok") and res.get("confirmed") is True and res.get("taken") is True and res.get("shows") == "Channels")
from proos import readback as _rb2  # noqa: E402
w = _rb2.any_attr_text_is(("source", "app_name", "app_id"), "Netflix")
check("870 · any_attr_text_is: app_name decides for an Apple TV, source for a TV, None when none exists",
      [w({"attributes": {"app_name": "Netflix"}}), w({"attributes": {"source": "Netflix"}}), w({"attributes": {"app_name": "Channels"}}), w({"attributes": {}})] == [True, True, False, None])

# REGISTER 867: what Assist asks and builds — is it set up, which device could, the offer's words, build-test-add
import tempfile  # noqa: E402
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_sc867_")
shortcuts.set_room("bedroom", [shortcuts.make_shortcut("Netflix", "media_player.bedroom_tv", "samsungtv_smart")])
check("867 · find: by name, by slug, letters and digits alike; narrowed by device; None when not set up",
      shortcuts.find("bedroom", "netflix") is not None and shortcuts.find("bedroom", "NETFLIX", "media_player.bedroom_tv") is not None
      and shortcuts.find("bedroom", "Netflix", "media_player.other") is None and shortcuts.find("bedroom", "Kayo") is None)
_ac.candidates = lambda client, project, area_id: [{"entity_id": "media_player.bedroom_tv", "name": "Bedroom TV", "is_display": True, "apps": ["Netflix"]},
                                                  {"entity_id": "media_player.bedroom_apple_tv", "name": "Apple TV", "is_display": False, "apps": ["Netflix", "Kayo"]}]
check("867 · could_run: the devices that CLAIM the app (a hint for the offer, never a launch)",
      [d["name"] for d in shortcuts.could_run(None, None, "bedroom", "Netflix")] == ["Bedroom TV", "Apple TV"]
      and [d["name"] for d in shortcuts.could_run(None, None, "bedroom", "Kayo")] == ["Apple TV"])
check("867 · the offer's words: one device, several (the display proposed), none",
      shortcuts.offer_words("Bedroom", "Kayo", [{"name": "Apple TV", "is_display": False}]) == "Kayo isn't set up in the Bedroom — the Apple TV has it. Add it?"
      and shortcuts.offer_words("Bedroom", "Netflix", [{"name": "Apple TV", "is_display": False}, {"name": "Bedroom TV", "is_display": True}])
      == "Netflix isn't set up in the Bedroom — it's on Apple TV and Bedroom TV. Add it on the Bedroom TV?"
      and shortcuts.offer_words("Bedroom", "Stan", []).startswith("Stan isn't set up in the Bedroom, and none"))
shortcuts.platform_of = lambda client, eid: "apple_tv"
r = shortcuts.build_tested(None, None, "bedroom", "Kayo", "media_player.bedroom_apple_tv",
                           test=lambda c, p, a, sc: {"ok": True, "confirmed": True, "read_back": {}})
check("867 · build_tested: the test launch confirmed → ADDED to the room (the same store Pro reads)",
      r.get("ok") and r.get("added") and shortcuts.find("bedroom", "Kayo") is not None)
r = shortcuts.build_tested(None, None, "bedroom", "Stan", "media_player.bedroom_apple_tv",
                           test=lambda c, p, a, sc: {"ok": True, "taken": False, "confirmed": False})
check("867/871 · the command was NOT taken → NOT added", r.get("error") == "Stan wasn't taken by the device — not added" and shortcuts.find("bedroom", "Stan") is None)
r = shortcuts.build_tested(None, None, "bedroom", "Stan", "media_player.bedroom_apple_tv",
                           test=lambda c, p, a, sc: {"error": "couldn't launch Stan: timeout"})
check("867 · the launch itself failed → NOT added, the reason kept", r.get("error") == "couldn't launch Stan: timeout" and shortcuts.find("bedroom", "Stan") is None)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

"""THE TV BELONGS TO ITS ACTIVITIES — its own Power / Art Mode switches are never room power, never switched raw —
register 1143 (1 Nov 2026). Run: python3 tests/the_tv_belongs_to_its_activities_bench.py

Dave 14:28: "the power switch if I turn on turns on the tv and off turns it off so is their duplicate on and off";
14:38: "definatley activities only". READ ON HIS BOX: the Samsung TV integration gives each TV a "<TV> — Power" switch
(the Frame also "Art Mode") on the SAME device as the TV; all four sat in the room lists as ordinary switches — Room Off
turned the Bedroom TV off twice, ROOM ON powered every TV raw, and Assist could switch them one by one.

DRIVEN: the real roomdevices / assist / project code on a Bedroom built like Dave's — the TV (the room's committed
display) and its own Power switch on one device; three lamps; a lamp plug on its own device.
  1. the room list marks the TV's Power switch as part of the Bedroom TV; the lamp plug is an ordinary switch
  2. Room Off/On's bulk power: the lamps and the lamp plug, NEVER the TV's Power switch
  3. Assist's list of what it may use in the room leaves the TV's Power switch out
  4. Assist's device tool refuses the TV's Power switch, naming the TV and its activities; the lamp plug still works
  5. Assist's area tool names exactly the devices it counted — the TV's Power switch is never reached by an area call
  6. the platform's voice agent is not told about the TV's Power switch; it is told about the lamp plug
  7. Pro shows it as "Part of Bedroom TV · Activities Only", with no Room power / Available buttons
"""
import os
import sys
import tempfile

os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_tvact_")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import roomdevices as rd, assist as A, project as PJ  # noqa: E402

passed = failed = 0


def ok(c, m):
    global passed, failed
    if c:
        passed += 1
        print("  ok  " + m)
    else:
        failed += 1
        print("  FAIL " + m)


# the Living Room is as read on Dave's box: its switcher is kept as a DICT (1.0.1261 crashed on it, silently — 1144)
PROJECT = {"areas": {"bedroom": {"area_id": "bedroom", "committed": True, "display": "media_player.bedroom_tv",
                                 "sources": ["media_player.bedroom_apple_tv"], "speakers": [], "audio": [], "tvaudio": []},
                     "living_room": {"area_id": "living_room", "committed": True, "display": "media_player.living_room_tv",
                                     "avswitch": {"entity": "media_player.marantz_sr5014", "output": "HDMI 3",
                                                  "inputs": {"media_player.living_room_shield_2": "Blu-ray"}}}}}
ENTS = [
    {"entity_id": "media_player.bedroom_tv", "device_id": "dev_tv", "platform": "samsungtv_smart"},
    {"entity_id": "switch.bedroom_tv_power", "device_id": "dev_tv", "platform": "samsungtv_smart", "name": "Power"},
    {"entity_id": "media_player.bedroom_apple_tv", "device_id": "dev_atv", "platform": "apple_tv"},
    {"entity_id": "light.bedroom_becs_lamp", "device_id": "dev_l1", "platform": "hue", "name": "Bec's Lamp"},
    {"entity_id": "light.bedroom_daves_lamp", "device_id": "dev_l2", "platform": "hue", "name": "Dave's Lamp"},
    {"entity_id": "light.bedroom_main", "device_id": "dev_l3", "platform": "hue", "name": "Main"},
    {"entity_id": "switch.bedroom_lamp_plug", "device_id": "dev_plug", "platform": "tplink", "name": "Lamp Plug"},
]
DEVS = [{"id": "dev_tv", "name": "Bedroom TV", "area_id": "bedroom"}, {"id": "dev_atv", "name": "Bedroom Apple TV", "area_id": "bedroom"},
        {"id": "dev_l1", "name": "Bec's Lamp", "area_id": "bedroom"}, {"id": "dev_l2", "name": "Dave's Lamp", "area_id": "bedroom"},
        {"id": "dev_l3", "name": "Main", "area_id": "bedroom"}, {"id": "dev_plug", "name": "Lamp Plug", "area_id": "bedroom"}]
CALLS = []


class Client:
    def entity_registry(self):
        return [dict(e) for e in ENTS]

    def device_registry(self):
        return [dict(d) for d in DEVS]

    def area_registry(self):
        return [{"area_id": "bedroom", "name": "Bedroom"}]

    def snapshot(self, ids):
        return {i: {"state": "off", "attributes": {"friendly_name": i}} for i in ids}

    def _req(self, m, p, b=None):
        CALLS.append((m, p, b))
        return {}

    def call_service(self, domain, service, eid=None, data=None):
        CALLS.append(("call", "%s.%s" % (domain, service), eid))
        return {}


class Proj:
    @staticmethod
    def load():
        return PROJECT

    @staticmethod
    def activities_status(client, proj, aid):
        return {"activities": [{"key": "tv_off", "entity_id": "script.proos_bedroom_tv_off"}]}


_pjload = PJ.load
PJ.load = lambda *a, **k: PROJECT
try:
    c = Client()
    _d = rd.discover(c, "bedroom")
    ok(not _d.get("av_error") and _d.get("av_devices", 0) >= 2 and "media_player.marantz_sr5014" in rd.av_members(PROJECT),
       "0 · the record's AV is read — a switcher kept as {\"entity\": …} included, nothing crashes (%s, %s)" % (_d.get("av_devices"), _d.get("av_error")))
    view = {d["entity_id"]: d for d in _d["devices"]}
    ok(view.get("switch.bedroom_tv_power", {}).get("av_part") == "Bedroom TV",
       "1 · the TV's Power switch is marked part of the Bedroom TV (%s)" % view.get("switch.bedroom_tv_power", {}).get("av_part"))
    ok("av_part" not in view.get("switch.bedroom_lamp_plug", {"av_part": 1}), "  …the lamp plug is an ordinary switch")

    plan = rd.power_targets(list(view.values()))
    sw = plan["targets"].get("switch") or []
    ok("switch.bedroom_tv_power" not in sw and "switch.bedroom_lamp_plug" in sw and len(plan["targets"].get("light") or []) == 3,
       "2 · Room Off/On bulk power: 3 lamps + the lamp plug, never the TV's Power switch (%s)" % sw)

    av = [d["entity_id"] for d in rd.available(c, "bedroom")]
    ok("switch.bedroom_tv_power" not in av and "switch.bedroom_lamp_plug" in av, "3 · Assist's room list leaves the TV's Power switch out")

    runner = A.ToolRunner(c, None, Proj(), {"id": "u", "name": "Dave", "is_owner": True})
    runner._unassigned = lambda ids: []
    CALLS[:] = []
    r = runner.t_device_control({"entity_id": "switch.bedroom_tv_power", "action": "turn_on"})
    ok("error" in r and "Bedroom TV" in r["error"] and "activities" in r["error"] and not [x for x in CALLS if "bedroom_tv_power" in str(x)],
       "4 · Assist's device tool refuses the TV's Power switch: \"%s\"" % r.get("error"))
    CALLS[:] = []
    r2 = runner.t_device_control({"entity_id": "switch.bedroom_lamp_plug", "action": "turn_on"})
    ok("error" not in r2 and any("bedroom_lamp_plug" in str(x) for x in CALLS), "  …the lamp plug still switches")

    CALLS[:] = []
    r3 = runner.t_area_control({"area_id": "bedroom", "domain": "switch", "action": "turn_off"})
    posted = [x for x in CALLS if x[0] == "POST" and x[1] == "/api/services/switch/turn_off"]
    body = posted[0][2] if posted else {}
    ok(posted and body.get("entity_id") == ["switch.bedroom_lamp_plug"] and "area_id" not in body,
       "5 · Assist's area tool names exactly the devices it counted, never the whole area (%s)" % body)

    rooms, members = {"bedroom"}, set(PJ._area_members(PROJECT["areas"]["bedroom"]))
    avd = set(rd.av_devices(c, PROJECT))
    e_pw = next(e for e in ENTS if e["entity_id"] == "switch.bedroom_tv_power")
    e_pl = next(e for e in ENTS if e["entity_id"] == "switch.bedroom_lamp_plug")
    ok(PJ.voice_wants(e_pw, "bedroom", rooms, members, set(), avd) is False and PJ.voice_wants(e_pl, "bedroom", rooms, members, set(), avd) is True,
       "6 · the platform's voice agent is not told about the TV's Power switch; it is told about the lamp plug")
finally:
    PJ.load = _pjload

pro = open(os.path.join(HERE, "..", "..", "deploy", "pro.html"), encoding="utf-8").read()
ok("Part of ${esc(d.av_part)} · Activities Only" in pro and "${d.av_part?'':`<button class=\"rd-toggle" in pro and "!d.av_part&&['light','switch','fan']" in pro,
   "7 · Pro shows it as 'Part of Bedroom TV · Activities Only', with no Room power / Available buttons")

print("\n%d checks passed, %d failed" % (passed, failed))
sys.exit(1 if failed else 0)

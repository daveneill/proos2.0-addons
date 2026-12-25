"""HIDDEN FROM ASSIST IS THE PLATFORM'S OWN "EXPOSE TO ASSIST" — one list — register 1146 (1 Nov 2026).
Run: python3 tests/assist_visibility_is_the_platforms_bench.py

Dave 14:28: "I am pissed off that hidden from assist has been missed again as this should have been part of the audit …
please fix properly not a patch"; 14:38: "hide device from assist not health". READ ON HIS BOX: two lists that never met
— ProOS's Available/Hidden overlay (Room Off/On, Assist's room list) and the platform's Expose to Assist (its voice
agent); Core's start-up rewrote the platform's from ProOS's rules every boot, so an installer's hide could come back.

DRIVEN: the real roomdevices and project code; the platform stood in by its entity registry (options.conversation) and
its expose command, recorded.
  1. a device the PLATFORM holds as not exposed is Hidden in Pro's room list, left out of Assist's room list and out of
     Room Off/On — whoever hid it (the platform's own page included)
  2. Pro's Hidden button writes the platform's expose command — nothing kept in ProOS's overlay
  3. ProOS's old overlay Hidden moves to the platform once and is dropped
  4. Core's start-up: first sight applies the rules (as before); after that, a device the installer hid stays hidden
     even though the rule would expose it; a rule that CHANGES (a room committed) still applies
  5. monitoring is a separate axis: hiding from Assist does not touch awareness_exclude
"""
import json
import os
import sys
import tempfile

os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_vis_")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import roomdevices as rd, project as PJ  # noqa: E402
import proos.ha_ws as WS  # noqa: E402

passed = failed = 0


def ok(c, m):
    global passed, failed
    if c:
        passed += 1
        print("  ok  " + m)
    else:
        failed += 1
        print("  FAIL " + m)


EXPOSE = {}          # the platform's own setting: entity_id -> should_expose
CMDS = []


def fake_ws(base, token, cmd, **kw):
    CMDS.append((cmd, kw))
    if cmd == "homeassistant/expose_entity":
        for e in kw.get("entity_ids") or []:
            EXPOSE[e] = kw.get("should_expose")
    return {}


WS.ws_command = fake_ws
PJ.ws_command = fake_ws

ENTS = [("light.bedroom_becs_lamp", "dev1"), ("light.bedroom_main", "dev2"), ("switch.bedroom_heater", "dev3")]


class Client:
    base_url, _token = "http://ha", "t"

    def entity_registry(self):
        out = []
        for e, d in ENTS:
            r = {"entity_id": e, "device_id": d, "platform": "x", "area_id": "bedroom"}
            if e in EXPOSE:
                r["options"] = {"conversation": {"should_expose": EXPOSE[e]}}
            out.append(r)
        return out

    def device_registry(self):
        return [{"id": d, "name": e.split(".")[1], "area_id": "bedroom"} for e, d in ENTS]

    def area_registry(self):
        return [{"area_id": "bedroom", "name": "Bedroom"}]

    def snapshot(self, ids):
        return {i: {"state": "off", "attributes": {}} for i in ids}


PROJECT = {"areas": {"bedroom": {"area_id": "bedroom", "committed": True}}}
PJ.load = lambda *a, **k: PROJECT
c = Client()

# 1 · hidden in the platform's own page
EXPOSE["light.bedroom_main"] = False
view = {d["entity_id"]: d for d in rd.discover(c, "bedroom")["devices"]}
ok(view["light.bedroom_main"]["excluded"] is True and view["light.bedroom_becs_lamp"]["excluded"] is False,
   "1 · hidden in the platform's own setting → Hidden in Pro's room list")
ok("light.bedroom_main" not in [d["entity_id"] for d in rd.available(c, "bedroom")], "  …left out of Assist's room list")
plan = rd.power_targets(list(view.values()))
ok("light.bedroom_main" not in (plan["targets"].get("light") or []) and "light.bedroom_becs_lamp" in plan["targets"].get("light"),
   "  …and out of Room Off/On")

# 2 · Pro's button
CMDS[:] = []
rd.set_devices("bedroom", [{"entity_id": "switch.bedroom_heater", "excluded": True}], client=c)
ok(EXPOSE.get("switch.bedroom_heater") is False and any(x[0] == "homeassistant/expose_entity" for x in CMDS),
   "2 · Pro's Hidden button writes the platform's own expose command")
ok("excluded" not in (rd.area_overlay("bedroom").get("switch.bedroom_heater") or {}), "  …nothing is kept in ProOS's overlay")
rd.set_devices("bedroom", [{"entity_id": "switch.bedroom_heater", "excluded": False}], client=c)
ok(EXPOSE.get("switch.bedroom_heater") is True, "  …and Available writes it back")

# 3 · the old overlay moves once
d = rd.load()
d.setdefault("bedroom", {})["light.bedroom_becs_lamp"] = {"excluded": True, "role": "lamp"}
rd._write(d)
mv = rd.migrate_hidden(c)
ok(mv["moved"] == ["light.bedroom_becs_lamp"] and EXPOSE.get("light.bedroom_becs_lamp") is False
   and rd.area_overlay("bedroom")["light.bedroom_becs_lamp"] == {"role": "lamp"},
   "3 · an old overlay Hidden moves to the platform and is dropped (the role kept)")
EXPOSE.clear()

# 4 · start-up never undoes the installer
PJ._security_platforms = lambda: set()
r1 = PJ.expose_assist(c, PROJECT)
ok(r1.get("ok") and r1["hidden"] == [] and os.path.isfile(PJ._RULE_STATE_PATH), "4 · first start: the rules applied, outcomes recorded")
EXPOSE["light.bedroom_main"] = False                        # the installer hides it (Pro or the platform's page)
r2 = PJ.expose_assist(c, PROJECT)
ok("light.bedroom_main" not in r2["exposed"] and EXPOSE["light.bedroom_main"] is False,
   "  …next start: the installer's hide STANDS though the rule would expose it")
PROJECT["areas"]["bedroom"]["committed"] = False
_vw = PJ.voice_wants
PJ.voice_wants = lambda ent, *a, **k: False if ent.get("entity_id") == "light.bedroom_becs_lamp" else _vw(ent, *a, **k)
r3 = PJ.expose_assist(c, PROJECT)
PJ.voice_wants = _vw
ok("light.bedroom_becs_lamp" in r3["hidden"], "  …a rule that CHANGES still applies (%s)" % r3["hidden"])

# 5 · monitoring is its own axis
rd.set_devices("bedroom", [{"entity_id": "light.bedroom_main", "awareness_exclude": False}], client=c)
rd.set_devices("bedroom", [{"entity_id": "light.bedroom_main", "excluded": True}], client=c)
ok("light.bedroom_main" not in rd.awareness_excluded(), "5 · hidden from Assist is not hidden from Health")

# 6 · Assist's device tool reads the same list
from proos import assist as A  # noqa: E402


class P2:
    @staticmethod
    def load():
        return PROJECT


EXPOSE["light.bedroom_main"] = False
runner = A.ToolRunner(c, None, P2(), {"id": "u", "name": "Dave", "is_owner": True})
runner._unassigned = lambda ids: []
rr = runner.t_device_control({"entity_id": "light.bedroom_main", "action": "turn_on"})
ok("hidden from Assist" in (rr.get("error") or ""), "6 · Assist's device tool refuses a hidden device: \"%s\"" % rr.get("error"))

print("\n%d checks passed, %d failed" % (passed, failed))
sys.exit(1 if failed else 0)

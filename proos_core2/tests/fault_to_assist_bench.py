"""FIX AND AUTO-HEAL HAND THE FAULT TO ASSIST — and Assist holds every
reading a Developer session had.
Run: python3 tests/fault_to_assist_bench.py

14 Sep 2026, register 450. Dave, after the network change: devices sat
offline; Pro's Fix and Assist could not bring them back; he rebooted their
switch ports in the controller's app and they came back. The box's log: the
one automatic rung (reload) tried dozens of times, timed out each time;
Assist ran the same reload and flagged for a pro — because its own tool
text told it to stop there; the Fix button said "Recovered via reload"
because the CALL returned. And the one reading it needed — the switch port
the device hangs off — was the one field device_liveness withheld.

Dave's rulings: "I don't want rules written to deal with this one scenario …
Assist is supposed to work exactly like you just did" — and: "Fix and
auto-heal hand the fault to Assist."

RULES DRIVEN (the real modules, the platform faked):
 1. server: the watcher's auto rung and Pro's Fix both run _hand_to_assist —
    an engine-tier Assist turn in the device's own session, journaled;
    "recovered" is the DEVICE reading back alive after the turn, never the
    turn returning; with Assist unconfigured it says so and does nothing
 2. the watcher's recover action is "assist", for OFFLINE devices too,
    with grace for a model turn; there is no reload rung and no ladder
 3. device_recover (Assist's own door) is one act, READ BACK: a reload
    whose device still reads dead returns ok=False with words that send
    Assist to the physical path — never "recovered via reload"
 4. Assist: device_port hands over the readings (the port, whether it may
    be switched and why not, the platform's control and whether it is
    enabled); platform_control_enable is pro-only; device_control REFUSES
    to switch off a port the guard names; device_liveness rows carry
    entity_id, the port reading and the recovery state
 5. portpath: the platform's control is matched by the integration's own
    unique id, else the gear's device + the port's name, never a pattern
    across the house; the guard names an uplink, a shared port, the box
 6. the doctrine: a nothing-fix is not repeated, flagging is the LAST
    resort, the physical path is next, act through the platform's own
    controls within the guard — and it names no brand and no scenario rule
"""
from __future__ import annotations

import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
os.environ.setdefault("PROOS_DATA_DIR", "/tmp/proos_fta_bench")

PASS = 0
FAIL = []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  %s  wanted %r got %r" % (name, want, got))


def bare(src):
    return "\n".join(l for l in src.splitlines() if not l.lstrip().startswith("#"))


def read(*p):
    return open(os.path.join(ROOT, *p), encoding="utf-8").read()


from proos import readback as rb  # noqa: E402

rb.WAIT_FAST = 0.2
rb.WAIT_SLOW = 0.2
rb.WAIT_BOOT = 0.2
rb.STEP_REST = 0.02

CAM = "camera.driveway"
GEAR = "aa:bb:cc:dd:ee:01"
CTL = "switch.av_rack_port_6_poe"


class Client:
    def __init__(self, states=None, ents=None, devs=None):
        self.states = dict(states or {})
        self.ents = list(ents or [])
        self.devs = list(devs or [])
        self.enabled = []
        self.calls = []

    def snapshot(self, ids):
        return {e: ({"state": self.states[e], "attributes": {}, "missing": False} if e in self.states
                    else {"state": "unavailable", "attributes": {}, "missing": True}) for e in ids}

    def entity_registry(self):
        return self.ents

    def device_registry(self):
        return self.devs

    def enable_entity(self, eid):
        self.enabled.append(eid)
        self.states.setdefault(eid, "on")

    def _req(self, method, path, payload=None):
        self.calls.append((method, path, payload))
        return {}


# 1 · the hand-off, read out of server.py and driven
SRV = read("server.py")
fn = SRV[SRV.index("_ENGINE_USER = {"):SRV.index("# Centralised service-token registry.")]
ns = {"print": lambda *a, **k: LOG.append(a[0]), "project": None, "_ma": None, "_ASSIST_HOME_NAME": "Home",
      "_client": None, "_ws_call": None, "_watcher": None, "_assist": None,
      "_assist_awareness": lambda: {}, "_mcp_client": lambda: None, "_assist_journal_turn": lambda u, r: JOURNAL.append((u, r)),
      # plan item 7 (1.0.806): the installer's binding and the executor, faked
      "_recovery_cfg_read": lambda: dict(BINDINGS), "_reload_integration": lambda e, m, r=None: (RAN.append((e, m)) or True)}
LOG, JOURNAL, RAN, BINDINGS = [], [], [], {}
exec(fn, ns)  # noqa: S102 — the real function, its globals faked
hand = ns["_hand_to_assist"]


class Assist:
    def __init__(self, configured=True, client=None, comes_back=True):
        self.cfg = {"provider": "claude", "api_key": "k"} if configured else {}
        self.turns = []
        self.client, self.comes_back = client, comes_back

    def load_config(self):
        return self.cfg

    def chat(self, client, ws, project, user, text, **kw):
        self.turns.append((user, text, kw))
        if self.comes_back and self.client is not None:
            self.client.states[CAM] = "recording"
        return {"reply": "Reloaded — nothing. Read its port: AV-Rack 6, PoE on, no link. Cycled it, read back off/on; camera recording.",
                "actions": [{"tool": "device_control"}], "trace": []}


class W:
    def report(self):
        return {"items": [{"entity": CAM, "name": "Driveway", "verdict": "offline", "area": "Outside"}]}


c = Client({CAM: "unavailable"})
a = Assist(client=c)
ns.update(_client=c, _assist=a, _watcher=W())
out = hand(CAM, reason="Fix pressed in Pro")
u, text, kw = a.turns[0]
check("the fault is handed to Assist as an engine-tier turn in the device's own session",
      (u.get("tech"), u.get("is_owner"), kw.get("session")), (True, True, "engine:%s" % CAM))
check("  …told the device, its verdict, and HOW to work: what was tried, the live state, the physical path, act and read back, never repeat a nothing-fix",
      all(w in text for w in ("Driveway", CAM, "offline", "recovery_history", "device_liveness", "device_port",
                              "reading back", "Do not repeat a fix that read back as changing nothing")))
check("  …recovered = the DEVICE read back alive after the turn, and the answer is Assist's own words",
      (out["recovered"], "camera recording" in out["message"], JOURNAL and JOURNAL[0][0].get("id") == "proos-engine"),
      (True, True, True))
c2 = Client({CAM: "unavailable"})
a2 = Assist(client=c2, comes_back=False)
ns.update(_client=c2, _assist=a2)
out2 = hand(CAM)
check("  …a turn after which the device still reads dead is NOT recovered, whatever the words", out2["recovered"], False)
# RE-PINNED WITH CAUSE (plan item 7, register 646, 1.0.806): this used to pin
# "with Assist unconfigured nothing runs". The 17 Sep definition of Pro Assist
# says the home works with Assist switched off, unreachable or unpaid — so
# without Assist ProOS runs the ONE recovery the installer bound in Pro for the
# device (else the platform's integration reload), reads back, and says Assist
# is not configured. The rule that survives: it SAYS so, and nothing invented.
ns.update(_assist=Assist(configured=False), _client=Client({CAM: "unavailable"}))
RAN.clear(); BINDINGS.clear()
out3 = hand(CAM)
check("  …with Assist unconfigured and nothing bound: the platform's integration reload runs, and it says Assist is not configured",
      (RAN, "not configured" in out3["message"]), ([(CAM, "reload_integration")], True))
RAN.clear(); BINDINGS[CAM] = {"method": "power_cycle", "plug": "switch.rack_outlet_3", "off_time": 10}
out4 = hand(CAM)
check("  …with a plug bound in Pro: the installer's power cycle runs (one act, his choice)",
      (RAN, out4.get("method")), ([(CAM, "power_cycle")], "power_cycle"))
BINDINGS.clear()
# the binding is found by DEVICE: Pro binds the media player, the watcher watches the remote
REM, MP = "remote.fr_atv", "media_player.fr_atv"
ns.update(_client=Client({REM: "unavailable"}, ents=[{"entity_id": REM, "device_id": "d"}, {"entity_id": MP, "device_id": "d"}]))
RAN.clear(); BINDINGS[MP] = {"method": "power_cycle", "plug": "switch.wattbox_fr_atv", "off_time": 10}
out5 = hand(REM)
check("  …the binding on the media player serves its remote (one platform device)", RAN, [(MP, "power_cycle")])
BINDINGS.clear()
S = bare(SRV)
check("Pro's Fix and the watcher's 'assist' action both run the hand-off; no ladder module exists",
      (S.count("_hand_to_assist(entity") >= 2, 'if action == "assist":' in S,
       os.path.exists(os.path.join(ROOT, "proos", "recovery.py"))), (True, True, False))

# 2 · the watcher
WT = bare(read("proos", "watcher.py"))
check("the watcher's recover action is 'assist', with grace for a model turn, and no reload rung",
      '"action": "assist"' in WT and '"grace": 240' in WT and '"action": "reload_integration"' not in WT)
check("  …and an OFFLINE device is handed over too (and, register 1019, one the platform calls UNAVAILABLE — as before 1019 it was the same device under the verdict 'offline')",
      "rt.verdict not in (V_INTEGRATION, V_OFFLINE, V_UNAVAILABLE)" in WT)

# 3 · device_recover is one act, read back
fn2 = SRV[SRV.index("def _reload_integration(entity, action, rec=None):"):SRV.index("_ENGINE_USER = {")]
ns2 = {"print": lambda *a, **k: LOG.append(a[0]), "_client": None,
       "_power_cycle": lambda e, r: True, "_poe_cycle": lambda e, r: True,
       "_entity_to_entry": lambda e: "entry1", "_reload_entry": lambda eid: True,
       "_hand_to_assist": lambda e: {"recovered": False}}
exec(fn2, ns2)  # noqa: S102
c3 = Client({CAM: "unavailable"})
ns2["_client"] = c3
check("a reload whose device still reads dead is NOT done", ns2["_reload_integration"](CAM, "reload_integration"), False)
c4 = Client({CAM: "recording"})
ns2["_client"] = c4
check("  …one whose device reads back alive is", ns2["_reload_integration"](CAM, "reload_integration"), True)
rec_src = S[S.index("def _recover(entity):"):S.index("def _port_facts(entity):")]
check("  …and Assist's device_recover words send it to the physical path, never 'recovered via reload'",
      "device_port" in rec_src and "recovered via" not in rec_src)

# 4 · Assist tools
from proos import assist as A  # noqa: E402

AS = read("proos", "assist.py")
check("Assist has device_port and platform_control_enable (pro-only), and device_recover no longer ends in flag_for_pro",
      ('"name": "device_port"' in AS, '"name": "platform_control_enable"' in AS,
       A._TOOL_GATES.get("platform_control_enable") == {"pro": True},
       "flag_for_pro" in AS.split('"name": "device_recover"')[1][:1400]), (True, True, True, False))


def runner(client, awareness):
    r = object.__new__(A.ToolRunner)
    r.client, r.awareness, r.actions, r.trace = client, awareness, [], []
    r.user = {"id": "u", "is_owner": True}
    return r


# register 874: device_control acts only on what a room holds — the stand-in registry assigns these switches to a room
rn = runner(Client({CTL: "on"}, ents=[{"entity_id": CTL, "area_id": "rack"}]), {"port_guard": lambda e: "port 12 feeds Office AP — other devices hang off it" if e == CTL else None})
out = rn.t_device_control({"entity_id": CTL, "action": "turn_off"})
check("device_control REFUSES to switch off a port the guard names — not possible, with the reason",
      out.get("error", "").startswith("refused: port 12 feeds Office AP"))
rn2 = runner(Client({"switch.plug": "off"}, ents=[{"entity_id": "switch.plug", "area_id": "lounge"}]), {"port_guard": lambda e: None})
check("  …any other switch is switched as before", rn2.t_device_control({"entity_id": "switch.plug", "action": "turn_off"}).get("ok"), True)
rn3 = runner(Client(), {"port": lambda e: {"entity_id": e, "port": {"gear": "AV-Rack", "port": 6}, "cycle_allowed": True,
                                          "cycle_refused_because": None, "platform_control": {"entity_id": CTL, "enabled": False}}})
o3 = rn3.t_device_port({"entity_id": CAM})
check("device_port hands over the reading, whether the port may be switched, and the platform's control with its enabled state",
      (o3["port"]["gear"], o3["cycle_allowed"], o3["platform_control"]), ("AV-Rack", True, {"entity_id": CTL, "enabled": False}))
rn4 = runner(Client(), {"watchers": lambda: {"items": [{"name": "Driveway", "area": "Outside", "entity": CAM, "state": "unavailable",
                                                        "reachable": False, "has_signal": True, "verdict": "offline",
                                                        "port": {"gear": "AV-Rack", "port": 6}, "recovery": "failed"}]}})
row = rn4.t_device_liveness({})["devices"][0]
check("device_liveness rows carry entity_id, the port reading and the recovery state",
      (row.get("entity_id"), (row.get("port") or {}).get("port"), row.get("recovery")), (CAM, 6, "failed"))
rn5 = runner(Client(), {"enable_control": lambda e: {"ok": True, "entity_id": e, "reporting": True}})
rn5._audit = lambda *a, **k: None
check("platform_control_enable enables and reads back", rn5.t_platform_control_enable({"entity_id": CTL}).get("reporting"), True)

# 5 · portpath
from proos import portpath as PP  # noqa: E402

POE = {"entity_id": CTL, "platform": "unifi", "unique_id": "poe-%s_6" % GEAR, "disabled_by": None, "device_id": "sw1"}
check("the platform's control is matched by the integration's own unique id",
      (PP.poe_control_for(Client(ents=[POE]), GEAR, 6) or {}).get("entity_id"), CTL)
c5 = Client(ents=[{"entity_id": CTL, "platform": "unifi", "unique_id": "x", "device_id": "sw1", "original_name": "Port 6 PoE"}],
            devs=[{"id": "sw1", "connections": [["mac", GEAR]]}])
check("  …else by the gear's device and the port's name", (PP.poe_control_for(c5, GEAR, 6) or {}).get("entity_id"), CTL)
c6 = Client(ents=[{"entity_id": "switch.other_port_6_poe", "platform": "unifi", "unique_id": "x", "device_id": "sw9", "original_name": "Port 6 PoE"}],
            devs=[{"id": "sw9", "connections": [["mac", "ff:ff:ff:ff:ff:ff"]]}])
check("  …never a name pattern on some other switch", PP.poe_control_for(c6, GEAR, 6), None)
DEV = [{"mac": GEAR, "name": "AV-Rack", "uplink": {}},
       {"mac": "aa:bb:cc:dd:ee:02", "name": "Office AP", "uplink": {"uplink_mac": GEAR, "uplink_remote_port": 12}}]
CL = [{"ip": "192.168.8.50", "sw_mac": GEAR, "sw_port": 6}, {"ip": "192.168.8.51", "sw_mac": GEAR, "sw_port": 7},
      {"ip": "192.168.8.52", "sw_mac": GEAR, "sw_port": 7}, {"ip": "192.168.8.240", "sw_mac": GEAR, "sw_port": 8}]
check("the guard: a clean port → None; an uplink, a shared port, the box's port → the reason",
      (PP.port_guard(DEV, CL, GEAR, 6), "feeds Office AP" in PP.port_guard(DEV, CL, GEAR, 12),
       "carries 2 devices" in PP.port_guard(DEV, CL, GEAR, 7), "carries this box" in PP.port_guard(DEV, CL, GEAR, 8, ["192.168.8.240"])),
      (None, True, True, True))
check("  …and the box's own addresses come from the Supervisor, never typed", "def _box_ips" in S and '"/network/info"' in S)

# 6 · the doctrine
DOC = read("proos", "knowledge", "diagnosis.md").lower()
check("the doctrine: a nothing-fix is not repeated, flagging is the last resort, the physical path is next, the platform's controls within the guard",
      all(w in DOC for w in ("not tried again", "last resort", "physical path", "platform's own controls", "refused at the source")))
check("  …and it names no brand and no scenario rule",
      not any(w in DOC for w in ("unifi", "hikvision", "camera rule", "network change rule", "home assistant")))

print("\n%d checks passed, %d failed%s" % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

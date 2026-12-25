"""The physical toolbox: what the cables actually say.
Run: python3 tests/unifi_physical_bench.py

DAVE, 16 AUGUST 2026 — the product's foundational law:

    "This entire product is based on building a toolbox of PHYSICAL tools that
     can be used by the installer, Assist or homeowner. NOTHING is virtual — so
     if built this way, nothing can physically give incorrect information."

STEP ONE of the rule inventory. `unifinet` has always read the controller's
CLIENT list (for PoE mapping and VLAN evidence) and never its DEVICE list —
the switches, access points and gateways, each with a port table carrying link
state, negotiated speed and PoE watts actually flowing.

That omission is why nine rules exist. The biggest of them, `OFFNET_WHEN_OFF`,
was written to stand in for a question the port answers outright:

    Is this television switched off, or has something cut it off?

A TV asleep sits on a port that is UP and enabled, drawing no PoE because a TV
is not powered over ethernet. A TV behind a dead switch has no port at all,
because the switch is not reporting. **Two different physical facts, no rule
required.**

WHAT THIS BENCH PINS
--------------------
 1. gear is read from the controller's own device list, not fingerprinted
 2. a port reading is electrical state: link, enable, speed, PoE watts
 3. every unknown is None — never a default, never a stand-in
 4. a wireless client HAS no switch port, and saying so is a fact
 5. uplinks are followed, so a dead switch's downstream gear is known rather
    than inferred from timing
 6. an unreachable controller yields nothing, and nothing is not "all clear"
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import unifinet as un  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


SW = "aa:bb:cc:00:00:01"       # the Bedroom switch Dave unplugs
CORE = "aa:bb:cc:00:00:99"     # the core switch it hangs off
AP = "aa:bb:cc:00:00:22"       # an access point fed BY the bedroom switch
TV = "11:11:11:11:11:11"
SHIELD = "22:22:22:22:22:22"
PHONE = "33:33:33:33:33:33"


def port(idx, up=True, enable=True, speed=1000, poe=False, watts=None):
    p = {"port_idx": idx, "up": up, "enable": enable, "speed": speed}
    if poe:
        p["poe_enable"] = True
        p["poe_power"] = "%.2f" % (watts if watts is not None else 0.0)
    return p


def devices(sw_online=True):
    d = [
        {"mac": CORE, "name": "AV-Rack - USW-48", "model": "USW48",
         "type": "usw", "state": 1,
         "port_table": [port(1), port(2)]},
        {"mac": AP, "name": "Bedroom - AP", "model": "U6", "type": "uap",
         "state": 1, "uplink": {"uplink_mac": SW}, "port_table": []},
    ]
    if sw_online:
        d.append({
            "mac": SW, "name": "Bedroom - TV", "model": "USWFlexMini",
            "type": "usw", "state": 1, "uplink": {"uplink_mac": CORE},
            "port_table": [
                port(1, up=True, enable=True, speed=1000),      # the TV, awake
                port(2, up=False, enable=True, speed=0),        # TV asleep
                port(3, up=False, enable=False, speed=0),       # port disabled
                port(4, up=True, enable=True, speed=1000,
                     poe=True, watts=6.4),                      # PoE flowing
                port(5, up=True, enable=True, poe=True, watts=0.0),
            ]})
    return d


CLIENTS = [
    {"mac": TV, "ip": "192.168.1.160", "sw_mac": SW, "sw_port": 2,
     "is_wired": True},
    {"mac": SHIELD, "ip": "192.168.1.189", "sw_mac": SW, "sw_port": 1,
     "is_wired": True},
    {"mac": PHONE, "ip": "192.168.1.50", "sw_mac": SW, "sw_port": 1,
     "is_wired": False},
]


# ── 1 · gear comes from the controller, not from fingerprinting ───────────
g = un.gear_list(devices())
check("the controller's own device list IS the gear list", len(g), 3)
check("  …named as the installer named it", g[SW]["name"], "Bedroom - TV")
check("  …carrying its type", g[AP]["type"], "uap")
check("  …and whether it is online", g[SW]["online"], True)
check("a device with NO state is unknown, not offline",
      un.gear_list([{"mac": SW}])[SW]["online"], None)

# ── 2 · THE QUESTION OFFNET_WHEN_OFF STANDS IN FOR ─────────────
# A TV asleep: its port is present, enabled, and simply has no link.
r = un.port_reading(devices(), SW, 2)
check("a sleeping TV's port EXISTS and is enabled", r["enabled"], True)
check("  …with no link — which is what 'asleep' physically looks like",
      r["link"], False)
check("  …on gear that is itself online", r["gear_online"], True)
check("  …and it names the switch it is on", r["gear"], "Bedroom - TV")

# The same TV with the switch pulled: there is no port to read at all.
check("with the switch unplugged there is NO port reading — a different fact "
      "entirely, not the same one",
      un.port_reading(devices(sw_online=False), SW, 2), None)

# and an awake device is plainly different again
check("an awake device has link", un.port_reading(devices(), SW, 1)["link"],
      True)

# ── 3 · PoE is watts, not configuration ──────────────────────────────────
check("a PoE port actually delivering reports power flowing",
      un.port_reading(devices(), SW, 4)["poe"], True)
check("  …and how much", un.port_reading(devices(), SW, 4)["watts"], 6.4)
check("a PoE port configured but delivering 0 W is NOT delivering",
      un.port_reading(devices(), SW, 5)["poe"], False)
check("a port with no PoE at all says so, rather than claiming zero",
      un.port_reading(devices(), SW, 2)["poe"], None)

# ── 4 · a disabled port is its own fact ──────────────────────────────────
d3 = un.port_reading(devices(), SW, 3)
check("an administratively DISABLED port is reported as disabled",
      d3["enabled"], False)
check("  …and is not confused with a device being asleep", d3["link"], False)

# ── 5 · unknowns are None, always ────────────────────────────────────────
# CAUGHT BY MUTATION TESTING, 16 Aug: the first version of this section only
# checked ports that do not exist. Every fixture port set `up` and `enable`
# explicitly, so the None-defaulting path was never exercised — changing
# `link` to default False instead of None left the bench GREEN. A firmware or
# API change that stops reporting a field would then have read as "no link",
# which is precisely the empty-answer-as-real-answer shape this codebase keeps
# hitting. A port that reports NOTHING about itself is now driven directly.
SILENT = [{"mac": SW, "name": "Bedroom - TV", "type": "usw", "state": 1,
           "port_table": [{"port_idx": 9}]}]        # no up, no enable, no poe
s9 = un.port_reading(SILENT, SW, 9)
check("a port that reports no link field reads UNKNOWN, not 'no link'",
      s9["link"], None)
check("  …and no enable field reads UNKNOWN, not 'disabled'",
      s9["enabled"], None)
check("  …and no PoE field reads UNKNOWN, not 'no power'", s9["poe"], None)
check("  …and its watts are unknown too", s9["watts"], None)

check("a port that does not exist reads None",
      un.port_reading(devices(), SW, 47), None)
check("gear that does not exist reads None",
      un.port_reading(devices(), "de:ad:be:ef:00:00", 1), None)
check("no devices at all reads None", un.port_reading([], SW, 1), None)

# ── 6 · finding where a device is plugged in ─────────────────────────────
cp = un.client_port(devices(), CLIENTS, mac=TV)
check("a client is traced to its physical port", (cp["gear"], cp["port"]),
      ("Bedroom - TV", 2))
check("  …and can be found by IP too",
      un.client_port(devices(), CLIENTS, ip="192.168.1.189")["port"], 1)
check("A WIRELESS client has no switch port, and that is stated as None — "
      "never invented", un.client_port(devices(), CLIENTS, mac=PHONE), None)
check("an unknown client is None, not a default",
      un.client_port(devices(), CLIENTS, mac="ff:ff:ff:ff:ff:ff"), None)

# ── 7 · uplinks: what a dead switch takes with it ────────────────────────
check("the bedroom switch hangs off the core switch",
      un.uplink_of(devices(), SW), CORE)
check("the AP is fed BY the bedroom switch", un.uplink_of(devices(), AP), SW)
check("so the AP is known to be downstream of it — no timing involved",
      un.fed_by(devices(), SW), [AP])
check("  …and the core switch feeds both, transitively",
      un.fed_by(devices(), CORE), sorted([SW, AP]))
check("gear with nothing under it takes nothing down",
      un.fed_by(devices(), AP), [])

# ── 8 · blind is not all-clear ───────────────────────────────────────────
check("no controller data -> no gear, which is NOT 'no gear exists'",
      un.gear_list([]), {})
check("  …and no client can be placed", un.client_port([], [], mac=TV), None)
check("  …and nothing is claimed downstream", un.fed_by([], SW), [])


# ── 9 · THE READING RIDES THE AWARENESS REPORT, JUDGED BY NOBODY ──────────
# Step 2 of the rule inventory. `OFFNET_WHEN_OFF` cannot be deleted until the
# fact that replaces it has been OBSERVED on a real home — predicting how a
# television's network port behaves in standby would be the same mistake in a
# new hat. So the reading is carried as facts, and no verdict consumes it yet.
#
# These pin that it arrives intact, that a watcher with NO controller behaves
# exactly as it always did, and that a port feed which THROWS can never take
# the awareness layer down with it.
from proos.watcher import Watcher                                # noqa: E402


class _C:
    def __init__(self, st):
        self.states = st

    def snapshot(self, eids):
        return {e: {"state": self.states[e]} for e in eids if e in self.states}


W = [{"name": "Bedroom TV", "kind": "display", "entity": "media_player.tv",
      "healthy_when": "available", "ignore_states": [], "fault_after": 45,
      "power_aware": True, "guidance": "g"}]

_w = Watcher(_C({"media_player.tv": "off"}), watches=list(W),
             now=lambda: 1.0)
_w.port_fn = lambda e: un.port_reading(devices(), SW, 2)
_w.tick()
it = _w.report()["items"][0]
check("the physical reading rides the awareness report", it["port"]["port"], 2)
check("  …carrying link state", it["port"]["link"], False)
check("  …and naming the switch", it["port"]["gear"], "Bedroom - TV")

_w2 = Watcher(_C({"media_player.tv": "off"}), watches=list(W), now=lambda: 1.0)
_w2.tick()
check("a home with NO controller reports port: None, and is otherwise "
      "untouched", _w2.report()["items"][0]["port"], None)


def _boom(_e):
    raise RuntimeError("controller unreachable")


_w3 = Watcher(_C({"media_player.tv": "off"}), watches=list(W), now=lambda: 1.0)
_w3.port_fn = _boom
_w3.tick()
check("a port feed that THROWS cannot take awareness down with it",
      _w3.report()["items"][0]["port"], None)
check("  …and the device is still watched normally",
      _w3.report()["items"][0]["status"], "ok")


# ── 10 · THE TOOLBOX REPORTS ON ITSELF ────────────────────────────────────
# Dave, 16 Aug: the port line shipped and simply did not appear on his box —
# no line, no reason, nothing to act on. A tool that cannot answer must SAY it
# cannot answer, in one sentence, where the answer would have been.
_w4 = Watcher(_C({"media_player.tv": "off"}), watches=list(W), now=lambda: 1.0)
_w4.tick()
_p = _w4.report()["physical"]
check("with nothing wired, the report says the toolbox is unavailable",
      _p["available"], False)
check("  …and gives a reason, never a blank", bool(_p["why"]), True)

_w5 = Watcher(_C({"media_player.tv": "off"}), watches=list(W), now=lambda: 1.0)
_w5.physical_status_fn = lambda: {"available": True, "gear": 3,
                                  "addressable": 16, "why": ""}
_w5.tick()
check("a connected controller reports available", 
      _w5.report()["physical"]["available"], True)
check("  …and how much it can see", _w5.report()["physical"]["gear"], 3)


def _blow():
    raise RuntimeError("controller refused")


_w6 = Watcher(_C({"media_player.tv": "off"}), watches=list(W), now=lambda: 1.0)
_w6.physical_status_fn = _blow
_w6.tick()
_p6 = _w6.report()["physical"]
check("a status call that FAILS still reports unavailable with a reason",
      (_p6["available"], bool(_p6["why"])), (False, True))
check("  …and the awareness list is otherwise unharmed",
      _w6.report()["items"][0]["status"], "ok")

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

"""A device that is off is judged by its switch port, not by its class.
Run: python3 tests/dark_device_port_bench.py

DAVE, 16 AUGUST 2026: *"Deliver what you say you are going to deliver."*

What was promised in the morning and not delivered all day: **`OFFNET_WHEN_OFF`
replaced by the switch port.** It was the first item on the rule inventory, and
eight builds went past it.

THE PIECE THAT WAS MISSING, and it only appeared once the port readings were
live on his own box: **a device that is off leaves the controller's ACTIVE
CLIENT table.** Every awake device on his Health page had a port line; both
dark televisions had none. So the port cannot be found by asking "where is this
client" — it has to be REMEMBERED from when the device was last seen, and then
read from the switch's own present-tense port table.

Remembering is not inferring. *"This device was on Bedroom - TV port 5 when it
was last seen"* is a recorded observation. The reading taken from that port is
the switch answering about it now.

WHAT THE MEASUREMENT REPLACES
-----------------------------
When ProOS can see a device's port and that switch is healthy, two independent
sources agree:

    the integration says the device is off
    the switch says its port exists, is enabled, and the switch is up

A device reporting itself off, on a port that exists, on a switch that is up,
is off. **Arithmetic over two facts — no class list, no brand, no scenario.** A
television, a streamer and an amplifier are judged identically.

WHAT REMAINS, HONESTLY
----------------------
`OFFNET_WHEN_OFF` is NOT deleted. It now does exactly one job: the fallback for
a home where the port cannot be read at all — no controller, or gear that is
not reporting. That is case ① of the inventory (no tool exists) rather than
case ② (a tool exists and was not used). **The claim is that the rule shrank to
a fallback, not that it is gone.** Overclaiming here would be the same fault as
everything else this file exists to prevent.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos.watcher import Watcher, V_NOPATH  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


TV = "media_player.bedroom_tv"
TVW = "device_tracker.bedroom_tv"
BOX = "remote.bedroom_shield"
BOXW = "device_tracker.shield_bedroom"

# the switch is up, the port is there, nothing is plugged in and awake
PORT_DARK = {"gear": "Bedroom - TV", "gear_mac": "aa:bb:cc:00:00:01", "port": 5,
             "gear_online": True, "link": False, "enabled": True, "speed": 0,
             "poe": None, "watts": None, "remembered": True}
PORT_LIVE = dict(PORT_DARK, link=True, speed=1000, remembered=False)
# the switch itself has stopped reporting
PORT_GONE = dict(PORT_DARK, gear_online=False, link=None, enabled=None)


class Client:
    def __init__(self):
        self.states = {}

    def snapshot(self, eids):
        return {e: {"state": self.states[e]} for e in eids if e in self.states}


def mk(kind, entity, witness, port=None, gear=()):
    c = Client()
    t = {"now": 4_000_000.0}
    w = [{"name": "Device", "kind": kind, "entity": entity,
          "healthy_when": "available", "ignore_states": [], "fault_after": 45,
          "power_aware": True, "reach": {"sensor": witness},
          "guidance": "g", "guidance_wedged": "gw"}]
    wa = Watcher(c, watches=w, now=lambda: t["now"])
    wa.gear_down_fn = lambda: list(gear)
    if port is not None:
        wa.port_fn = lambda e: port
    return wa, c, t


def run(w, t, secs=200, step=10):
    end = t["now"] + secs
    w.tick()
    while t["now"] < end:
        t["now"] += step
        w.tick()
    return w.report()["items"][0]


# ── 1 · THE DELIVERY: a dark TV judged by its port, not by being a TV ─────
w, c, t = mk("display", TV, TVW, port=PORT_DARK)
c.states[TV] = "off"
c.states[TVW] = "not_home"            # the panel has left the network
i = run(w, t)
check("a TV off, on a live switch, on a port that exists -> nothing is raised",
      i["status"], "ok")

# ── 2 · AND THE SAME IS TRUE OF A DEVICE THAT IS NOT A TV ────────────────
# This is the whole point. The old rule reached this answer only for displays.
# The measurement reaches it for anything, because it never asks what the
# device is.
w2, c2, t2 = mk("media", BOX, BOXW, port=PORT_DARK)
c2.states[BOX] = "off"
c2.states[BOXW] = "not_home"
check("a STREAMER off, on the same evidence, is judged identically — the "
      "verdict no longer depends on what kind of device it is",
      run(w2, t2)["status"], "ok")

w3, c3, t3 = mk("audio", BOX, BOXW, port=PORT_DARK)
c3.states[BOX] = "off"
c3.states[BOXW] = "not_home"
check("  …and so is an amplifier", run(w3, t3)["status"], "ok")

# ── 3 · THE SWITCH TEST STILL FAULTS (register 147 must not regress) ──────
w4, c4, t4 = mk("display", TV, TVW, port=PORT_GONE, gear=["Bedroom - TV"])
c4.states[TV] = "off"
c4.states[TVW] = "not_home"
i4 = run(w4, t4)
check("THE SWITCH TEST: with the switch itself offline the TV is NOT normal",
      i4["status"] == "ok", False)
check("  …and it is called no network path, not a broken television",
      i4["verdict"], V_NOPATH)

# ── 4 · a device that claims to be ON while its port is dark ─────────────
w5, c5, t5 = mk("media", BOX, BOXW, port=PORT_DARK)
c5.states[BOX] = "on"                 # the integration insists it is on
c5.states[BOXW] = "not_home"
check("a device claiming to be ON with no link on its port still FAULTS — "
      "agreement is what excuses a device, not the port alone",
      run(w5, t5)["status"], "fault")

# ── 5 · an UNAVAILABLE device is still a fault, port or no port ──────────
w6, c6, t6 = mk("media", BOX, BOXW, port=PORT_DARK)
c6.states[BOX] = "unavailable"
c6.states[BOXW] = "not_home"
check("an unavailable device is not excused by a healthy switch",
      run(w6, t6)["status"], "fault")

# ── 6 · a live port and a device that says off: also fine ───────────────
w7, c7, t7 = mk("media", BOX, BOXW, port=PORT_LIVE)
c7.states[BOX] = "off"
c7.states[BOXW] = "home"
check("a device off with its port UP is equally unremarkable",
      run(w7, t7)["status"], "ok")

# ── 7 · THE FALLBACK, STATED HONESTLY ───────────────────────────────────
# With NO port readable, `OFFNET_WHEN_OFF` still decides — and that is the
# ONLY thing it now does. The rule shrank to a fallback; it was not deleted,
# and this bench says so rather than letting the register overclaim.
w8, c8, t8 = mk("display", TV, TVW)          # no port_fn at all
c8.states[TV] = "off"
c8.states[TVW] = "not_home"
check("no controller: a dark TV still rests, on the declared class fact",
      run(w8, t8)["status"], "ok")

w9, c9, t9 = mk("media", BOX, BOXW)          # no port_fn, not a display
c9.states[BOX] = "off"
c9.states[BOXW] = "not_home"
check("no controller: a dark STREAMER still faults, exactly as on 8 Aug — "
      "nothing about existing homes changed",
      run(w9, t9)["status"], "fault")

# ── 8 · a port feed that fails is the same as no feed ───────────────────
def _boom(_e):
    raise RuntimeError("controller unreachable")


w10, c10, t10 = mk("display", TV, TVW)
w10.port_fn = _boom
c10.states[TV] = "off"
c10.states[TVW] = "not_home"
check("a port feed that THROWS falls back, it does not accuse",
      run(w10, t10)["status"], "ok")

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

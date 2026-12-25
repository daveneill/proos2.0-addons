"""A panel is only RESTING when the network is up.
Run: python3 tests/panel_nopath_bench.py

FINDING A-8 — DAVE'S SWITCH TEST, 16 AUGUST 2026, ON THE LIVE BOX.

He pulled the data switch feeding the Bedroom TV, the Bedroom Apple TV and the
Bedroom Shield. Only the Shield went red. Read from his box afterwards:

    Bedroom Shield    remote.bedroom_shield          unavailable   -> FAULT
    Bedroom TV        media_player.bedroom_tv        off           -> "normal"
    Bedroom Apple TV  remote.bedroom_..._apple_tv    on (stale)    -> "normal"

**The Bedroom TV is the defect this bench closes.** Its witness got it RIGHT —
the probe failed, the panel was gone. ProOS threw the answer away, because a
`display` that is off and off-network is "resting" (the 9 Aug class fact). And
on the SAME Health page, the infrastructure card listed that very TV among the
devices the dead switch had taken down.

**ProOS held both facts and let the comfortable one win.** Shape 1 — one
question answered in two places. It also shows why the 9 Aug claim that "the
switch test still escalates" was wrong: room_offline requires EVERY witnessed
device in the room to be lost, and one stale tracker is enough to stop it.

THE CLASS FACT IS NOT WEAKENED. Dave, while this was being built: *"We said a
while back that TVs use a MAC address to turn on, as when they are off the
network port is asleep."* Correct, and still honoured — a TV that is off on a
HEALTHY network is resting and silent, exactly as before. What A-8 adds is the
precondition that was always implied: the exemption describes a panel that left
the network ON ITS OWN. A sleeping port and a dead port both refuse the probe,
so once the switch is down ProOS cannot tell them apart — and says so,
rather than settling on "normal".

REWRITTEN 16 Aug (Core 1.0.435), UNDER DAVE'S RULING — every assertion kept,
none weakened, the mechanism behind them corrected. When this bench was
written, "the switch is down" was a HOUSE-WIDE flag, and A-8's verdict rode on
it. Within a day that flag accused a Living Room TV of a Bedroom switch,
three times, while HA's own activity log showed nothing for that device.
Dave: "if it was reading actual not virtual it would not be able to be wrong"
— "we agreed no rules and it kept writing another rule."

So the conviction is now PHYSICAL and PER-DEVICE: `no_path` may only come
from THIS device's own switch-port reading (gear_online False). This harness
now wires that reading, so every check below — the verdict, the guidance
wording, the recovery — drives the real mechanism. A device with NO reading
is judged on its own witnesses only (§2n below); the dead switch itself is
still reported by healthmon's infra card and monitor's room card, which read
the switch. The house-wide flag no longer touches any device's verdict.

WHAT THIS BENCH DRIVES: `Watcher.tick()` and `Watcher.report()`. Real calls.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos.watcher import (Watcher, FAULT, OK, STANDBY,          # noqa: E402
                           V_OFFLINE, V_NOPATH)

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
TVW = "device_tracker.bedroom_tv_probe"
BOX = "remote.bedroom_shield"
BOXW = "device_tracker.shield_bedroom"


class Client:
    def __init__(self):
        self.states = {}

    def snapshot(self, eids):
        return {e: {"state": self.states[e]} for e in eids if e in self.states}


def mk(gear=(), ports=None):
    """A Bedroom-shaped home: one panel, one always-on streaming box.
    `ports` maps entity -> its OWN switch-port reading (1.0.435: the only
    thing that may convict a path). `gear` still feeds gear_down_fn — used by
    guidance naming fallback only, never by a verdict."""
    c = Client()
    t = {"now": 3_000_000.0}
    ws = [{"name": "Bedroom TV", "kind": "display", "entity": TV,
           "healthy_when": "available", "ignore_states": [], "fault_after": 45,
           "power_aware": True, "platform": "samsungtv",
           "reach": {"sensor": TVW}, "guidance": "g", "guidance_wedged": "gw"},
          {"name": "Bedroom Shield", "kind": "media", "entity": BOX,
           "healthy_when": "available", "ignore_states": [], "fault_after": 30,
           "power_aware": True, "platform": "androidtv_remote",
           "reach": {"sensor": BOXW}, "guidance": "g", "guidance_wedged": "gw"}]
    w = Watcher(c, watches=ws, now=lambda: t["now"])
    w.gear_down_fn = lambda: list(gear)
    if ports is not None:
        w.port_fn = lambda ent: ports.get(ent)
    return w, c, t


# The physical reading that convicts: this device's own switch, offline.
DEADPORT = {"gear": "Bedroom - TV", "port": 3, "gear_online": False}
DEADPORT_BOX = {"gear": "Bedroom - TV", "port": 4, "gear_online": False}


def run(w, t, secs=200, step=10):
    end = t["now"] + secs
    w.tick()
    while t["now"] < end:
        t["now"] += step
        w.tick()


def item(w, name):
    return [i for i in w.report()["items"] if i["name"] == name][0]


# ── 1 · THE CLASS FACT, UNTOUCHED: a TV asleep on a healthy network ───────
# Dave's rule, restated 16 Aug: the port sleeps when the TV is off. ProOS must
# stay silent. If this check ever goes red, A-8 has broken the thing it was
# explicitly told not to break.
w, c, t = mk(gear=())                       # network healthy
c.states[TV] = "off"
c.states[TVW] = "not_home"                  # port asleep — expected
c.states[BOX] = "on"
c.states[BOXW] = "home"
run(w, t)
check("a TV off on a HEALTHY network is RESTING — the port is asleep, and "
      "ProOS says nothing", item(w, "Bedroom TV")["status"], "ok")
check("  …no verdict is raised against it", item(w, "Bedroom TV")["verdict"],
      OK)

# ── 2 · THE SWITCH TEST: the same TV, with ITS OWN switch reading dead ─────
w2, c2, t2 = mk(gear=["Bedroom - TV"],
                ports={TV: DEADPORT, BOX: DEADPORT_BOX})
c2.states[TV] = "off"
c2.states[TVW] = "not_home"                 # identical evidence to case 1
c2.states[BOX] = "unavailable"
c2.states[BOXW] = "home"                    # UniFi has not caught up (stale)
run(w2, t2)
tv = item(w2, "Bedroom TV")
check("THE DEFECT DAVE PHOTOGRAPHED: with its switch down, the TV no longer "
      "reads normal", tv["status"] == "ok", False)
check("  …it is NOT called offline either — that would blame the television",
      tv["verdict"] == V_OFFLINE, False)
check("  …the verdict is NO NETWORK PATH", tv["verdict"], V_NOPATH)

# ── 3 · the words send the installer to the right job ─────────────────────
g = tv["guidance"] or ""
check("the guidance NAMES the offline gear", "Bedroom - TV" in g)
check("  …states there is no network path to the device",
      "no network path" in g)
check("  …and admits what ProOS cannot tell, rather than choosing",
      "cannot tell the two apart" in g)
check("  …explaining the sleeping port, so the fact is not lost",
      "port" in g and "sleeps" in g)
check("  …it does NOT send anyone to check the television's power",
      "power" in g.lower(), False)
check("  …and says it clears itself when the network returns",
      "clears by itself" in g)

# ── 2n · NO READING, NO OPINION (Dave's ruling, 1.0.435) ───────────────────
# The same TV, the same evidence, but ProOS has NO port reading for it. Its
# own readings decide: off + witness-gone is the resting pattern. The dead
# switch elsewhere in the house may not touch this verdict — that borrowed
# evidence is how the Living Room TV was accused three times.
w2n, c2n, t2n = mk(gear=["Bedroom - TV"])   # no ports wired at all
c2n.states[TV] = "off"
c2n.states[TVW] = "not_home"
c2n.states[BOX] = "on"
c2n.states[BOXW] = "home"
run(w2n, t2n)
check("NO READING, NO OPINION: with no port reading of its own, a dark TV "
      "rests on its own readings — the house-wide flag convicts nobody",
      item(w2n, "Bedroom TV")["status"], "ok")

# ── 4 · the always-on box, once its witness catches up ────────────────────
# A-8 is not a display rule — it is a NETWORK rule. Any device whose own
# switch reads dead is a path problem, not a broken device.
w2b, c2b, t2b = mk(gear=["Bedroom - TV"],
                   ports={TV: DEADPORT, BOX: DEADPORT_BOX})
c2b.states[TV] = "off"
c2b.states[TVW] = "not_home"
c2b.states[BOX] = "unavailable"
c2b.states[BOXW] = "not_home"               # UniFi has now caught up
run(w2b, t2b)
box = item(w2b, "Bedroom Shield")
check("the streaming box faults (its integration is dead)",
      box["status"], "fault")
check("  …diagnosed as NO PATH, not as a broken device", box["verdict"],
      V_NOPATH)
check("  …and its guidance clears the device of blame",
      "has not been shown to be faulty" in (box["guidance"] or ""))

# ── 4b · SWITCH WINS: the stale 'home' loses to the device's own reading ───
# CLOSED 16 Aug (Core 1.0.434, Dave's ruling; live datapoint: UniFi keeps a
# client at `home` for ~10 MINUTES after its switch dies). The box's tracker
# still says 'home'; its own port says its switch is OFFLINE. The physical
# reading convicts. The old assertion here ("stale home reads as
# integration-wedged") described the house-flag era and the ten-minute lie
# Dave watched twice; where a device has NO reading, a positive tracker still
# stands — that case is pinned in watcher_scoped_gear_bench §5.
box_stale = item(w2, "Bedroom Shield")
check("SWITCH WINS: a stale 'home' loses to this device's own dead switch",
      box_stale["verdict"], V_NOPATH)
check("  …and the signal is 'cut', not 'confirmed two ways'",
      box_stale["signal"], "cut")

# ── 5 · recovery: the switch comes back ───────────────────────────────────
w3, c3, t3 = mk(gear=["Bedroom - TV"], ports={TV: DEADPORT})
c3.states[TV] = "off"
c3.states[TVW] = "not_home"
c3.states[BOX] = "on"
c3.states[BOXW] = "home"
run(w3, t3)
check("while its own switch reads dead the TV holds its no-path verdict",
      item(w3, "Bedroom TV")["verdict"], V_NOPATH)
w3.port_fn = lambda ent: {TV: {"gear": "Bedroom - TV", "port": 3,
                               "gear_online": True, "link": False}}.get(ent)
w3.gear_down_fn = lambda: []                # switch plugged back in
run(w3, t3, secs=60)
check("the switch returning clears it with no further action",
      item(w3, "Bedroom TV")["status"], "ok")

# ── 6 · gear down does NOT invent faults out of nothing ───────────────────
# A device that is perfectly healthy is untouched. A dead switch elsewhere is
# not licence to accuse the whole house.
w4, c4, t4 = mk(gear=["AV-Rack - USW-48"])
c4.states[TV] = "on"
c4.states[TVW] = "home"
c4.states[BOX] = "on"
c4.states[BOXW] = "home"
run(w4, t4)
check("a device answering normally is untouched while other gear is down",
      item(w4, "Bedroom TV")["status"], "ok")
check("  …and so is the always-on box", item(w4, "Bedroom Shield")["status"],
      "ok")

# ── 7 · a wedged integration is still a wedged integration ────────────────
# Device REACHABLE but its entity is dead -> integration fault, even with gear
# down elsewhere. The witness answering "home" is positive evidence and it wins.
w5, c5, t5 = mk(gear=["AV-Rack - USW-48"])
c5.states[TV] = "on"
c5.states[TVW] = "home"
c5.states[BOX] = "unavailable"
c5.states[BOXW] = "home"                    # the box IS on the network
run(w5, t5)
check("reachable + dead entity is still diagnosed as the INTEGRATION, "
      "not the network", item(w5, "Bedroom Shield")["verdict"], "integration")

# ── 8 · no wiring at all -> behaves exactly as before ─────────────────────
w6, c6, t6 = mk()
del w6.gear_down_fn
c6.states[TV] = "off"
c6.states[TVW] = "not_home"
c6.states[BOX] = "on"
c6.states[BOXW] = "home"
run(w6, t6)
check("with no gear feed wired, a dark TV rests exactly as it always did",
      item(w6, "Bedroom TV")["status"], "ok")

# and a feed that throws is the same as no feed (fail open, never a fault storm)
w7, c7, t7 = mk()


def _boom():
    raise RuntimeError("healthmon unavailable")


w7.gear_down_fn = _boom
c7.states[TV] = "off"
c7.states[TVW] = "not_home"
c7.states[BOX] = "on"
c7.states[BOXW] = "home"
run(w7, t7)
check("a gear feed that FAILS is treated as 'no evidence', never as an outage",
      item(w7, "Bedroom TV")["status"], "ok")

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

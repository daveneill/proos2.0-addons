"""The device's OWN switch decides — and it outranks a stale tracker.
Run: python3 tests/watcher_scoped_gear_bench.py

FAILURE RECORD D-1 + DAVE'S RULING, 16 AUGUST 2026.

`watcher` decided single devices with a HOUSE-WIDE list of offline gear
(`_gear_down()`), so a dead switch in the Bedroom changed the verdicts of
devices in the Living Room that had nothing to do with it. His screenshot:
the only two devices accused were the two with no port line.

And the second half, from his live test this morning: he pulled the Bedroom
switch and the Bedroom Apple TV read **"normal · confirmed two ways"** for
TEN MINUTES — the UniFi tracker takes that long to time a client out, and a
stale positive witness beat the physical fact printed on the same row:
"switch OFFLINE". Dave's ruling, quoted:

    "Switch wins. If the device's own switch is offline, a stale tracker
     can't confirm anything. The row says 'no network path' and stops
     claiming 'confirmed two ways'."

That RE-WRITES the pin panel_nopath_bench.py §4b set deliberately on 16 Aug
("a stale 'home' still reads as integration-wedged"). It is not weakened —
the case it protected (positive evidence beats inference) still holds
WHEREVER ProOS cannot see the device's own port. The live datapoint that pin
was waiting for (UniFi client timeout ≈ 10 minutes) is now on record.

WHAT IS DELIBERATELY UNCHANGED — pinned in §5 below and in panel_nopath_bench:
where NO port can be read for a device, the house-wide fallback runs exactly
as before. The rule survives where nothing can be measured, and it is stated
here rather than claimed deleted (the lesson of register 166/167 and §3 of
the failure record). What a NO-READING device should say while gear is down
is Dave's open question and is NOT answered by this build.

WHAT THIS BENCH DRIVES: `Watcher.tick()` and `Watcher.report()`. Real calls.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos.watcher import (Watcher, FAULT, OK,                    # noqa: E402
                           V_OFFLINE, V_INTEGRATION, V_NOPATH)

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


ATV = "remote.bedroom_apple_tv"
ATVW = "device_tracker.bedroom_apple_tv"
LTV = "media_player.living_room_tv"
LTVW = "device_tracker.living_room_tv"


class Client:
    def __init__(self):
        self.states = {}

    def snapshot(self, eids):
        return {e: {"state": self.states[e]} for e in eids if e in self.states}


def mk(gear=(), ports=None):
    """Two rooms: an always-on box in the Bedroom, a panel in the Living Room.
    `ports` maps entity -> the port reading its own switch reports, or None."""
    c = Client()
    t = {"now": 3_000_000.0}
    ws = [{"name": "Bedroom Apple TV", "kind": "media", "entity": ATV,
           "healthy_when": "available", "ignore_states": [], "fault_after": 30,
           "power_aware": True, "platform": "apple_tv",
           "reach": {"sensor": ATVW}, "guidance": "g", "guidance_wedged": "gw"},
          {"name": "Living Room TV", "kind": "display", "entity": LTV,
           "healthy_when": "available", "ignore_states": [], "fault_after": 45,
           "power_aware": True, "platform": "samsungtv",
           "reach": {"sensor": LTVW}, "guidance": "g", "guidance_wedged": "gw"}]
    w = Watcher(c, watches=ws, now=lambda: t["now"])
    w.gear_down_fn = lambda: list(gear)
    if ports is not None:
        w.port_fn = lambda ent: ports.get(ent)
    return w, c, t


def run(w, t, secs=200, step=10):
    end = t["now"] + secs
    w.tick()
    while t["now"] < end:
        t["now"] += step
        w.tick()


def item(w, name):
    return [i for i in w.report()["items"] if i["name"] == name][0]


DEAD = {"gear": "Bedroom - TV", "port": 5, "gear_online": False}
LIVE = {"gear": "USW-24-G2", "port": 21, "gear_online": True, "link": True,
        "speed": 1000}
ASLEEP = {"gear": "USW-24-G2", "port": 23, "gear_online": True, "link": False}

# ── 1 · THE TEN-MINUTE LIE: stale tracker vs the device's own dead switch ──
# Dave's live test, this morning. Apple TV on; UniFi tracker still 'home'
# (stale, ~10 min to time out); ProOS can SEE its own switch is offline.
w, c, t = mk(gear=["Bedroom - TV"], ports={ATV: DEAD, LTV: LIVE})
c.states[ATV] = "on"
c.states[ATVW] = "home"                      # stale — the switch is dead
c.states[LTV] = "off"
c.states[LTVW] = "not_home"                  # asleep on a HEALTHY switch
run(w, t)
atv = item(w, "Bedroom Apple TV")
check("SWITCH WINS: a stale 'home' does not keep the row normal when the "
      "device's own switch is offline", atv["status"] == "ok", False)
check("  …the verdict is NO NETWORK PATH — not integration, not offline",
      atv["verdict"], V_NOPATH)
check("  …and the row STOPS claiming 'confirmed two ways'",
      atv["signal"] == "confirmed", False)
check("  …the stale answer is not erased — the record keeps what the tracker "
      "said", atv["reachable"], True)
g = atv["guidance"] or ""
check("  …the guidance names the device's OWN gear", "Bedroom - TV" in g)
check("  …and does not send anyone to the device's power",
      "power" in g.lower(), False)

# ── 2 · THE WRONG ROOM CAN NEVER BE NAMED AGAIN (where ports are known) ────
ltv = item(w, "Living Room TV")
check("D-1: a dead switch in the Bedroom leaves a Living Room panel on its "
      "own healthy switch RESTING", ltv["status"], "ok")
check("  …no verdict is raised against it", ltv["verdict"], OK)

# ── 3 · A MUTE WITNESS + OWN SWITCH DEAD is not 'resting' — it is no path ──
w2, c2, t2 = mk(gear=["Bedroom - TV"], ports={ATV: DEAD, LTV: LIVE})
c2.states[ATV] = "standby"
c2.states[ATVW] = "unavailable"              # witness mute (A-6: says nothing)
c2.states[LTV] = "off"
c2.states[LTVW] = "not_home"
run(w2, t2)
check("a device with its own switch dead cannot be called 'resting' — ProOS "
      "cannot tell resting from cut off (A-8 precondition)",
      item(w2, "Bedroom Apple TV")["verdict"], V_NOPATH)

# ── 4 · THE PORT CONVICTS EVEN WHEN HEALTHMON'S HOUSE LIST IS EMPTY ────────
# The house-wide list was also a single point of failure the OTHER way: if
# healthmon had not flagged the gear, the device was blamed ("offline").
# The device's own port reading needs no second opinion.
w3, c3, t3 = mk(gear=[], ports={ATV: DEAD})
c3.states[ATV] = "on"
c3.states[ATVW] = "not_home"
run(w3, t3)
check("own switch dead + witness gone -> NO PATH even with no house-wide "
      "flag at all", item(w3, "Bedroom Apple TV")["verdict"], V_NOPATH)

# ── 5 · NO READING, NO OPINION — THE HOUSE-WIDE FLAG IS GONE (1.0.435) ─────
# Dave, 16 Aug, after the Living Room TV was accused a THIRD time by a flag
# about a Bedroom switch, with HA's own activity log showing NOTHING for it:
#
#   "if it was reading actual not virtual it would not be able to be wrong"
#   "we agreed no rules and it kept writing another rule"
#
# The 1.0.434 build kept the house-wide condition as a 'fallback' for devices
# with no port reading. That fallback was a rule, it stated something
# unmeasured, and it accused a device the evidence said nothing about. It is
# DELETED. A device with no port reading is judged on ITS OWN readings only:
# off + witness-gone is the resting pattern for a display, wherever any other
# switch in the house happens to be. The dead switch itself is still reported
# — by healthmon's infra card and monitor's room card, which read the SWITCH —
# but no device's verdict borrows it ever again.
w4, c4, t4 = mk(gear=["Bedroom - TV"])       # NO port_fn at all
c4.states[ATV] = "on"
c4.states[ATVW] = "home"                     # positive, nothing physical to
c4.states[LTV] = "off"                       # outrank it
c4.states[LTVW] = "not_home"
run(w4, t4)
check("no reading: a positive tracker stands — the device's own readings "
      "decide", item(w4, "Bedroom Apple TV")["status"], "ok")
check("DAVE'S RULING: a display off + witness-gone with NO port reading is "
      "RESTING — the house-wide flag accuses nobody, ever again",
      item(w4, "Living Room TV")["status"], "ok")
check("  …no verdict of any kind against it",
      item(w4, "Living Room TV")["verdict"], OK)

# ── 6 · REGISTER 166 IS UNTOUCHED: healthy switch, honest arithmetic ───────
w5, c5, t5 = mk(gear=[], ports={LTV: ASLEEP})
c5.states[LTV] = "off"
c5.states[LTVW] = "not_home"
c5.states[ATV] = "on"
c5.states[ATVW] = "home"
run(w5, t5)
check("a TV off on a healthy switch, port asleep, is still RESTING",
      item(w5, "Living Room TV")["status"], "ok")

w6, c6, t6 = mk(gear=[], ports={LTV: ASLEEP})
c6.states[LTV] = "on"                        # claims ON with a dark port
c6.states[LTVW] = "not_home"
c6.states[ATV] = "on"
c6.states[ATVW] = "home"
run(w6, t6)
check("a device claiming ON with a dark port on a HEALTHY switch still "
      "faults as offline — agreement excuses a device, not the port alone",
      item(w6, "Living Room TV")["verdict"], V_OFFLINE)

# ── 7 · RECOVERY: the switch comes back, everything clears itself ──────────
c.states[ATVW] = "home"
w.port_fn = lambda ent: {ATV: {"gear": "Bedroom - TV", "port": 5,
                               "gear_online": True, "link": True},
                         LTV: LIVE}.get(ent)
w.gear_down_fn = lambda: []
run(w, t, secs=60)
check("the switch returning clears the no-path fault with no further action",
      item(w, "Bedroom Apple TV")["status"], "ok")
check("  …and the signal is confirmed again — at the switch",
      item(w, "Bedroom Apple TV")["signal"], "confirmed")

# ── 8 · a wedged integration on a HEALTHY switch is still wedged ───────────
w7, c7, t7 = mk(gear=[], ports={ATV: LIVE})
c7.states[ATV] = "unavailable"
c7.states[ATVW] = "home"
run(w7, t7)
check("dead entity + live port on a healthy switch is still an integration "
      "fault — this build changes nothing there",
      item(w7, "Bedroom Apple TV")["verdict"], V_INTEGRATION)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

"""The room line names the switch — register 655 (rig T1e).
Run: python3 tests/the_room_line_names_the_switch_bench.py

Rig T1: with the Bedroom Switch off, the dashboard's Activities tile for the Bedroom (its
line is GET /rooms/<id>/health → summary) read "Room off the network — check its switch or
access point", while the room's own first issue already said "Bedroom has no network path —
Bedroom Switch is offline", read from the controller. The line a person sees said less than
ProOS knew. BEHAVIOUR, driven through monitor.check_room:
 1. a switch read as offline → the room line names the switch
 2. …and says the room has no network path
 3. no port readable, every witnessed device gone together → the honest fallback line,
    naming no switch (nothing is invented)
 4. a healthy room's line is unchanged
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import monitor as mon  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


class _Dev:
    def __init__(self, name, entity, integration):
        self.name, self.entity, self.integration = name, entity, integration


TV = _Dev("Bedroom TV", "media_player.bedroom_tv", "samsungtv")
ATV = _Dev("Bedroom Apple TV", "remote.bedroom_apple_tv", "apple_tv")


class _Cluster:
    display = TV
    sources = [ATV]
    audio = []


class _Client:
    def __init__(self, states):
        self.states = states

    def snapshot(self, eids):
        return {e: {"state": self.states.get(e, "off")} for e in eids}


class _Ctrl:
    area = "Bedroom"
    cluster = _Cluster()

    def __init__(self, states, reach):
        self.client = _Client(states)
        self.reachability = reach


REACH = {TV.entity: {"sensor": "device_tracker.bedroom_tv"},
         ATV.entity: {"sensor": "device_tracker.bedroom_apple_tv"}}
DEAD = {"gear": "Bedroom Switch", "gear_mac": "f4:00:00:00:00:02", "port": 2,
        "gear_online": False, "link": None, "enabled": None}


def room(states, ports, gone):
    mon.PORTS_FN = ports
    mon.resolve_reachability = lambda spec, c: (not gone)
    try:
        return mon.check_room(_Ctrl(states, REACH))
    finally:
        mon.PORTS_FN = None


h = room({TV.entity: "off", ATV.entity: "unavailable"}, lambda e: DEAD, gone=True)
check("1 · a switch read as offline → the room line names it", "Bedroom Switch" in h.summary)
check("2 · …and says the room has no network path", "no network path" in h.summary)

h2 = room({TV.entity: "off", ATV.entity: "unavailable"}, None, gone=True)
check("3 · no port readable → the fallback line names no switch",
      (h2.status, "Switch" in h2.summary), ("fault", False))
check("3 · …and still says the devices went off the network together", "off the network" in h2.summary)

h3 = room({TV.entity: "on", ATV.entity: "idle"}, None, gone=False)
check("4 · a healthy room's line is unchanged", h3.status, "ok")

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

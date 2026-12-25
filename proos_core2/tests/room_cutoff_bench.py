"""The switch test, answered by the switch. Run: python3 tests/room_cutoff_bench.py

STEP 4 OF THE RULE INVENTORY. The plan named it in the morning:

    "Topology replaces #6. Delete the all-devices-lost condition."

**This is the rule behind the complaint that started the day.**

Dave pulled the switch feeding the Bedroom's TV, Shield and Apple TV. The room
said nothing. The reason is one line: the whole-room escalation required EVERY
witnessed device in the room to be lost —

    if len(witnessed) >= 2 and len(lost) == len(witnessed):

— and two of his three UniFi trackers were still stale at `home`, so the count
was 1 of 3. **His switch test failed twice on this condition**, and both times
the answer given was "the room-level escalation covers it". It did not.

THE MEASUREMENT. If a device in this room sits on a switch the controller says
is OFFLINE, the room has no network path. One fact, read from the thing the
cables plug into. It does not care how many client trackers have caught up, and
it names the switch rather than blaming the devices.

THE FALLBACK. Where no port can be read — no controller — the original
condition runs unchanged. Same honest split as the rest of this work: the rule
survives exactly where nothing can be measured, and the bench says so rather
than letting anyone claim it was deleted.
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
    def __init__(self, name, entity, integration="apple_tv"):
        self.name, self.entity, self.integration = name, entity, integration


TV = _Dev("Bedroom TV", "media_player.bedroom_tv", "samsungtv")
SHIELD = _Dev("Bedroom Shield", "remote.bedroom_shield", "androidtv_remote")
ATV = _Dev("Bedroom Apple TV", "remote.bedroom_apple_tv", "apple_tv")


class _Cluster:
    display = TV
    sources = [SHIELD, ATV]
    audio = []


class _Client:
    def __init__(self, states):
        self.states = states

    def snapshot(self, eids):
        return {e: {"state": self.states.get(e, "off")} for e in eids}


class _Ctrl:
    area = "Bedroom"
    cluster = _Cluster()

    def __init__(self, states, reach=None):
        self.client = _Client(states)
        self.reachability = reach or {}


# Dave's actual box during the test: the integrations settled to off, and only
# ONE of the three trackers had caught up.
STATES = {TV.entity: "off", SHIELD.entity: "unavailable", ATV.entity: "on"}
REACH = {TV.entity: {"sensor": "device_tracker.bedroom_tv"},
         SHIELD.entity: {"sensor": "device_tracker.shield_bedroom"},
         ATV.entity: {"sensor": "device_tracker.apple_tv_bedroom"}}

PORT_DEAD = {"gear": "Bedroom - TV", "gear_mac": "aa:bb:cc:00:00:01", "port": 5,
             "gear_online": False, "link": None, "enabled": None}
PORT_OK = dict(PORT_DEAD, gear_online=True, link=True, enabled=True)


def kinds(h):
    return [i.kind for i in h.issues]


def room(states=None, reach=None, ports=None):
    mon.PORTS_FN = ports
    # only ONE tracker has noticed — exactly the situation that silenced it
    mon.resolve_reachability = lambda spec, c: (
        False if spec.get("sensor") == "device_tracker.bedroom_tv" else True)
    try:
        return mon.check_room(_Ctrl(states or STATES, reach or REACH))
    finally:
        mon.PORTS_FN = None


# ── 1 · THE FAILURE, CLOSED ───────────────────────────────────────────────
h = room(ports=lambda e: PORT_DEAD)
check("THE SWITCH TEST: the room escalates on the switch alone",
      "room_offline" in kinds(h))
top = h.issues[0]
check("  …it is the FIRST thing said, not buried under device faults",
      top.kind, "room_offline")
check("  …and it NAMES the switch", "Bedroom - TV" in top.headline)
check("  …says the room has no network path", "no network path" in top.headline)
check("  …clears the devices of blame",
      "have not been shown to be faulty" in top.detail)
check("  …and states it did not wait for every device to be noticed missing",
      "does not wait" in top.detail)
check("  …pointing at the switch, not at a television",
      "uplink cable" in (top.suggested_action or ""))

# ── 2 · THE OLD CONDITION WOULD HAVE SAID NOTHING ────────────────────────
# Same room, same one-of-three trackers, but no port readable. This is
# precisely what Dave saw twice, and it is preserved as the fallback.
h2 = room(ports=None)
check("with no controller, one lost tracker of three stays SILENT — the old "
      "behaviour, unchanged and honest about itself",
      "room_offline" in kinds(h2), False)

# and the fallback still fires when everything really is lost
mon.resolve_reachability = lambda spec, c: False
h3 = mon.check_room(_Ctrl(STATES, REACH))
check("  …and the fallback still escalates when ALL witnesses are lost",
      "room_offline" in kinds(h3))

# ── 3 · a healthy switch says nothing ────────────────────────────────────
h4 = room(ports=lambda e: PORT_OK)
check("a room on a HEALTHY switch is not accused", "room_offline" in kinds(h4),
      False)

# ── 4 · a port feed that fails cannot take the room down ─────────────────
def _boom(_e):
    raise RuntimeError("controller unreachable")


h5 = room(ports=_boom)
check("a port feed that THROWS falls back rather than accusing",
      "room_offline" in kinds(h5), False)

h6 = room(ports=lambda e: None)
check("no reading for any device: nothing is claimed",
      "room_offline" in kinds(h6), False)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

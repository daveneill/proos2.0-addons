"""ONE system answers "is this device okay" — monitor delegates to the watcher.
Run: python3 tests/monitor_one_voice_bench.py

STAGE 2 BUILD 2 (16 Aug 2026). The audit's Shape 1, at product scale: TWO
live health systems answered the same question with different rules. The
watcher carries every correction Dave ruled this week (A-6 silence, A-8
resting precondition, D-1 per-device gear, switch-wins); monitor.py — the
system feeding /health and the dashboard's room pages — carried NONE of
them and judged the same devices with its own older rules. Every future
fix would have had to be made twice or the two screens disagree.

THE RULE NOW PINNED: for any device the watcher watches, monitor does not
judge — it TRANSLATES the watcher's verdict into its room view, guidance
words included, so Pro and the dashboard speak identical truth. Its own
judgements survive only for devices the watcher does not cover, and there
`unknown` no longer accuses: HA's `unavailable` is a native absence fact;
`unknown` is not a measurement of anything (M1 in the census — a fresh
entity after an HA restart was announced "offline · not responding").

DRIVEN — the real check_room with an injected watcher report:
 1. watcher says ok        -> monitor raises NOTHING (even when monitor's
    own old rules would have accused — the stale-witness case)
 2. watcher says offline   -> device_fault, wearing the WATCHER'S guidance
 3. watcher says no_path   -> the wording clears the device, kind stays a
    fault the dashboard already understands
 4. watcher says integration -> unreachable, watcher's words
 5. unwatched + unavailable -> reported, exactly as before (native absence)
 6. unwatched + unknown     -> NOTHING (unknown is not a measurement)
 7. the room's port-fed no-path card is untouched
 8. the all-lost fallback now counts the WATCHER'S witness answers for
    watched devices — one witness system, not two
 9. watcher report items carry `entity`, so the join is by identity, not
    display name
"""
import os
import sys
from types import SimpleNamespace as NS

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import monitor                                     # noqa: E402
from proos.watcher import Watcher                             # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


class Client:
    def __init__(self, states):
        self.states = states

    def snapshot(self, eids):
        return {e: {"state": self.states.get(e)} for e in eids
                if e in self.states}


def room(states, witems, reach=None, ports=None):
    devs = [NS(entity=e, name=e.split(".")[1].replace("_", " ").title(),
               integration="apple_tv") for e in states]
    cluster = NS(display=None, sources=devs, audio=[])
    ctrl = NS(client=Client(states), area="Bedroom", cluster=cluster,
              reachability=reach or {})
    monitor.WATCHERS = (lambda: {"items": witems})
    monitor.PORTS_FN = (lambda e: (ports or {}).get(e))
    try:
        return monitor.check_room(ctrl).issues
    finally:
        monitor.WATCHERS = None
        monitor.PORTS_FN = None


def witem(entity, status="ok", verdict=None, guidance=None,
          has_signal=True, reachable=True):
    return {"entity": entity, "status": status, "verdict": verdict,
            "guidance": guidance, "has_signal": has_signal,
            "reachable": reachable}


# 1 · the watcher's ok outranks monitor's own old rules
issues = room({"media_player.tv": "unavailable"},
              [witem("media_player.tv", status="ok")])
check("watcher says OK -> monitor raises NOTHING, even for a state its own "
      "old rules would accuse", [i.kind for i in issues], [])

# 2 · offline: the watcher's verdict, the watcher's words
issues = room({"media_player.tv": "unavailable"},
              [witem("media_player.tv", status="fault", verdict="offline",
                     guidance="TV did not answer the network.",
                     reachable=False)])
check("watcher says OFFLINE -> one device_fault",
      [i.kind for i in issues], ["device_fault"])
check("  …wearing the WATCHER'S guidance — one voice",
      issues[0].detail, "TV did not answer the network.")

# 3 · no_path: the device is cleared by the wording
issues = room({"media_player.tv": "on"},
              [witem("media_player.tv", status="fault", verdict="no_path",
                     guidance="TV has no network path: Bedroom - TV is "
                              "offline. The device itself has not been "
                              "shown to be faulty.", reachable=True)])
check("watcher says NO_PATH -> a fault the dashboard understands",
      issues[0].kind in ("device_fault", "unreachable"))
check("  …and the words clear the device",
      "not been shown to be faulty" in issues[0].detail)

# 4 · integration-wedged
issues = room({"media_player.tv": "unavailable"},
              [witem("media_player.tv", status="fault",
                     verdict="integration", guidance="Restart will fix.",
                     reachable=True)])
check("watcher says INTEGRATION -> unreachable, watcher's words",
      (issues[0].kind, issues[0].detail),
      ("unreachable", "Restart will fix."))

# 5-6 · unwatched devices: native absence reports, unknown never accuses
issues = room({"media_player.old": "unavailable"}, [])
check("unwatched + unavailable -> reported exactly as before",
      [i.kind for i in issues], ["device_fault"])
issues = room({"media_player.old": "unknown"}, [])
check("unwatched + unknown -> NOTHING (unknown is not a measurement)",
      [i.kind for i in issues], [])

# 7 · the room's port-fed card is untouched
issues = room({"media_player.tv": "off"},
              [witem("media_player.tv", status="fault", verdict="no_path",
                     guidance="g", reachable=False)],
              ports={"media_player.tv": {"gear": "Bedroom - TV",
                                         "gear_online": False}})
check("the port-fed room card still fires first",
      issues[0].kind, "room_offline")

# 8 · the all-lost fallback counts the WATCHER'S witness answers
issues = room({"media_player.a": "off", "media_player.b": "off"},
              [witem("media_player.a", status="ok", reachable=False),
               witem("media_player.b", status="ok", reachable=False)])
check("all-lost fallback runs on the watcher's witness answers — one "
      "witness system", "room_offline" in [i.kind for i in issues])
issues = room({"media_player.a": "off", "media_player.b": "off"},
              [witem("media_player.a", status="ok", reachable=False),
               witem("media_player.b", status="ok", reachable=None)])
check("  …and a MUTE witness never counts as lost (A-6 holds here too)",
      "room_offline" in [i.kind for i in issues], False)

# 9 · the join is by identity: watcher items carry `entity`
w = Watcher(Client({"media_player.tv": "on",
                    "device_tracker.tv": "home"}),
            watches=[{"name": "TV", "kind": "media",
                      "entity": "media_player.tv",
                      "healthy_when": "available", "ignore_states": [],
                      "fault_after": 30, "power_aware": True,
                      "platform": "apple_tv",
                      "reach": {"sensor": "device_tracker.tv"},
                      "guidance": "g"}], now=lambda: 3_000_000.0)
w.tick()
check("watcher report items carry `entity` for an identity join",
      w.report()["items"][0].get("entity"), "media_player.tv")

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

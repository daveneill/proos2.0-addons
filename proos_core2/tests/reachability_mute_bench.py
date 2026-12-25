"""Silence is never "gone" — Dave's A-6 ruling applied EVERYWHERE.
Run: python3 tests/reachability_mute_bench.py

STAGE 2 BUILD 1 (16 Aug 2026). The whole-product audit's headline survivor:
`reachability.resolve` mapped a witness saying `unavailable`/`unknown` — an
"I don't know" — to **False**, the same answer as a witness positively
testifying the device left the network. Dave ruled this exact misreading
out of the watcher on 16 Aug (A-6, register 155): silence is not evidence.
But monitor.py — the SECOND health system, the one feeding /health and the
dashboard's room pages — resolves witnesses through THIS module, so the
fleet-wide false-offline was still live: one UniFi integration reload turns
all 111 trackers `unavailable`, and every witnessed device in every room
was accused of "not responding on the network" in the same instant. The
van-roll scenario, shipping, in the path the resident sees.

RULES PINNED — resolve() driven directly, and monitor.check() driven with
a real fleet scenario:
 1. a POSITIVE answer still answers: on/home -> True, off/not_home -> False
    (the switch test's conviction is untouched)
 2. unavailable/unknown -> None — the witness has not testified, and no
    caller may read silence as gone
 3. a missing/failed witness read -> None, as always
 4. THE FLEET SCENARIO: every witness goes mute at once (integration
    reload) -> monitor raises NOTHING and no room is declared offline
 5. THE SWITCH TEST: witnesses positively say not_home -> monitor still
    convicts, and the all-lost room fallback still fires
"""
import os
import sys
from types import SimpleNamespace as NS

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos.reachability import resolve                        # noqa: E402
from proos import monitor                                     # noqa: E402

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


def rs(state):
    return resolve({"sensor": "device_tracker.x"},
                   Client({"device_tracker.x": state}))


# 1 · positive answers still answer
check("'home' resolves True", rs("home"), True)
check("'on' resolves True", rs("on"), True)
check("'not_home' resolves False — a positive 'it left' still convicts",
      rs("not_home"), False)
check("'off' resolves False", rs("off"), False)

# 2 · silence is silence
check("'unavailable' resolves None — an 'I don't know' is NOT 'gone' (A-6)",
      rs("unavailable"), None)
check("'unknown' resolves None", rs("unknown"), None)

# 3 · absence is absence
check("a witness HA doesn't return resolves None", rs(None), None)
check("no spec resolves None", resolve({}, None), None)

# ── monitor.check(), driven with a real fleet ──────────────────────────────
def home(tracker_state, device_states=("on", "on", "on")):
    devs = [NS(entity="media_player.a", name="A", integration="apple_tv"),
            NS(entity="media_player.b", name="B", integration="apple_tv"),
            NS(entity="media_player.c", name="C", integration="sonos")]
    states = {}
    for d, st in zip(devs, device_states):
        states[d.entity] = st
        states["device_tracker." + d.entity.split(".")[1]] = tracker_state
    cluster = NS(display=None, sources=devs[:2], audio=devs[2:])
    ctrl = NS(client=Client(states), area="Bedroom", cluster=cluster,
              reachability={d.entity:
                            {"sensor": "device_tracker."
                             + d.entity.split(".")[1]} for d in devs})
    return monitor.check_room(ctrl).issues


# 4 · the fleet scenario: one integration reload must accuse NOBODY
issues = home("unavailable")
check("FLEET: every witness mute at once (integration reload) raises "
      "NOTHING", [i.kind for i in issues], [])

# 5 · the switch test: positive testimony still convicts
issues = home("not_home")
kinds = sorted(i.kind for i in issues)
check("SWITCH TEST: witnesses positively 'not_home' still convict",
      "unreachable" in kinds)
check("  …and the all-lost room fallback still fires",
      "room_offline" in kinds)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

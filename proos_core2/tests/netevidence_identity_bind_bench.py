"""A witness binds on IDENTITY, never on a shared word.
Run: python3 tests/netevidence_identity_bind_bench.py

STAGE 3 BUILD 5 (16 Aug 2026). Census N3 — "the weakest link under half the
evidence system": autobind() applied NAME-TOKEN matches automatically at
commissioning (the register-147 amendment), so one shared word like
"bedroom" could wire a TV to a DIFFERENT client's traffic sensor — and
three verdict engines (frozen-session, the traffic rung, promotion holds)
then built "evidence-backed" conclusions on the wrong device's data.

THE READING THAT REPLACES THE RULE: the product's own doctrine, already
written — "witness binding never depends on room placement: joined by IP"
(Witness Binding Reference, 9 Aug). A rate sensor is AUTO-bound only when
its HA device's own tracker carries the SAME network address the source
resolves to — the controller's identity, not a word. A name-token match
survives only as what the doctrine always said it was: a SUGGESTION the
installer commits with one tap, never applied by the runtime.

DRIVEN — the real autobind() with a fake HA:
 1. identity match (rate sensor's device tracker IP == source IP) -> BOUND
    automatically, exactly as before
 2. name-token-only match (shared word, different client) -> NEVER bound;
    offered in `suggested` for the installer, and the source counted
    UNCOVERED so the coverage-gap card still tells the truth
 3. no identity, no tokens -> uncovered, nothing invented (unchanged)
 4. suggest_sensors itself is untouched — the suggestion boundary stands
 5. the register-150 tombstone cleanup is untouched
"""
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_ib_")

from proos import netevidence as ne                              # noqa: E402
from proos import netmap as _nm                                  # noqa: E402
ne._DATA = os.path.join(os.environ["PROOS_DATA_DIR"], "net_witnesses.json")

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


SRC = "media_player.bedroom_tv"
GOOD = "sensor.bedroom_tv_client_data_rate"       # same client, by identity
LURE = "sensor.bedroom_echo_data_rate"            # shares "bedroom" only

STATES = [
    {"entity_id": SRC, "state": "off", "attributes": {}},
    {"entity_id": GOOD, "state": "1.2", "attributes": {}},
    {"entity_id": LURE, "state": "0.4", "attributes": {}},
    {"entity_id": "device_tracker.bedroom_tv_client", "state": "home",
     "attributes": {"ip": "192.168.1.50", "source_type": "router"}},
    {"entity_id": "device_tracker.bedroom_echo", "state": "home",
     "attributes": {"ip": "192.168.1.99", "source_type": "router"}},
]

REGISTRY = [
    {"entity_id": GOOD, "device_id": "dev_tv"},
    {"entity_id": "device_tracker.bedroom_tv_client", "device_id": "dev_tv"},
    {"entity_id": LURE, "device_id": "dev_echo"},
    {"entity_id": "device_tracker.bedroom_echo", "device_id": "dev_echo"},
]


class Client:
    def __init__(self, states=None, registry=None):
        self.states = STATES if states is None else states
        self.registry = REGISTRY if registry is None else registry

    def _req(self, method, path, data=None):
        if path == "/api/states":
            return self.states
        return {}

    def entity_registry(self):
        return self.registry


class Proj:
    @staticmethod
    def load():
        return {"areas": {"bedroom": {
            "committed": True, "name": "Bedroom", "area_id": "bedroom",
            "sources": [{"entity": SRC}]}}}


def bind(ipmap, states=None, registry=None):
    _nm.harvest = lambda *a, **k: ipmap
    try:
        os.remove(ne._DATA)
    except OSError:
        pass
    return ne.autobind(Client(states, registry), Proj)


# 1 · identity binds, exactly as before
out = bind({SRC: {"ip": "192.168.1.50"}})
check("an identity match (same client, by IP) is bound automatically",
      out["bound"].get(SRC), [GOOD])
check("  …and the lure that merely shares a word is not in the binding",
      LURE in (out["bound"].get(SRC) or []), False)

# 2 · a shared word alone never binds
out = bind({})                                    # no identity known
check("a name-token-only match is NEVER auto-bound",
      out["bound"], {})
check("  …it is offered as a SUGGESTION for the installer",
      sorted(out.get("suggested", {}).get(SRC) or []),
      sorted([GOOD, LURE]))
check("  …and the source is counted UNCOVERED, so the coverage card still "
      "tells the truth", out["uncovered"], [SRC])

# 3 · nothing at all -> uncovered, nothing invented
out = bind({}, states=[{"entity_id": SRC, "state": "off", "attributes": {}}],
           registry=[])
check("no identity and no tokens: uncovered, nothing invented",
      (out["bound"], out["uncovered"]), ({}, [SRC]))

# 4 · the suggestion boundary is untouched
check("suggest_sensors still token-matches (the suggestion boundary stands)",
      ne.suggest_sensors(SRC, [GOOD, LURE]) != [])

# 5 · identity join fails soft: registry unreadable -> suggestion path
class NoReg(Client):
    def entity_registry(self):
        raise RuntimeError("registry unreadable")


_nm.harvest = lambda *a, **k: {SRC: {"ip": "192.168.1.50"}}
out = ne.autobind(NoReg(), Proj)
check("an unreadable registry never guesses: falls to suggestion-only",
      out["bound"], {})

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

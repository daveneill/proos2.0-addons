"""The PoE port guard FAILS CLOSED — DRIVEN (register 1021; audit 1013 step 5, the dead switch-port code).
Run: python3 tests/poe_guard_fails_closed_bench.py

Found while removing the dead port code, 26 Oct 2026: Assist's guard against switching off a PoE port that feeds
other gear or carries the ProOS box read the controller's own tables — which have never been filled since register
691 (ProOS no longer signs in to the controller). With empty tables it answered None, "allowed", for EVERY port.
Dave's box carries 34 UniFi PoE port controls (all disabled as the platform ships them — but Assist has a tool that
enables a control). The guard now refuses a UniFi PoE port outright: ProOS cannot see what the port carries.

 1. the REAL _port_guard_for (lifted from server.py) refuses a UniFi PoE port control, with the reason
 2. any other switch (a smart plug, a relay) is not refused — the guard only stops what it cannot see behind
 3. a registry that cannot be read still refuses anything that looks like a PoE port
 4. the real Assist device_control path turns the refusal into "refused: …" before any service is called
 5. the dead port readers say so: _device_port_reading is None, _port_facts says ProOS cannot see switch ports
"""
import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
SRV = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


def lift_nested(name, src=SRV):
    """The real nested function's source, dedented one level."""
    i = src.index("    def %s(" % name)
    j = src.index("\n    def ", i + 10)
    k = src.index("\n    return {", i)
    end = min(j, k)
    return "\n".join(l[4:] if l.startswith("    ") else l for l in src[i:end].split("\n"))


POE = "switch.usw_24_port_6_poe"
PLUG = "switch.rack_outlet_3"


class Client:
    def __init__(self, ents, fail=False):
        self.ents, self.fail = ents, fail

    def entity_registry(self):
        if self.fail:
            raise RuntimeError("registry unreadable")
        return self.ents


ENTS = [{"entity_id": POE, "platform": "unifi", "unique_id": "poe-aa:bb:cc:dd:ee:ff_6"},
        {"entity_id": PLUG, "platform": "shelly", "unique_id": "shelly-relay-3"}]
ns = {"_client": Client(ENTS)}
exec(lift_nested("_port_guard_for"), ns)  # noqa: S102 — the real function
g = ns["_port_guard_for"]
why = g(POE)
check("1 · the real guard REFUSES a UniFi PoE port control", bool(why), True)
check("  …and says why: ProOS cannot read what the port carries", "cannot read what this switch port carries" in (why or ""))
check("2 · a smart-plug relay is not refused", g(PLUG), None)
check("2 · an entity that is not registered is not refused (not a switch port)", g("switch.nothing"), None)
ns["_client"] = Client(ENTS, fail=True)
check("3 · registry unreadable: a PoE-looking control is still refused", bool(g(POE)), True)
check("3 · registry unreadable: a plug is not", g(PLUG), None)

# 4 · through the real Assist device_control seam
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", __import__("tempfile").mkdtemp(prefix="proos_poe_"))
from proos import assist as A                                    # noqa: E402
ASRC = open(os.path.join(HERE, "..", "proos", "assist.py"), encoding="utf-8").read()
i = ASRC.index('        if domain == "switch" and action in ("turn_off", "toggle"):')
j = ASRC.index("        payload = {\"entity_id\": eid}", i)
seam = ASRC[i:j]
calls = []
ns["_client"] = Client(ENTS)
fake = types.SimpleNamespace(awareness={"port_guard": g})
src = "def seam(self, domain, action, eid):\n" + seam + "        return None\n"
sns = {}
exec(src, sns)  # noqa: S102 — the real seam text
out = sns["seam"](fake, "switch", "turn_off", POE)
check("4 · Assist's real device_control seam refuses switching the PoE port off, before any service call",
      (out or {}).get("error", "").startswith("refused: ProOS cannot read what this switch port carries"), True)
check("4 · …and lets the plug through to the service call", sns["seam"](fake, "switch", "turn_off", PLUG), None)

# 5 · the dead readers say so
check("5 · _device_port_reading is a one-line None (the dead controller reader is gone)",
      "def _device_port_reading(entity):\n    \"\"\"No switch-port reading exists" in SRV
      and "_port_cache" not in SRV and "_port_mem_load" not in SRV, True)
check("5 · Assist's port tool says ProOS cannot see switch ports", "ProOS cannot see switch ports" in lift_nested("_port_facts"))
check("5 · nothing wires a port reader into the watcher or the room monitor",
      "_watcher.port_fn = _device_port_reading" not in SRV and "PORTS_FN = _device_port_reading" not in SRV, True)

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

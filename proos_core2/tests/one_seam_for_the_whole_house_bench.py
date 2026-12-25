"""One seam for the whole house — register 173 finished (plan item 2b), register 648, G-45.
Run: python3 tests/one_seam_for_the_whole_house_bench.py

Register 173 (16 Aug) built snapshot() on the live stream as "the one seam every consumer
reads through". The verdict sweep, the health scan, netevidence, the power log, Assist and
five server paths kept reading the whole house over REST — 26 full reads a minute on the
staging rig. BEHAVIOUR, driven:
 1. with the stream healthy, all_states() serves the stream's cache and REST is not touched
 2. with the stream unhealthy, one REST read
 3. neither answering → it RAISES (blind, never an empty house — register 148)
 4. the helper serves any client: all_states() when it has one, else its REST read
 5 (wording pin, named so): no module outside live_ha reads /api/states directly
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
from proos import live_ha as L  # noqa: E402
PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1; print("PASS  " + name)
    else:
        FAIL.append(name); print("FAIL  " + name + "  wanted %r got %r" % (want, got))


class Stream:
    def __init__(self, ok):
        self.ok = ok

    def healthy(self):
        return self.ok

    def all_states(self):
        return [{"entity_id": "light.a", "state": "on"}]


class C(L.RestHAClient):
    def __init__(self, stream=None, rest=None):
        self.stream = stream
        self.rest = rest
        self.rest_calls = 0

    def _req(self, method, path, payload=None):
        self.rest_calls += 1
        if self.rest is None:
            raise RuntimeError("Cannot reach the hub")
        return self.rest


c = C(Stream(True), rest=[{"entity_id": "x", "state": "rest"}])
check("1 · a healthy stream serves the whole house", [r["entity_id"] for r in c.all_states()], ["light.a"])
check("1 · …and REST is not touched", c.rest_calls, 0)
c = C(Stream(False), rest=[{"entity_id": "x", "state": "rest"}])
check("2 · an unhealthy stream → one REST read", ([r["state"] for r in c.all_states()], c.rest_calls), (["rest"], 1))
c = C(Stream(False), rest=None)
try:
    c.all_states(); raised = False
except Exception:
    raised = True
check("3 · neither answering RAISES — blind, not empty", raised)
c = C(None, rest=[])
try:
    c.all_states(); raised = False
except Exception:
    raised = True
check("3 · an empty answer RAISES too", raised)


class Fake:
    def _req(self, method, path, payload=None):
        return [{"entity_id": "f"}]


check("4 · the helper serves a client without all_states", L.all_states(Fake()), [{"entity_id": "f"}])
bad = []
for d, _, fs in os.walk(ROOT):
    if "/tests" in d or "__pycache__" in d:
        continue
    for f in fs:
        if f.endswith(".py") and f != "live_ha.py":
            src = open(os.path.join(d, f), encoding="utf-8").read()
            if re.search(r'_req\("GET", "/api/states"\)', src):
                bad.append(f)
check("5 (wording pin) · no module outside live_ha reads /api/states directly", bad, [])
print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

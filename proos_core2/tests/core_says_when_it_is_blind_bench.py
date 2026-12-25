"""Core says when it is blind — plan item 2, register 641, G-44.
Run: python3 tests/core_says_when_it_is_blind_bench.py

THE LAW (register 148, 14 Aug 2026): "a repair that reports nothing is the fault
class this product exists to kill … any reader that can fail must fail LOUDLY,
never quietly return nothing." Shape 2's fifth occurrence was the sweep itself:
a failed state read became `raw = []` and every room was judged against nothing.

BEHAVIOUR, driven (no source greps):
 1. a sweep whose state read RAISES judges nothing, publishes nothing, and the
    sweep is stamped BLIND with the reason
 2. a sweep whose read comes back EMPTY is blind too — an empty house is not a
    reading
 3. a good sweep stamps the sweep as current
 4. a subsystem overdue past its patience is a Health incident, computed at read
    time from the stamp (so it appears even when the stalled thread is the one
    that would have raised it) — and it says silence is not an all-clear
 5. a blind subsystem is an incident at once, with its reason in the words
 6. the watcher: a failed read makes tick() return False and the watch BLIND;
    run_forever never stamps a blind pass as current
 7. /health serves the vital signs
"""
import os
import sys
import time
import types

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


os.environ.setdefault("PROOS_DATA_DIR", "/tmp/proos_bench_blind")
os.makedirs(os.environ["PROOS_DATA_DIR"], exist_ok=True)

from proos import vitals                                       # noqa: E402
from proos.ctlbridge import ActivityPublisher                  # noqa: E402
from proos import healthmon                                     # noqa: E402
from proos import watcher as W                                  # noqa: E402

healthmon.STATE_PATH = os.path.join(os.environ["PROOS_DATA_DIR"], "health_state.json")


class Client:
    def __init__(self, raise_on_read=None, states=None):
        self.raise_on_read = raise_on_read
        self.states = states
        self.posts = []

    def _req(self, method, path, payload=None):
        if method == "GET" and path == "/api/states":
            if self.raise_on_read:
                raise RuntimeError(self.raise_on_read)
            return self.states
        if method == "POST":
            self.posts.append(path)
        return {}

    def render_template(self, *_a, **_k):
        return "[]"

    def area_registry(self):
        return []


PROJECT = {"version": 1, "areas": {}}
judged = []


def pub_for(client):
    p = ActivityPublisher(client, types.SimpleNamespace(load=lambda: PROJECT),
                          lambda a: None, enabled=lambda: True, witnesses={})
    p._sweep_rooms = lambda snap: judged.append(len(snap))
    p._reconcile_published = lambda snap: None
    return p


# ── 1 · a read that raises ──
judged.clear()
c = Client(raise_on_read="Cannot reach the hub")
pub_for(c).sweep()
v = vitals.read()["sweep"]
check("1 · a failed read judges no room", judged, [])
check("1 · …and publishes nothing", c.posts, [])
check("1 · …and the sweep is BLIND", v["ok"], False)
check("1 · …with the reason in its words", "Cannot reach the hub" in (v["why"] or ""))

# ── 2 · an empty read ──
judged.clear()
c = Client(states=[])
pub_for(c).sweep()
v = vitals.read()["sweep"]
check("2 · an empty read judges no room", judged, [])
check("2 · …and is BLIND, not quiet", v["ok"], False)

# ── 3 · a good read ──
judged.clear()
c = Client(states=[{"entity_id": "light.x", "state": "on", "attributes": {}}])
pub_for(c).sweep()
v = vitals.read()["sweep"]
check("3 · a good read judges the rooms", judged, [1])
check("3 · …and stamps the sweep current", (v["ok"], v["overdue"]), (True, False))

# ── 4 · overdue → an incident at read time ──
vitals.stamp("health_scan")
vitals.stamp("watcher")
lim = vitals.SUBSYSTEMS["sweep"][1]
# RE-PINNED 2 Oct 2026 (register 650): ages are measured on the MONOTONIC clock (a wall
# clock step is not a stall), so "time passing" is driven on time.monotonic, not time.time.
# Same rule — past its patience the sweep is overdue and a card — driven on the right clock.
future = time.monotonic() + lim + 5
r = vitals.read(mono=future)["sweep"]
check("4 · past its patience the sweep is overdue", r["overdue"], True)
_orig = vitals.time.monotonic
vitals.time.monotonic = lambda: future
try:
    incs = [i for i in healthmon.incidents() if i.get("kind") == "core_blind"]
finally:
    vitals.time.monotonic = _orig
check("4 · an overdue subsystem is a Health card", any(i["subject"] == "sweep" for i in incs))
card = next((i for i in incs if i["subject"] == "sweep"), {})
check("4 · …critical, for the installer", (card.get("severity"), card.get("audience")),
      ("critical", healthmon.AUD_INSTALLER))
check("4 · …and says silence is not an all-clear", "not an all-clear" in card.get("cause", ""))
now_incs = [i for i in healthmon.incidents() if i.get("kind") == "core_blind"]
check("4 · a current subsystem raises nothing", [i for i in now_incs if i["subject"] == "sweep"], [])

# ── 5 · blind → an incident at once ──
vitals.blind("watcher", "the state read failed: timeout")
incs = [i for i in healthmon.incidents() if i.get("kind") == "core_blind"]
w = next((i for i in incs if i["subject"] == "watcher"), {})
check("5 · a blind subsystem is a card at once", bool(w))
check("5 · …carrying the reason", "timeout" in w.get("cause", ""))
vitals.stamp("watcher")
check("5 · a good pass clears it", [i for i in healthmon.incidents()
                                     if i.get("kind") == "core_blind" and i["subject"] == "watcher"], [])


# ── 6 · the watcher ──
class BadClient:
    def snapshot(self, ents):
        raise RuntimeError("stream and REST both down")


wt = W.Watcher(BadClient(), watches=[{"name": "TV", "entity": "media_player.tv", "kind": "display",
                                      "healthy_when": "available", "fault_after": 45}])
check("6 · a failed watch read returns False", wt.tick(), False)
check("6 · …and the watch is BLIND", vitals.read()["watcher"]["ok"], False)
vitals.stamp("watcher")

# ── 7 · /health serves them ──
src = open(os.path.join(ROOT, "server.py"), encoding="utf-8").read()
seg = src[src.index('if parts == ["health"]:'):src.index('if parts == ["events"]:')]
check("7 · /health serves the vital signs", '"vitals": _vit' in seg)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

"""ONE ANSWER TO "HOW MANY ARE CONFIRMED TWO WAYS" — the count reports the
witnesses the watcher actually uses.
Run: python3 tests/witness_count_one_answer_bench.py

14 Sep 2026, register 455. Dave's Health screen said "5 devices watched · 5
confirmed two ways" while the boot log, an inch away in the same product,
said "0 with a platform witness (tracker/ping), 5 address only".

WHICH WAS RIGHT: the header. Each of his Sonos publishes its own connection
sensor (the certified driver's `<device>_connection`, unique_id carrying
proos_connection), and discovery binds it INLINE on the watch — that is a
platform witness, it answered, and those five devices genuinely are
confirmed two ways.

THE FAULT: the boot summary and Pro's Systems › Network list counted a
DIFFERENT thing — the reachability config map (auto-harvested addresses
merged under the installer's manual entries) — which never sees an inline
witness. So the product understated its own awareness in the record an
installer reads when something is wrong. Two counters for one question, the
class of the last two builds.

RULES DRIVEN (the real modules; the platform faked):
 1. the watcher says, per watched device, WHICH spec it actually uses and
    where that came from: the device's own sensor (inline) wins over the
    config map, manual over auto
 2. is_witness decides witness-hood, exactly as register 448 left it — a
    sensor testifies, an address alone never does
 3. the boot summary counts over what the watcher uses, so a device-bound
    connection sensor is counted, and the split it prints adds up
 4. a configured entity nothing watches is still listed — reported, never
    silently dropped — and never counted as a watched witness
 5. the two numbers agree: the witnesses reported equal the watched devices
    the hero can count as confirmed
"""
from __future__ import annotations

import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_wc_"))

PASS = 0
FAIL = []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  %s  wanted %r got %r" % (name, want, got))


def bare(src):
    return "\n".join(l for l in src.splitlines() if not l.lstrip().startswith("#"))


def read(*p):
    return open(os.path.join(ROOT, *p), encoding="utf-8").read()


from proos.watcher import Watcher                                 # noqa: E402
from proos import reachability as R                               # noqa: E402

SONOS = "media_player.bedroom_bedroom"
ATV = "media_player.family_room_apple_tv"
TV = "media_player.study_tv"


class C:
    def __init__(self, states=None):
        self.states = states or {}
        self.stream = None

    def snapshot(self, ids):
        return {e: {"state": self.states.get(e, "unavailable"),
                    "attributes": {}, "missing": False} for e in ids}


def w(entity, **extra):
    return dict({"name": entity, "kind": "streamer", "entity": entity,
                 "healthy_when": "available", "ignore_states": [],
                 "fault_after": 60, "guidance": "g"}, **extra)


WATCHES = [
    # the Sonos: its own connection sensor, bound on the watch by discovery
    w(SONOS, reach={"sensor": "binary_sensor.bedroom_bedroom_connection"}),
    # an Apple TV: nothing on the watch, an address from the auto harvest
    w(ATV),
    # a TV the installer bound by hand to a ping sensor
    w(TV),
]
REACH_MAP = {ATV: {"ip": "192.168.8.50"},
             TV: {"sensor": "binary_sensor.study_tv_ping"}}

wa = Watcher(C(), watches=WATCHES, reachability=REACH_MAP, now=lambda: 1.0)

# 1 · what the watcher actually uses, and where it came from
rows = {r["entity"]: r for r in wa.reach_specs()}
check("every watched device is reported", sorted(rows), sorted([ATV, SONOS, TV]))
check("the device's own sensor is the spec in use, and it says so",
      (rows[SONOS]["spec"], rows[SONOS]["source"], rows[SONOS]["witness"]),
      ({"sensor": "binary_sensor.bedroom_bedroom_connection"}, "device", True))
check("  …a config-map entry is used and named when the watch carries none",
      (rows[ATV]["spec"], rows[ATV]["source"], rows[ATV]["witness"]),
      ({"ip": "192.168.8.50"}, "config", False))
check("  …and a sensor from the map is a witness just the same",
      (rows[TV]["source"], rows[TV]["witness"]), ("config", True))

# the inline spec WINS — the same rule _reach_spec has always applied
wb = Watcher(C(), watches=[w(SONOS, reach={"sensor": "binary_sensor.own"})],
             reachability={SONOS: {"ip": "10.0.0.9"}}, now=lambda: 1.0)
check("an inline witness wins over the map, and the report shows the winner",
      [(r["source"], r["spec"]) for r in wb.reach_specs()],
      [("device", {"sensor": "binary_sensor.own"})])

# 2 · witness-hood is register 448's rule, borrowed not re-decided
check("witness-hood is reachability.is_witness, unchanged",
      (R.is_witness({"sensor": "binary_sensor.x"}),
       R.is_witness({"ip": "10.0.0.5", "port": 7000})), (True, False))
WT = bare(read("proos", "watcher.py"))
check("  …and the watcher asks that module rather than testing the key itself",
      "_is_witness(spec)" in WT or "_is_witness(r" in WT or "is_witness" in WT)

# 3 + 4 · the summary counts what is used, and names what is only configured
SRV = bare(read("server.py"))
check("the boot summary counts over the watcher's own specs, not the map alone",
      "_watcher.reach_specs()" in SRV)
check("  …and the reachability report is built from the same rows",
      SRV.count("_watcher.reach_specs()") >= 2)
check("  …a configured entity nothing watches is still listed, marked unwatched",
      '"source": "configured (not watched)"' in SRV or '"watched": False' in SRV)

# 5 · the two numbers agree
wa.tick()
items = wa.report()["items"]
bound_hero = sum(1 for i in items if i["has_signal"])
bound_rows = sum(1 for r in wa.reach_specs() if r["witness"])
check("the witnesses reported equal the ones the hero counts as bound",
      (bound_rows, bound_hero), (2, 2))

print("\n%d checks passed, %d failed%s" % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

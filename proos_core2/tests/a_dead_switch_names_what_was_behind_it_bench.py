"""A dead switch names what was behind it — register 652 (found by the staging rig, T1).
Run: python3 tests/a_dead_switch_names_what_was_behind_it_bench.py

T1 on the rig: the Bedroom Switch went off, and the card said "No device the controller
placed behind it has gone off the network, so nothing else appears affected" — while the
Bedroom TV, Apple TV and Shield had all gone. The topology was only learnt once a switch
was ALREADY down, and a real controller drops a dead switch's clients from its active
table, so the map was learnt without them. The old bench's fake controller kept serving
those clients while the switch was down, which is why it never saw this.

BEHAVIOUR, driven, with a controller that behaves like the real one (a dead switch's
clients leave the active client table):
 1. while the house is healthy, the health check learns who is behind which switch
 2. the switch dies → the card names every wired device that was behind it and is now gone
 3. …and claims "nothing else appears affected" only when that is true
 4. a learn while the switch is down does not forget its clients (merged, never replaced)
 5. a device seen behind a different switch later is moved, not duplicated
"""
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_dsw_"))

from proos import healthmon as hm                                # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


class _T:
    now = 1_790_000_000.0

    @staticmethod
    def time():
        return _T.now


class _J:
    @staticmethod
    def emit(*a, **k):
        pass

    @staticmethod
    def broadcast(*a, **k):
        pass


hm.time = _T
hm.journal = _J
hm.STATE_PATH = os.path.join(tempfile.mkdtemp(prefix="proos_dsw2_"), "st.json")

RACK, BED = "f4:92:bf:00:00:01", "f4:92:bf:00:00:02"
CLIENTS = {   # mac -> (name, switch)
    "5c:00:00:00:00:01": ("Bedroom TV", BED),
    "a4:00:00:00:00:02": ("Bedroom Apple TV", BED),
    "48:00:00:00:00:03": ("Bedroom Shield", BED),
    "5c:00:00:00:00:04": ("Family Room TV", RACK),
}
BED_UP = {"v": True}


class Controller:
    @staticmethod
    def configured():
        return True

    @staticmethod
    def clients():
        return [{"mac": m, "sw_mac": sw, "is_wired": True} for m, (n, sw) in CLIENTS.items()
                if sw != BED or BED_UP["v"]]


def gear():
    return {RACK: {"name": "Rack Switch", "online": True},
            BED: {"name": "Bedroom Switch", "online": BED_UP["v"]}}


def snap(gone_since=None):
    from datetime import datetime, timezone
    out = {}
    for m, (n, sw) in CLIENTS.items():
        down = (sw == BED and not BED_UP["v"])
        out["device_tracker." + n.lower().replace(" ", "_")] = {
            "state": "not_home" if down else "home",
            "attributes": {"source_type": "router", "mac": m, "name": n},
            "last_changed": datetime.fromtimestamp(gone_since if down else _T.now - 3600,
                                                   timezone.utc).isoformat()}
    return out


hm.NET_CLIENT = Controller
hm.GEAR_FN = gear
hm._topo.update({"ts": 0.0, "sw_by_mac": {}, "wired": {}})

# 1 · healthy: a scan learns
hm._infra_check(_T.now, snap(), set())
check("1 · a healthy scan learns who is behind which switch",
      sorted(m for m, sw in hm._topo["sw_by_mac"].items() if sw == BED),
      sorted(m for m, (n, sw) in CLIENTS.items() if sw == BED))

# the switch dies; minutes later (past the TTL) another learn runs while it is down
_T.now += hm._TOPO_TTL + 5
BED_UP["v"] = False
died = _T.now
hm._learn_topology()
check("4 · a learn while the switch is down does not forget its clients",
      sum(1 for sw in hm._topo["sw_by_mac"].values() if sw == BED), 3)

# 2/3 · the card
seen = set()
hm._first_bad.clear()
hm._open.clear()
hm._infra_check(_T.now + 5, snap(gone_since=died), seen)
cards = [i for i in hm.incidents() if i["kind"] == "infra_down"]
cause = cards[0]["cause"] if cards else ""
check("2 · the card names every wired device that was behind it",
      all(n in cause for n in ("Bedroom TV", "Bedroom Apple TV", "Bedroom Shield")))
check("2 · …and none that was behind another switch", "Family Room TV" in cause, False)
check("3 · it never says nothing else is affected when three devices went with it",
      "nothing else appears affected" in cause, False)

# 5 · a device moves
BED_UP["v"] = True
CLIENTS["a4:00:00:00:00:02"] = ("Bedroom Apple TV", RACK)
_T.now += hm._TOPO_TTL + 5
hm._learn_topology()
check("5 · a device seen behind another switch later is moved there",
      hm._topo["sw_by_mac"].get("a4:00:00:00:00:02"), RACK)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

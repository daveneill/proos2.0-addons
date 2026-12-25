"""LIVENESS FROM THE PLATFORM — no probe from Core stands in for a witness.
Run: python3 tests/liveness_from_platform_bench.py

13 Sep 2026, register 448 (Build F of the mirror programme). The audit's
Part 3 rows 3–5 and 7: Core TCP-probed devices on a fixed per-brand port
table where a REFUSED connection counted as alive and a camera's liveness was
"the NVR answers on 443"; it probed the Savant host the same way and
published its own opinion as a platform sensor; and the door and the
"remove & re-add" action read the REST config-entries index that answers a
Supervisor-token caller with an EMPTY LIST — so "remove & re-add" removed
nothing and reported success, and the door could not tell "needs restart"
from "no entry".

RULES DRIVEN (the real modules, the platform faked):
 1. reachability: only a platform sensor is a witness; an ip alone resolves
    None (no witness), never a probe; a tracker home/on → True, not_home/off
    → False, unavailable/unknown → None (A-6); there is no tcp_reachable
 2. the watcher: an address-only spec is not bound and never a claim; a
    sensor witness still convicts and excuses exactly as before
 3. netmap: no per-brand port table; a harvested spec carries the address
    (the join key and the port reading's lookup), never a probe port
 4. the boot summary counts witnesses and address-only devices apart
 5. the Savant host's liveness is read from the platform's router tracker
    for its address; no tracker → nothing published, said once
 6. the door and remove-native read entries over the WebSocket call; the
    removal is read back — an entry the platform still lists is an error,
    not a success
"""
from __future__ import annotations

import json
import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
os.environ.setdefault("PROOS_DATA_DIR", "/tmp/proos_lfp_bench")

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


# 1 · reachability
from proos import reachability as R  # noqa: E402


class C:
    def __init__(self, states):
        self.states = states

    def snapshot(self, ids):
        return {e: {"state": self.states.get(e, "unavailable"), "attributes": {}} for e in ids}


check("there is no TCP probe in reachability.py", hasattr(R, "tcp_reachable"), False)
check("an ip alone is not a witness — resolves None, never a connect",
      (R.is_witness({"ip": "10.0.0.5", "port": 7000}), R.resolve({"ip": "10.0.0.5"}, C({}))), (False, None))
c = C({"device_tracker.atv": "home", "binary_sensor.ping": "off", "device_tracker.mute": "unavailable"})
check("a platform tracker/ping is the witness: home → True, off → False, unavailable → None",
      (R.resolve({"sensor": "device_tracker.atv"}, c), R.resolve({"sensor": "binary_sensor.ping"}, c),
       R.resolve({"sensor": "device_tracker.mute"}, c), R.is_witness({"sensor": "device_tracker.atv", "ip": "10.0.0.5"})),
      (True, False, None, True))
check("  …no client, no verdict", R.resolve({"sensor": "device_tracker.atv"}, None), None)
SRC = bare(read("proos", "reachability.py")) + bare(read("proos", "watcher.py")) + bare(read("proos", "netmap.py"))
check("no socket, no connect_ex, no probe port table anywhere in the liveness path",
      ("socket" in SRC, "connect_ex" in SRC, "_PROBE_PORT" in SRC, "tcp_reachable" in SRC), (False, False, False, False))

# 2 · the watcher
from proos.watcher import Watcher  # noqa: E402


class WC:
    def __init__(self):
        self.states = {}
        self.stream = None

    def snapshot(self, ids):
        return {e: {"state": self.states.get(e, "unavailable"), "attributes": {}, "missing": False} for e in ids}


ENT = "media_player.atv"
W = [{"name": "Apple TV", "kind": "streamer", "entity": ENT, "healthy_when": "available",
      "ignore_states": [], "fault_after": 60, "guidance": "g"}]
wc = WC(); wc.states[ENT] = "playing"
w = Watcher(wc, watches=[dict(W[0], reach={"ip": "10.0.0.5", "port": 7000})], now=lambda: 1.0)
w.tick()
it = w.report()["items"][0]
check("watcher: an address-only spec is not bound, reachable None, no claim",
      (it["has_signal"], it["reachable"], it["signal"] == "confirmed"), (False, None, False))
wc.states["device_tracker.atv"] = "home"
w2 = Watcher(wc, watches=[dict(W[0], reach={"sensor": "device_tracker.atv", "ip": "10.0.0.5"})], now=lambda: 1.0)
w2.tick()
it2 = w2.report()["items"][0]
check("  …a platform witness is bound and read", (it2["has_signal"], it2["reachable"]), (True, True))

# 3 · netmap
from proos import netmap  # noqa: E402

entries = [{"entry_id": "e1", "domain": "apple_tv", "data": {"address": "192.168.8.50"}}]
devices = [{"id": "d1", "config_entries": ["e1"], "connections": []}]
ents = [{"entity_id": ENT, "device_id": "d1", "config_entry_id": "e1"}]
_orig = netmap.load_registries
netmap.load_registries = lambda sd, c=None: (entries, devices, ents)
try:
    m = netmap.harvest("/nowhere")
finally:
    netmap.load_registries = _orig
check("netmap harvests the address (the join key) and no probe port",
      (m.get(ENT, {}).get("ip"), "port" in m.get(ENT, {}), m.get(ENT, {}).get("domain")), ("192.168.8.50", False, "apple_tv"))

# 4 · boot summary
SRV = bare(read("server.py"))
check("the boot summary counts platform witnesses and address-only devices apart",
      "with a platform " in SRV and "address only (single-signal)" in SRV
      and "_rmod.is_witness(sp)" in SRV)
check("  …and /reachability rows say whether each is a witness", '"witness": bool(spec.get("sensor"))' in SRV)

# 5 · the Savant host
from proos import ctlbridge  # noqa: E402

CB = bare(read("proos", "ctlbridge.py"))
check("ctlbridge has no socket probe and no port list", ("socket" in CB, "_PROBE_PORTS" in CB), (False, False))


class TC:
    def __init__(self, trackers):
        self.trackers = trackers

    def render_template(self, t):
        for ip, st in self.trackers.items():
            if json.dumps(ip) in t:
                return st
        return ""


published = []
b = object.__new__(ctlbridge.ActivityPublisher)
b.savant_host = "192.168.8.20"
b.client = TC({"192.168.8.20": "home"})
b._publish = lambda eid, st, attrs: published.append((eid, st, attrs.get("witness")))
b._sweep_host()
check("the Savant host's liveness is the platform's tracker for its address: home → on, witness named",
      published, [("binary_sensor.proos_savant_host", "on", "router tracker")])
published.clear(); b.client = TC({"192.168.8.20": "not_home"}); b._sweep_host()
check("  …not_home → off", published, [("binary_sensor.proos_savant_host", "off", "router tracker")])
published.clear(); b.client = TC({}); LOG = []
import builtins as _bi
_p = _bi.print
_bi.print = lambda *a, **k: LOG.append(a[0])
try:
    b._sweep_host(); b._sweep_host()
finally:
    _bi.print = _p
check("  …no tracker for the address → nothing published, said once", (published, len(LOG), "no platform witness" in LOG[0]), ([], 1, True))

# 6 · the door and remove-native over the WebSocket call
from proos import door  # noqa: E402

DOOR = bare(read("proos", "door.py"))
check("the door reads entries with client.config_entries (WebSocket), never the REST index",
      "client.config_entries(DOMAIN)" in DOOR and '/api/config/config_entries/entry"' not in DOOR)
fn = SRV[SRV.index("def _remove_native_integration(domain):"):SRV.index("def _entity_to_entry(entity):")]
check("remove-native lists over the WebSocket call and reads the removal back",
      "_client.config_entries(domain)" in fn and "still lists" in fn and '"/api/config/config_entries/entry")' not in fn)


class RC:
    def __init__(self, entries, stubborn=False):
        self.entries, self.stubborn, self.deleted = list(entries), stubborn, []

    def config_entries(self, domain=None):
        return [e for e in self.entries if not domain or e["domain"] == domain]

    def _req(self, method, path, payload=None):
        if method == "DELETE":
            eid = path.rsplit("/", 1)[-1]
            self.deleted.append(eid)
            if not self.stubborn:
                self.entries = [e for e in self.entries if e["entry_id"] != eid]
        return {}


ns = {}
exec(fn, {"_client": None}, ns)  # noqa: S102 — the real function, its globals faked
rm = ns["_remove_native_integration"]
rc = RC([{"domain": "unifi", "entry_id": "u1"}, {"domain": "sonos", "entry_id": "s1"}])
rm.__globals__["_client"] = rc
check("  …removes the domain's entries and reads them gone", (rm("unifi"), rc.deleted, [e["entry_id"] for e in rc.entries]), (["u1"], ["u1"], ["s1"]))
rc = RC([{"domain": "unifi", "entry_id": "u1"}], stubborn=True)
rm.__globals__["_client"] = rc
raised = None
try:
    rm("unifi")
except RuntimeError as e:
    raised = str(e)
check("  …an entry the platform still lists is an ERROR, never a success", raised is not None and "still lists: u1" in raised)

print("\n%d checks passed, %d failed%s" % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

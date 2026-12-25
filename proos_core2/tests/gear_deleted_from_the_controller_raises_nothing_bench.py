"""
Gear deleted from the UniFi controller raises no incident — and a reload still never clears a real one.
run: python3 tests/gear_deleted_from_the_controller_raises_nothing_bench.py

REGISTER 926l (Dave, 17 Oct 2026, 19:10: "I have removed the US 24 POE 250W from the controller and done a reload and
incident is still there"; his 13:53 ruling: "if it was going to be removed permanently then it would be deleted from UniFi
Controller and then there should be no incidents"). Read on the box at 19:11: device_tracker.us_24_poe_250w "unavailable",
attributes {"restored": true, …} since the 18:03:48 reload; its registry entry and 159 entities still present (the UniFi
integration does not purge a deleted device); the UniFi entry 01M51EDT0XRSXYNMZ24D5B97VW "loaded". 1.0.974's rule — an
unknown reading keeps an open gear card (so a reload's one-second blip cannot clear it) — therefore held the card for ever.
DRIVEN: server._controller_gear on those readings (registry, states, entries stood in, as
proos_reads_the_platforms_network_bench does), then healthmon._infra_check fed by it. Fails on 1.0.976.
"""
import importlib.util
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_gdel_")
_spec = importlib.util.spec_from_file_location("proserver_gdel", os.path.join(HERE, "..", "server.py"))
srv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(srv)
from proos import netmap as _nm                                  # noqa: E402
_nm.load_registries = lambda *a, **k: ([], [], [])
from proos import healthmon as hm                                # noqa: E402

hm.STATE_PATH = os.path.join(tempfile.mkdtemp(prefix="proos_gdel2_"), "st.json")
PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


ENTRY = "01M51EDT0XRSXYNMZ24D5B97VW"
MAC, ENT = "74:83:c2:0c:0d:65", "device_tracker.us_24_poe_250w"
REG = [{"entity_id": ENT, "platform": "unifi", "unique_id": MAC, "config_entry_id": ENTRY, "original_name": "US 24 PoE 250W"},
       {"entity_id": "device_tracker.usw_24_g2", "platform": "unifi", "unique_id": "24:5a:4c:00:00:01",
        "config_entry_id": ENTRY, "original_name": "USW-24-G2"}]
G2 = {"entity_id": "device_tracker.usw_24_g2", "state": "home", "attributes": {"friendly_name": "USW-24-G2"}}


class FakeHA:
    def __init__(self, tracker_state, entry_state):
        self.t, self.e, self.asked = tracker_state, entry_state, 0

    def entity_registry(self):
        return REG

    def device_registry(self):
        return []

    def config_entries(self, domain=None):
        self.asked += 1
        return [{"entry_id": ENTRY, "domain": "unifi", "state": self.e}]

    def all_states(self):
        return [{"entity_id": ENT, **self.t}, G2]


srv._all_states = lambda c: c.all_states()
RESTORED = {"state": "unavailable", "attributes": {"restored": True, "friendly_name": "US 24 PoE 250W US 24 PoE 250W"}}
BLIP = {"state": "unavailable", "attributes": {"friendly_name": "US 24 PoE 250W US 24 PoE 250W"}}
DOWN = {"state": "not_home", "attributes": {"friendly_name": "US 24 PoE 250W US 24 PoE 250W"}}

srv._client = FakeHA(RESTORED, "loaded")
g = srv._controller_gear()
check("the box at 19:11 — restored placeholder, UniFi loaded → the controller no longer lists it: not gear", MAC not in g)
check("…the switches the controller does list are still read", g.get("24:5a:4c:00:00:01", {}).get("online") is True)
srv._client = FakeHA(RESTORED, "setup_in_progress")
g = srv._controller_gear()
check("the same placeholder while UniFi is reloading → unknown (kept as gear, online None)", g.get(MAC, {}).get("online", "x") is None)
srv._client = FakeHA(BLIP, "loaded")
check("plain unavailable (no restored mark) → unknown, as before", srv._controller_gear().get(MAC, {}).get("online", "x") is None)
srv._client = FakeHA(DOWN, "loaded")
c = srv._client
check("disconnected (not_home) → offline, as before", srv._controller_gear().get(MAC, {}).get("online") is False)
check("…and the integration list is not read when no tracker is a placeholder (no extra call every sweep)", c.asked == 0)

# the card's life: open → a reload (kept) → deleted from the controller (cleared, acknowledgement with it)
hm.GEAR_HISTORY_FN = lambda e: [(1.0, "home"), (2.0, "not_home")]
hm.GEAR_CONFIGURED_FN = lambda: True


def scan():
    hm.GEAR_FN = srv._controller_gear
    seen = set()
    hm._infra_check(1000.0, {}, seen, full=True)
    hm._sweep_clears(seen)
    return [i for i in hm.incidents() if i["kind"] == "infra_down"]


srv._client = FakeHA(DOWN, "loaded")
cards = scan()
check("disconnected: the gear card opens", len(cards) == 1 and "US 24 PoE 250W" in cards[0]["title"])
hm.dismiss(cards[0]["id"])
srv._client = FakeHA(RESTORED, "not_loaded")
check("a reload (UniFi not loaded, tracker a placeholder): the card stays, still acknowledged",
      [bool(i.get("acknowledged")) for i in scan()] == [True])
srv._client = FakeHA(RESTORED, "loaded")
check("deleted from the controller (UniFi loaded, tracker a placeholder): the card clears — no incident", scan() == [])
check("…and gear_down() no longer names it", "US 24 PoE 250W" not in hm.gear_down())

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

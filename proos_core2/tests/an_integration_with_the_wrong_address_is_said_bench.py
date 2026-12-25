"""AN INTEGRATION TALKING TO AN ADDRESS ITS DEVICE NO LONGER HAS IS SAID — register 1201 (3 Nov 2026).
Re-made 4 Nov 2026: the original bench (7) was lost with the cloud working copy; this one drives the same module.
Run: python3 tests/an_integration_with_the_wrong_address_is_said_bench.py

Dave 3 Nov 21:21: the Bedroom TV's address changed on the network and its integration kept talking to the old one;
21:27 "this needs to support all brands of TVs and in theory any integration that relys on an IP address … if a home
does not have network controller integration then this is obviously not available".

DRIVEN — the real proos/addrdrift.py and healthmon's real address_drift_check, the platform's records stood in:
 1. a TV whose integration has 192.168.8.50 while the network sees its MAC at .61 → one drift, both readings named
 2. ANY brand / any key: an integration storing a URL (base_url) is compared the same way
 3. the addresses agree → nothing said
 4. no network controller in the home → `available` False and nothing said
 5. the device not on the network right now (a TV in standby) → nothing said
 6. a hub with several devices on MACs → not compared (which device the address is cannot be known)
 7. Health raises the card, titled in the trade's words, with the fix
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
_spec = importlib.util.spec_from_file_location("proos.addrdrift", os.path.join(ROOT, "proos", "addrdrift.py"))
AD = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(AD)
from proos import healthmon as HM  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


def tracker(mac, ip, state="home"):
    return {"entity_id": "device_tracker." + mac.replace(":", ""), "state": state,
            "attributes": {"mac": mac, "ip": ip, "source_type": "router", "friendly_name": "client " + mac}}


TV_MAC = "aa:bb:cc:dd:ee:01"
tv_entry = {"entry_id": "e_tv", "domain": "samsungtv_smart", "title": "Bedroom TV", "data": {"host": "192.168.8.50"}}
tv_dev = {"name": "Bedroom TV", "config_entries": ["e_tv"], "connections": [["mac", TV_MAC.upper()]]}

r = AD.drifts([tv_entry], [tv_dev], [tracker(TV_MAC, "192.168.8.61")])
d = (r["drifts"] or [{}])[0]
check("1 · the integration's address and the network's differ → said, with both readings",
      (r["available"], len(r["drifts"]), d.get("configured"), d.get("seen"), d.get("mac"), d.get("device")),
      (True, 1, "192.168.8.50", "192.168.8.61", TV_MAC, "Bedroom TV"))

lg = {"entry_id": "e_lg", "domain": "webostv", "title": "Office TV", "data": {"base_url": "http://192.168.8.70:3000/"}}
lg_dev = {"name": "Office TV", "config_entries": ["e_lg"], "connections": [["mac", "aa:bb:cc:dd:ee:02"]]}
r = AD.drifts([lg], [lg_dev], [tracker("aa:bb:cc:dd:ee:02", "192.168.8.71")])
check("2 · any brand, any key: a URL is compared the same way", [(x["configured"], x["seen"]) for x in r["drifts"]],
      [("192.168.8.70", "192.168.8.71")])

r = AD.drifts([tv_entry], [tv_dev], [tracker(TV_MAC, "192.168.8.50")])
check("3 · the addresses agree → nothing said", (r["available"], r["drifts"]), (True, []))

r = AD.drifts([tv_entry], [tv_dev], [])
check("4 · no network controller in the home → not available, nothing said", (r["available"], r["drifts"]), (False, []))

r = AD.drifts([tv_entry], [tv_dev], [tracker(TV_MAC, "192.168.8.61", state="not_home"), tracker("aa:bb:cc:00:00:09", "192.168.8.9")])
check("5 · the device not on the network right now (standby) → nothing said", (r["available"], r["drifts"]), (True, []))

hub = {"entry_id": "e_hub", "domain": "unifi", "title": "UniFi", "data": {"host": "192.168.8.1"}}
hub_devs = [{"name": "Switch", "config_entries": ["e_hub"], "connections": [["mac", "aa:bb:cc:00:00:01"]]},
            {"name": "AP", "config_entries": ["e_hub"], "connections": [["mac", "aa:bb:cc:00:00:02"]]}]
r = AD.drifts([hub], hub_devs, [tracker("aa:bb:cc:00:00:01", "192.168.8.2"), tracker("aa:bb:cc:00:00:02", "192.168.8.3")])
check("6 · a hub with several devices on MACs is not compared", r["drifts"], [])

made = {}
HM._ensure = lambda cid, inc: made.__setitem__(cid, inc)
HM.ADDR_SOURCES_FN = lambda: ([tv_entry], [tv_dev])
seen = set()
HM.address_drift_check(seen, {tracker(TV_MAC, "192.168.8.61")["entity_id"]: {k: v for k, v in tracker(TV_MAC, "192.168.8.61").items() if k != "entity_id"}})
inc = (list(made.values()) or [{}])[0]
check("7 · Health raises one card, in the trade's words, with the fix",
      (len(made), len(seen), inc.get("kind"), inc.get("title"),
       "192.168.8.50" in (inc.get("cause") or "") and "192.168.8.61" in (inc.get("cause") or "") and "Reserve its address" in (inc.get("cause") or "")),
      (1, 1, "address_drift", "Bedroom TV — Its Integration Has the Wrong Address", True))

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)) + ("  " + repr(FAIL) if FAIL else ""))
sys.exit(1 if FAIL else 0)

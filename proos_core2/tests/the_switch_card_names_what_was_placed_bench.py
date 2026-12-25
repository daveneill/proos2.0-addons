"""The switch card names every device placed behind it, at once — plan A1 (3 Oct 2026).
Run: python3 tests/the_switch_card_names_what_was_placed_bench.py

T1 on Dave's box, 11:42: the "Bedroom - TV" switch went off. Device watch had the Bedroom
TV, Shield and Apple TV on that switch with no network path within seconds. The card said
"No device the controller placed behind it has gone off the network, so nothing else appears
affected" — and five minutes later named only the Shield. Two reasons, both measured:
  · the UniFi integration holds a wired client's tracker "home" for ~5 min after it leaves;
  · the Bedroom TV was asleep before the test, so the controller's ACTIVE client table did
    not list it — but device watch's own port reading already had it on that switch.

BEHAVIOUR, driven:
 1. the card names every watched device whose port reading is on the dead switch, at once,
    while every tracker still reads "home"
 2. …including a device the controller's active table did not list (the sleeping TV)
 3. …and another wired client the controller placed there, by its tracker name — once, even
    though it is also a watched device's witness (matched by MAC, never by name)
 4. …and nothing placed behind another switch
 5. it never says "nothing else appears affected" when devices are placed behind it
 6. with no placement from either source it claims nothing and says so
"""
import os
import sys
import tempfile
from datetime import datetime, timezone

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_scp_"))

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
hm.STATE_PATH = os.path.join(tempfile.mkdtemp(prefix="proos_scp2_"), "st.json")

BED, RACK = "24:5a:4c:00:00:02", "24:5a:4c:00:00:01"
UP = {"bed": True}


def tracker(name, mac):
    # UniFi's hold: every tracker still reads "home" for minutes after the switch dies
    return {"state": "home", "attributes": {"source_type": "router", "mac": mac, "name": name},
            "last_changed": datetime.fromtimestamp(_T.now - 3600, timezone.utc).isoformat()}


SNAP = {
    "device_tracker.shield_bedroom": tracker("Shield - Bedroom", "48:b0:2d:04:fd:69"),
    "device_tracker.apple_tv_bedroom": tracker("Apple TV - Bedroom", "58:d3:49:e6:b1:ba"),
    "device_tracker.bedroom_savant_remote": tracker("Bedroom Savant Remote", "00:1a:ae:1f:ac:56"),
    "device_tracker.family_room_tv": tracker("Family Room TV", "d4:9d:c0:00:00:09"),
}


class Controller:   # the ACTIVE client table: the sleeping Bedroom TV is not in it
    @staticmethod
    def configured():
        return True

    @staticmethod
    def clients():
        rows = [{"mac": "48:b0:2d:04:fd:69", "sw_mac": BED, "is_wired": True},
                {"mac": "58:d3:49:e6:b1:ba", "sw_mac": BED, "is_wired": True},
                {"mac": "00:1a:ae:1f:ac:56", "sw_mac": BED, "is_wired": True},
                {"mac": "d4:9d:c0:00:00:09", "sw_mac": RACK, "is_wired": True}]
        return rows if UP["bed"] else [r for r in rows if r["sw_mac"] != BED]


def port(gmac):
    return {"gear": "Bedroom - TV" if gmac == BED else "USW-48", "gear_mac": gmac, "port": 3,
            "gear_online": not (gmac == BED and not UP["bed"]), "link": False}


WATCH = {"items": [
    {"name": "Bedroom TV", "entity": "media_player.bedroom_tv", "port": port(BED), "witness_sensor": None},
    {"name": "Bedroom Shield", "entity": "remote.bedroom_shield", "port": port(BED),
     "witness_sensor": "device_tracker.shield_bedroom"},
    {"name": "Bedroom Apple TV", "entity": "remote.bedroom_bedroom_apple_tv", "port": port(BED),
     "witness_sensor": "device_tracker.apple_tv_bedroom"},
    {"name": "Family Room TV", "entity": "media_player.family_room_tv", "port": port(RACK),
     "witness_sensor": "device_tracker.family_room_tv"},
]}

hm.NET_CLIENT = Controller
hm.WATCHERS = lambda: WATCH
hm.GEAR_FN = lambda: {BED: {"name": "Bedroom - TV", "online": UP["bed"]},
                      RACK: {"name": "USW-48", "online": True}}
hm._topo.update({"ts": 0.0, "sw_by_mac": {}, "wired": {}})

hm._infra_check(_T.now, SNAP, set())          # healthy: the controller is read
_T.now += 5
UP["bed"] = False                             # the switch dies
hm._first_bad.clear()
hm._open.clear()
hm._infra_check(_T.now, SNAP, set())          # the very first scan that sees it
cards = [i for i in hm.incidents() if i["kind"] == "infra_down"]
cause = cards[0]["cause"] if cards else ""
print("card: " + cause)
check("1 · the card is up on the first scan that sees the switch down", len(cards), 1)
check("1 · …naming the watched Shield and Apple TV while their trackers still read home",
      ("Bedroom Shield" in cause) and ("Bedroom Apple TV" in cause))
check("2 · …and the sleeping Bedroom TV the active table did not list (device watch placed it)",
      "Bedroom TV" in cause)
check("3 · …and the other wired client the controller placed there, by its tracker name",
      "Bedroom Savant Remote" in cause)
check("3 · …a watched device is not named twice under its tracker name (matched by MAC)",
      ("Shield - Bedroom" in cause) or ("Apple TV - Bedroom" in cause), False)
check("4 · …and nothing placed behind another switch", "Family Room TV" in cause, False)
check("5 · it never says nothing else is affected", "nothing else appears affected" in cause, False)
check("5 · …and says everything wired through it has no network path", "Everything wired through it has no network path" in cause)

# 6 · no placement from either source
hm.NET_CLIENT = None
hm.WATCHERS = lambda: {"items": []}
hm._topo.update({"ts": 0.0, "sw_by_mac": {}, "wired": {}})
hm._first_bad.clear()
hm._open.clear()
hm._infra_check(_T.now, SNAP, set())
c6 = [i for i in hm.incidents() if i["kind"] == "infra_down"]
cause6 = c6[0]["cause"] if c6 else ""
check("6 · with no placement it names nobody", "Bedroom" in cause6.split("—", 1)[-1], False)
check("6 · …and says it cannot say", "cannot say which devices were behind it" in cause6)

# 7 · L-7: the gear card follows the switch on the sweep's clock, not the health scan's
hm.NET_CLIENT = Controller
hm.WATCHERS = lambda: WATCH
hm._topo.update({"ts": 0.0, "sw_by_mac": {}, "wired": {}})
hm._first_bad.clear()
hm._open.clear()
UP["bed"] = False
hm.gear_pass(SNAP)
check("7 · the sweep's gear pass opens the card without waiting for a health scan",
      len([i for i in hm.incidents() if i["kind"] == "infra_down"]), 1)
UP["bed"] = True
hm.gear_pass(SNAP)
check("7 · …and closes it on the very next sweep once the controller says the switch is back",
      [i["title"] for i in hm.incidents() if i["kind"] == "infra_down"], [])

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

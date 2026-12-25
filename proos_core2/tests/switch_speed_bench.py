"""A dead switch propagates at the CONTROLLER'S speed — Pro speaks when it does.
Run: python3 tests/switch_speed_bench.py

STAGE 7 BUILD 1 (16 Aug 2026). Dave ran the acceptance test — pulled the
Bedroom switch with a stopwatch on both screens. Native HA named the dead
switch first; Pro took ~5 minutes for the gear card and 2+ minutes for
the devices behind it. Traced: the controller itself needs ~1-2 min to
declare its own switch offline (native HA rides that too, and adds
NOTHING) — while ProOS added a 60s controller-reading cache, then a
2-minute sustain before the card, then a 30-45s per-device confirm after
the reading arrived. Up to ~3½ minutes of OUR OWN patience on top of a
reading that is already the controller's own confirmed judgment.

DAVE'S RULING (16 Aug, switch-speed question): **Immediately.** The
controller flagging its own switch IS the confirmation — the card
appears the moment the reading arrives, worded honestly for the fresh
case ("just went offline — a deliberate reboot clears itself in a few
minutes"), and devices behind it show no network path on the same sweep.
The honesty replaces the patience; the reading was never wrong, only
late.

DRIVEN:
 1. PIN: the controller reading cache is 15s, not 60 (a fresher reading,
    still a reading)
 2. the gear card appears on the FIRST pass the offline reading arrives —
    no sustain window
 3. …worded honestly for the fresh case: "just went offline" + the
    deliberate-reboot note (the honesty that replaces the patience)
 4. …and ages honestly: minutes appear once minutes have passed
 5. the gear coming back still clears immediately
 6. WATCHER: a device whose OWN switch reads offline goes no_path on the
    SAME tick — no fault_after wait; the controller already confirmed
 7. …while an ordinary unhealthy device (no gear reading) keeps its full
    confirm window — the debounce died ONLY where a stronger reading
    already answered
"""
import os
import re
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_ss_"))

from proos import netmap as _nm                                  # noqa: E402
_nm.load_registries = lambda *a, **k: ([], [], [])
from proos import healthmon as hm                                # noqa: E402
from proos.watcher import Watcher                                # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


# 1 · the cache pin
src = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
m = re.search(r"_PORT_TTL\s*=\s*([0-9.]+)", src)
check("PIN: the controller reading cache is 15s, not 60",
      float(m.group(1)) if m else None, 15.0)


class _T:
    now = 9_000_000.0

    @staticmethod
    def time():
        return _T.now


hm.time = _T
hm.STATE_PATH = os.path.join(tempfile.mkdtemp(prefix="proos_ss2_"), "st.json")
GMAC = "aa:bb:cc:dd:ee:ff"


# RE-PINNED 17 Oct 2026, REGISTER 926 item 4: the gear card's age is the platform's own recorder history (GEAR_HISTORY_FN),
# never Core's memory — on Dave's box that memory restarted on every integration reload ("31 minutes" for a switch
# offline since 13 Oct). The real server always serves each gear's tracker entity; this bench now does too, with a
# recorder that says the gear dropped at the moment the bench pulls it. The fresh wording and the reboot note are kept.
_DROP = [9_000_000.0]
hm.GEAR_HISTORY_FN = lambda e: [(_DROP[0] - 60, "home"), (_DROP[0], "not_home")]


def infra(gear):
    if gear is not None:
        gear = {m: dict(g, entity=g.get("entity") or "device_tracker.gear_" + m.replace(":", "")) for m, g in gear.items()}
    hm.GEAR_FN = (lambda: gear) if gear is not None else None
    seen = set()
    hm._infra_check(_T.now, {}, seen)
    hm._sweep_clears(seen)
    return [i for i in hm.incidents() if i["kind"] == "infra_down"]


def reset():
    hm._first_bad.clear()
    hm._open.clear()
    hm._topo.update({"ts": 0.0, "sw_by_mac": {}, "wired": {}})
    _T.now = 9_000_000.0
    hm._gear_since.clear()
    _DROP[0] = _T.now


# 2-3 · the card appears on the FIRST pass, worded for the fresh case
reset()
cards = infra({GMAC: {"name": "Bedroom - TV", "online": False}})
check("the gear card appears on the FIRST pass the reading arrives",
      len(cards), 1)
_cause = cards[0]["cause"] if cards else ""
check("  …worded for the fresh case: 'just went offline'",
      "just went offline" in _cause)
check("  …with the deliberate-reboot honesty that replaces the patience",
      "reboot" in _cause)

# 4 · and ages honestly
_T.now += 3 * 60
cards = infra({GMAC: {"name": "Bedroom - TV", "online": False}})
check("the card ages honestly: minutes appear once minutes have passed",
      "3 minutes" in (cards[0]["cause"] if cards else ""))

# 5 · recovery still clears immediately
cards = infra({GMAC: {"name": "Bedroom - TV", "online": True}})
check("the gear coming back still clears immediately",
      ([i for i in hm.incidents() if i["kind"] == "infra_down"],
       hm.gear_down()), ([], []))
hm.GEAR_FN = None


# 6-7 · the watcher: gear-down convicts on the SAME tick; ordinary faults keep
#       their confirm window
class Client:
    def __init__(self):
        self.states = {"media_player.tv": "off",
                       "media_player.amp": "on"}

    def snapshot(self, eids):
        return {e: {"state": self.states.get(e)} for e in eids}


c = Client()
t = {"now": 9_100_000.0}
w = Watcher(c, watches=[
    {"name": "TV", "kind": "media", "entity": "media_player.tv",
     "healthy_when": "available", "ignore_states": [], "fault_after": 30,
     "power_aware": True, "platform": "apple_tv",
     "guidance": "g", "guidance_wedged": "gw"},
    {"name": "AMP", "kind": "media", "entity": "media_player.amp",
     "healthy_when": "available", "ignore_states": [], "fault_after": 30,
     "power_aware": False, "platform": "apple_tv",
     "guidance": "g", "guidance_wedged": "gw"},
], now=lambda: t["now"])
w.audit_path = os.path.join(tempfile.mkdtemp(prefix="proos_ss3_"), "a.log")
w.port_fn = lambda eid: ({"gear": "Bedroom - TV", "port": 2,
                          "gear_online": False, "link": False}
                         if eid == "media_player.tv" else None)
w.tick()
items = {i["entity"]: i for i in w.report()["items"]}
check("a device whose OWN switch reads offline is no_path on the SAME tick",
      (items["media_player.tv"]["status"],
       items["media_player.tv"]["verdict"]), ("fault", "no_path"))
c.states["media_player.amp"] = "unavailable"
t["now"] += 5
w.tick()
items = {i["entity"]: i for i in w.report()["items"]}
check("an ordinary unhealthy device still gets its confirm window (amber)",
      items["media_player.amp"]["status"], "amber")
t["now"] += 31
w.tick()
items = {i["entity"]: i for i in w.report()["items"]}
check("  …and faults only after fault_after, exactly as before",
      items["media_player.amp"]["status"], "fault")

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

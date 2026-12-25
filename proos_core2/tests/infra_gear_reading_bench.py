"""The controller says what its gear is — the fingerprint is DELETED.
Run: python3 tests/infra_gear_reading_bench.py

STAGE 3 BUILD 4 (16 Aug 2026). Census H3/H4: "is this device network gear?"
was answered by a FINGERPRINT — a device_tracker with source_type router, no
oui/host_name attributes, whose HA device owned an `update.*` entity — and
"is it offline?" by that tracker reading not_home. Both were guesses with
live misfires: a registry-merged NAS or printer classed as infrastructure
(a critical "Network gear offline" card for furniture), and gear whose
integration published no update entity INVISIBLE — a dead switch raising
nothing. The controller has stated both facts natively all along
(`unifinet.gear_list`: its own device list, with per-device online state).

RULES DRIVEN — the real _infra_check with an injected controller answer:
 1. the controller reporting a switch OFFLINE raises infra_down, names it,
    and gear_down() lists it for the watcher — from the controller's word,
    no tracker anywhere
 2. online gear raises nothing
 3. online UNKNOWN (controller returned no state) claims NOTHING — silence
    is not evidence, here too
 4. no controller to ask -> the check reports nothing at all: consciously
    uncovered (register 181), never guessed
 5. the sustain gate holds (a reboot blip inside INFRA_SECS never cards),
    but gear_down() lists the gear IMMEDIATELY (A-8: the watcher must know
    before the card exists)
 6. the gear coming back online clears the card and empties gear_down()
 7. downstream naming still works, keyed on the gear's own MAC: confirmed
    topology names the casualty; no topology says it cannot tell
 8. THE DELETION PIN: the fingerprint function no longer exists
"""
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_ig_"))

from proos import netmap as _nm                                  # noqa: E402
_nm.load_registries = lambda *a, **k: ([], [], [])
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
    now = 1_000_000.0

    @staticmethod
    def time():
        return _T.now


hm.time = _T
hm.STATE_PATH = os.path.join(tempfile.mkdtemp(prefix="proos_ig2_"), "st.json")

GMAC = "aa:bb:cc:dd:ee:ff"


# RE-PINNED 17 Oct 2026, REGISTER 926 item 4: the gear card's age is the platform's own recorder history (GEAR_HISTORY_FN),
# never Core's memory — on Dave's box that memory restarted on every integration reload ("31 minutes" for a switch
# offline since 13 Oct). The real server always serves each gear's tracker entity; this bench now does too, with a
# recorder that says the gear dropped at the moment the bench pulls it. The fresh wording and the reboot note are kept.
_DROP = [1_000_000.0]
hm.GEAR_HISTORY_FN = lambda e: [(_DROP[0] - 60, "home"), (_DROP[0], "not_home")]


def infra(gear, snapall=None):
    if gear is not None:
        gear = {m: dict(g, entity=g.get("entity") or "device_tracker.gear_" + m.replace(":", "")) for m, g in gear.items()}
    hm.GEAR_FN = (lambda: gear) if gear is not None else None
    seen = set()
    hm._infra_check(_T.now, snapall or {}, seen)
    hm._sweep_clears(seen)          # what the real scan does after each pass
    return [i for i in hm.incidents() if i["kind"] == "infra_down"]


def reset():
    hm._first_bad.clear()
    hm._open.clear()
    hm._topo.update({"ts": 0.0, "sw_by_mac": {}, "wired": {}})
    _T.now = 1_000_000.0
    hm._gear_since.clear()
    _DROP[0] = _T.now


# 1 · the controller's word raises the card
reset()
infra({GMAC: {"name": "Bedroom - TV", "online": False}})
_T.now += hm.INFRA_SECS + 1
cards = infra({GMAC: {"name": "Bedroom - TV", "online": False}})
check("controller-reported OFFLINE gear raises infra_down, named",
      len(cards) == 1 and "Bedroom - TV" in cards[0]["title"])
check("  …and gear_down() lists it for the watcher",
      hm.gear_down(), ["Bedroom - TV"])
check("  …the words say 'offline to the network controller' — the source "
      "is named", "offline to the network controller" in cards[0]["cause"])

# 2-3 · online, and unknown, claim nothing
reset()
check("ONLINE gear raises nothing",
      infra({GMAC: {"name": "USW-24", "online": True}}), [])
check("UNKNOWN online state claims NOTHING — silence is not evidence",
      infra({GMAC: {"name": "USW-24", "online": None}}), [])
check("  …and gear_down() is empty both times", hm.gear_down(), [])

# 4 · no controller: consciously uncovered, never guessed
reset()
hm._gear_down = ["Stale - Switch"]     # a leftover from before the controller
                                       # vanished must not outlive the evidence
check("no controller -> the check reports nothing at all", infra(None), [])
check("  …and gear_down() is emptied — a stale accusation never outlives "
      "its evidence (found by mutation testing)", hm.gear_down(), [])

# 5 · IMMEDIATE, everywhere — the sustain gate is deleted
# PIN REWRITTEN — STAGE 7 BUILD 1 (16 Aug 2026), reason recorded: Dave's
# stopwatch switch test — his ruling "Immediately". The controller flagging
# its own switch IS the confirmation; the reboot-blip honesty lives in the
# card's fresh wording now, not in two minutes of silence
# (switch_speed_bench.py holds the wording).
reset()
cards = infra({GMAC: {"name": "Bedroom - TV", "online": False}})
check("the card appears on the FIRST pass — no sustain window",
      len(cards) == 1 and "just went offline" in cards[0]["cause"])
check("  …and gear_down() lists it on the same pass (A-8: the watcher "
      "knows the moment the card does)", hm.gear_down(), ["Bedroom - TV"])

# 6 · recovery
_T.now += hm.INFRA_SECS + 1
infra({GMAC: {"name": "Bedroom - TV", "online": False}})
infra({GMAC: {"name": "Bedroom - TV", "online": True}})
check("the gear coming back clears the card and empties gear_down()",
      ([i for i in hm.incidents() if i["kind"] == "infra_down"],
       hm.gear_down()), ([], []))

# 7 · downstream naming, keyed on the gear's own MAC
reset()
hm._topo.update({"ts": _T.now, "sw_by_mac": {"11:22:33:44:55:66": GMAC},
                 "wired": {"11:22:33:44:55:66": True}})
from datetime import datetime, timezone
_iso_now = datetime.fromtimestamp(_T.now, tz=timezone.utc).isoformat()
snap = {"device_tracker.bedroom_tv": {
    "state": "not_home",
    "attributes": {"source_type": "router", "mac": "11:22:33:44:55:66",
                   "name": "Bedroom TV"},
    "last_changed": _iso_now}}
infra({GMAC: {"name": "Bedroom - TV", "online": False}}, snap)
_T.now += hm.INFRA_SECS + 1
cards = infra({GMAC: {"name": "Bedroom - TV", "online": False}}, snap)
check("confirmed topology names the casualty, from the controller's own "
      "placement", "Bedroom TV" in cards[0]["cause"])
reset()
infra({GMAC: {"name": "Bedroom - TV", "online": False}})
_T.now += hm.INFRA_SECS + 1
cards = infra({GMAC: {"name": "Bedroom - TV", "online": False}})
check("no topology: the card says it cannot tell, and names nobody",
      "cannot say which devices" in cards[0]["cause"])

# 8 · the deletion pin
check("THE DELETION: the tracker fingerprint no longer exists",
      hasattr(hm, "_infra_gear"), False)

hm.GEAR_FN = None
print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

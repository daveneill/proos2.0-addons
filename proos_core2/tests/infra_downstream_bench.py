"""A switch does not take down a device it was never plugged into.
Run: python3 tests/infra_downstream_bench.py

FINDING A-9 — DAVE, 16 AUGUST 2026, reading the infra card during his switch
test:

    "This incident also advises devices that this data switch took offline and
     not all are correct. It also contradicts our rule of confirm don't assume
     — it's assuming these are offline, not confirming, when it actually can."

He is right on both counts. The old `_co_dropped` matched on TIME ALONE: any
router-sourced client that went `not_home` within five minutes of the gear. That
is correlation wearing causation's clothes. On his box it named

    Gra's PC - Wireless · LG TV - Gra's Place · Watch Watch

as casualties of a switch in his bedroom. **A wireless client cannot be taken
down by a switch it was never plugged into.** Shape 3 — a claim with no
mechanism behind it — printed on the one card an installer is meant to act on.

AND IT CAN CONFIRM. UniFi's client table carries `sw_mac`, `sw_port` and
`is_wired` per client; ProOS already reads it for PoE and VLAN evidence. That is
the controller STATING which switch a device sits behind — an observation, not
an inference. Because a dead switch's clients leave the active table, ProOS
learns the topology continuously while the network is healthy, and claims only
what it recorded: *when last seen, these were behind this switch.*

PINS REWRITTEN 16 Aug 2026 (Stage 3 build 4, Core 1.0.446), not weakened.
The gear identity used to be a fingerprinted TRACKER entity; it is now the
controller's own device list (GEAR_FN), so _downstream_of is keyed on the
gear's MAC and _infra_check is driven with an injected controller answer.
Every assertion below — wireless exclusion, wrong-switch exclusion, the
timing filter, name-nobody-without-topology, the card's honesty — is
unchanged in substance; only the way the gear is identified moved from a
guess to a reading.

WHAT THIS BENCH DRIVES: `healthmon._downstream_of()` and `_infra_check()`.
Real calls, real card text.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_dn_"))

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


class _J:
    @staticmethod
    def emit(*a, **k):
        pass

    @staticmethod
    def broadcast(*a, **k):
        pass


hm.journal = _J
hm.STATE_PATH = os.path.join(tempfile.mkdtemp(prefix="proos_ds_"), "st.json")

GEAR = "device_tracker.bedroom_tv_switch"
GEAR_MAC = "aa:bb:cc:00:00:01"
OTHER_SW = "dd:ee:ff:00:00:09"
T0 = "2026-08-16T11:00:00+00:00"
from datetime import datetime as _dt
T0E = _dt.fromisoformat(T0).timestamp()


def tracker(name, mac, state, when=T0, gear=False):
    a = {"source_type": "router", "mac": mac, "name": name}
    if not gear:
        a["oui"] = "Vendor"
        a["host_name"] = name.replace(" ", "")
    return {"state": state, "attributes": a, "last_changed": when}


# His actual home, in miniature: one dead switch, one TV really behind it,
# and three innocents that went quiet around the same moment.
SNAP = {
    GEAR: tracker("Bedroom - TV", GEAR_MAC, "not_home", gear=True),
    "device_tracker.samsung_tv_bedroom":
        tracker("Samsung TV - Bedroom", "11:11:11:11:11:11", "not_home"),
    "device_tracker.bedroom_lamp_1":
        tracker("Bedroom - Lamp 1", "22:22:22:22:22:22", "not_home"),
    "device_tracker.gras_pc_wireless":
        tracker("Gra's PC - Wireless", "33:33:33:33:33:33", "not_home"),
    "device_tracker.lg_tv_gras_place":
        tracker("LG TV - Gra's Place", "44:44:44:44:44:44", "not_home"),
    "device_tracker.watch_watch":
        tracker("Watch Watch", "55:55:55:55:55:55", "not_home"),
    "device_tracker.shield_family_room":
        tracker("Shield - Family Room", "66:66:66:66:66:66", "home"),
}


class _Net:
    """The controller's own client table — what ProOS learns while healthy."""
    ok = True

    @staticmethod
    def configured():
        return True

    @staticmethod
    def clients():
        if not _Net.ok:
            raise RuntimeError("controller unreachable")
        return [
            # genuinely wired behind the dead switch
            {"mac": "11:11:11:11:11:11", "sw_mac": GEAR_MAC, "is_wired": True},
            {"mac": "22:22:22:22:22:22", "sw_mac": GEAR_MAC, "is_wired": True},
            # WIRELESS — associated to an AP, reported against a switch uplink
            {"mac": "33:33:33:33:33:33", "sw_mac": GEAR_MAC, "is_wired": False},
            {"mac": "55:55:55:55:55:55", "sw_mac": OTHER_SW, "is_wired": False},
            # a different switch entirely, in another part of the house
            {"mac": "44:44:44:44:44:44", "sw_mac": OTHER_SW, "is_wired": True},
            {"mac": "66:66:66:66:66:66", "sw_mac": OTHER_SW, "is_wired": True},
        ]


def relearn():
    hm._topo.update({"ts": 0.0, "sw_by_mac": {}, "wired": {}})


# ── 1 · only what the controller actually placed behind the switch ────────
hm.NET_CLIENT = _Net
relearn()
names, confirmed = hm._downstream_of(SNAP, GEAR_MAC, T0E)
check("the claim is CONFIRMED once the controller's topology is known",
      confirmed, True)
check("the two devices genuinely wired behind the switch are named",
      names, ["Bedroom - Lamp 1", "Samsung TV - Bedroom"])
check("A WIRELESS client is never a switch's casualty (Gra's PC)",
      "Gra's PC - Wireless" in names, False)
check("  …nor is a watch", "Watch Watch" in names, False)
check("a device behind a DIFFERENT switch is not named (LG TV - Gra's Place)",
      "LG TV - Gra's Place" in names, False)
check("a device still ON the network is not named either",
      "Shield - Family Room" in names, False)

# ── 2 · no topology -> NAME NOBODY (the rule that replaced guessing) ──────
hm.NET_CLIENT = None
relearn()
names2, confirmed2 = hm._downstream_of(SNAP, GEAR_MAC, T0E)
check("with no controller, ProOS cannot confirm anything", confirmed2, False)
check("  …and names nobody rather than guessing from timing", names2, [])

# a controller that FAILS is the same as none — never a fabricated list
hm.NET_CLIENT = _Net
_Net.ok = False
relearn()
names3, confirmed3 = hm._downstream_of(SNAP, GEAR_MAC, T0E)
check("a controller that errors claims nothing", (names3, confirmed3),
      ([], False))
_Net.ok = True

# ── 3 · the CARD says exactly as much as the evidence supports ───────────
def card(snap):
    hm._first_bad.clear()
    hm._open.clear()
    seen = set()
    hm.GEAR_FN = lambda: {GEAR_MAC: {"name": "Bedroom - TV",
                                     "online": False}}
    hm._infra_check(T0E, snap, seen)
    hm._infra_check(T0E + hm.INFRA_SECS + 1, snap, seen)
    got = [i for i in hm.incidents() if i["kind"] == "infra_down"]
    return got[0]["cause"] if got else ""


relearn()
c1 = card(SNAP)
check("the card states the controller as its source, not a coincidence",
      "as the network controller placed them: Bedroom - Lamp 1, Samsung TV - Bedroom" in c1)
check("  …and lists only the confirmed two",
      ("Samsung TV - Bedroom" in c1) and ("Bedroom - Lamp 1" in c1))
check("  …NEVER the wireless PC Dave caught it naming",
      "Gra's PC" in c1, False)
check("  …nor the TV at another property", "Gra's Place" in c1, False)

hm.NET_CLIENT = None
relearn()
c2 = card(SNAP)
check("with no controller the card SAYS it cannot tell",
      "cannot say which devices were behind it" in c2)
check("  …and says why, so the installer can fix the gap",
      "network controller's own client list" in c2)
check("  …and names nobody at all", "Samsung TV - Bedroom" in c2, False)

# ── 4 · nothing downstream is down -> say so, don't imply carnage ────────
hm.NET_CLIENT = _Net
relearn()
QUIET = dict(SNAP)
for k in ("device_tracker.samsung_tv_bedroom", "device_tracker.bedroom_lamp_1"):
    QUIET[k] = tracker(SNAP[k]["attributes"]["name"],
                       SNAP[k]["attributes"]["mac"], "home")
c3 = card(QUIET)
# PLAN A1 (3 Oct 2026, T1 on Dave's box): this pinned the defect. Behind a dead switch
# the trackers still read "home" only because UniFi holds a wired client for ~5 min; the
# card said "nothing else appears affected" while three devices had no path. Placement
# is the fact — the held tracker is not.
check("a dead switch names what the controller placed behind it, even while UniFi still holds their trackers home",
      ("Samsung TV - Bedroom" in c3) and ("Bedroom - Lamp 1" in c3) and ("nothing else appears affected" not in c3))

# ── 5 · timing still filters, but only AFTER membership is confirmed ─────
relearn()
OLD = dict(SNAP)
OLD["device_tracker.bedroom_lamp_1"] = tracker(
    "Bedroom - Lamp 1", "22:22:22:22:22:22", "not_home",
    when="2026-08-09T02:00:00+00:00")          # went dark a week ago
names4, _ = hm._downstream_of(OLD, GEAR_MAC, T0E)
# PLAN A1: the timing filter is deleted (it was a constant in the observation layer).
# A device the controller placed behind this switch has no path while it is down,
# whenever its tracker last changed; a client placed elsewhere is still never named.
check("placement, not timing: a device placed behind the dead switch is named whenever it last dropped",
      names4, ["Bedroom - Lamp 1", "Samsung TV - Bedroom"])

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
hm.GEAR_FN = None

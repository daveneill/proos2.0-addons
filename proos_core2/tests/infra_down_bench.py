"""
Infrastructure-down bench — run: python3 tests/infra_down_bench.py

Dave, 9 Aug 2026, the SECOND switch test: he pulled the Bedroom switch again.
Every client witness fired (TV, Shield, Apple TV trackers not_home) but the
Apple TV hopped to WiFi, so room_offline's ALL-gone rule correctly stayed
quiet — and the product said only "Shield needs a look" while HA held
device_tracker.bedroom_tv (the UniFi entry for the SWITCH ITSELF) at
not_home. "My unifi shows the switch is dead including all ports but all I
can see in Pro is shield offline."

PINS REWRITTEN 16 Aug 2026 (Stage 3 build 4, Core 1.0.446), not weakened.
Rule 1 below used to pin the tracker FINGERPRINT (router tracker + no
oui/host_name + an update.* sibling). That fingerprint is DELETED under
Dave's law — the controller's own device list (GEAR_FN) states what gear
IS and whether it is online, first-hand. Rule 1 now pins the reading and
the deletion; every other rule is unchanged in substance and still driven
through the full hm.scan() pipeline.

RULES PINNED (behavioural, against the full healthmon.scan pipeline):
1. GEAR IDENTITY IS A READING: the controller's device list (GEAR_FN)
   decides; the tracker fingerprint no longer exists.
2. SUSTAINED: below INFRA_SECS nothing opens (a reboot/firmware blip must
   clear itself); past it the incident opens CRITICAL, named as the gear.
3. EVIDENCE TIES: only clients the CONTROLLER placed behind this gear are
   named — the switch explains the room, not N coincidences.
4. RECOVERY: gear back online -> the incident clears on the next scan.
5. FAIL OPEN: no controller answer = no gear list = no invented finding.
"""
import os
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
import tempfile

os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_infra_"))
from proos import healthmon as hm                                # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


# ── harness: controlled clock, silent journal, injected registries ─────────
class _T:
    now = 1_000_000.0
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
hm.STATE_PATH = os.path.join(tempfile.mkdtemp(prefix="proos_hm_"), "st.json")

GMAC = "aa:bb:cc:00:00:01"


# RE-PINNED 17 Oct 2026, REGISTER 926 item 4: the gear card's age is the platform's own recorder history (GEAR_HISTORY_FN),
# never Core's memory — on Dave's box that memory restarted on every integration reload ("31 minutes" for a switch
# offline since 13 Oct). The real server always serves each gear's tracker entity; this bench now does too, with a
# recorder that says the gear dropped at the moment the bench pulls it. The fresh wording and the reboot note are kept.
_DROP = [None]


def gear_state(offline):
    """The controller's own answer, injected — what replaced the fingerprint."""
    hm.GEAR_FN = lambda: {GMAC: {"name": "Bedroom - TV", "entity": "device_tracker.bedroom_tv_switch",
                                 "online": (not offline)}}
    if offline and _DROP[0] is None:
        _DROP[0] = _T.now
    hm.GEAR_HISTORY_FN = lambda e: [(_DROP[0] - 60, "home"), (_DROP[0], "not_home")]

from proos import netmap as _nm                                  # noqa: E402
_nm.load_registries = lambda *a, **k: ([], [], [])


def _iso(t):
    from datetime import datetime, timezone
    return datetime.fromtimestamp(t, tz=timezone.utc).isoformat()


def snap(sw_state, sw_t, cl_state="not_home", cl_t=None):
    return {
        "device_tracker.bedroom_tv": {
            "state": sw_state, "last_changed": _iso(sw_t),
            "attributes": {"source_type": "router",
                           "mac": "aa:bb:cc:00:00:01"}},
        "device_tracker.shield_bedroom": {
            "state": cl_state, "last_changed": _iso(cl_t or sw_t + 20),
            "attributes": {"source_type": "router", "oui": "NVIDIA",
                           "mac": "11:11:11:11:11:11",
                           "host_name": "", "name": "Shield - Bedroom"}},
        "device_tracker.bedroomappletv": {
            "state": "home", "last_changed": _iso(sw_t),
            "attributes": {"source_type": "router", "oui": "Apple",
                           "host_name": "atv"}},
    }


class _Proj:
    @staticmethod
    def load():
        return {}


def sweep(s):
    hm.scan(s, _Proj, lambda r: None, {})


def infra_open():
    return [i for i in hm.incidents() if i["kind"] == "infra_down"]


# ── 1 · gear identity is a READING, and the fingerprint is gone ────────────
check("the tracker fingerprint no longer exists (deleted, Stage 3 build 4)",
      not hasattr(hm, "_infra_gear"))

# ── 2 · the card appears IMMEDIATELY — the sustain window is deleted ───────
# PIN REWRITTEN — STAGE 7 BUILD 1 (16 Aug 2026), reason recorded: Dave's
# stopwatch switch test showed Pro trailing native HA by minutes, and this
# window was 2 of them — ProOS sitting on the controller's own confirmed
# reading. His ruling: "Immediately." The reboot-blip honesty moved into
# the WORDING (a fresh card says "just went offline" and that a deliberate
# reboot clears itself) instead of into silence (switch_speed_bench.py).
t_pull = _T.now
gear_state(offline=True)
sweep(snap("not_home", t_pull))
inc = infra_open()
check("a fresh drop cards IMMEDIATELY — the controller's word is the "
      "confirmation", len(inc) == 1)
check("  …worded for the fresh case: just went offline, reboot note riding",
      "just went offline" in (inc[0].get("cause", "") if inc else "")
      and "reboot" in (inc[0].get("cause", "") if inc else ""))
_T.now = t_pull + hm.INFRA_SECS + 5
sweep(snap("not_home", t_pull))
inc = infra_open()
check("later passes keep it open, aged honestly", len(inc) == 1)
inc = inc[0] if inc else {}
check("  critical, and NAMED as the gear it is",
      inc.get("severity") == "critical"
      and "Bedroom - TV" in inc.get("title", ""))
check("  the cause says gear-not-client and points at power/PoE/uplink",
      "not a device on it" in inc.get("cause", "")
      and "PoE" in inc.get("cause", ""))

# ── 3 · A-9 · THE CASUALTY LIST MUST BE CONFIRMED, NOT INFERRED ────────────
# THIS PIN IS REWRITTEN, NOT WEAKENED (Dave, 16 Aug 2026, reading the live
# card during his switch test): *"it also contradicts our rule of confirm
# don't assume — it's assuming these are offline, not confirming, when it
# actually can."*
#
# It used to assert that any client dropping within five minutes of the gear
# was NAMED as a casualty. That is correlation wearing causation's clothes,
# and on his box it accused "Gra's PC - Wireless", "LG TV - Gra's Place" and
# "Watch Watch" — none of them behind that switch, two of them not even wired.
#
# The law now: name a device only when the CONTROLLER placed it behind this
# gear. Every check below is stricter than the one it replaces — the timing
# rule survives as a filter, but it is no longer the evidence.
check("  with no controller topology, NOBODY is named",
      "Shield - Bedroom" not in inc.get("cause", ""))
check("  …and the card says so, instead of inventing a list",
      "cannot say which devices were behind it" in inc.get("cause", ""))


class _Net:                    # the controller's own client table
    @staticmethod
    def configured():
        return True

    @staticmethod
    def clients():
        return [{"mac": "11:11:11:11:11:11", "sw_mac": "aa:bb:cc:00:00:01",
                 "is_wired": True}]


hm.NET_CLIENT = _Net
hm._topo.update({"ts": 0.0, "sw_by_mac": {}, "wired": {}})
sweep(snap("not_home", t_pull))
inc_c = infra_open()[0]
check("  once the controller confirms it is wired behind this switch, it IS named",
      "Shield - Bedroom" in inc_c.get("cause", ""))
check("  …and the card credits the controller for the claim",
      "as the network controller placed them" in inc_c.get("cause", ""))

# PLAN A1 (3 Oct 2026, T1 on Dave's box): the timing filter is DELETED. A device the
# controller placed behind a dead switch has no network path whatever its tracker or
# its drop time says — on the real box the tracker held "home" for ~5 min and the card
# named nobody. The stricter law kept from register 652: a client the controller placed
# behind ANOTHER switch is never named.
_Net.clients = staticmethod(lambda: [{"mac": "11:11:11:11:11:11", "sw_mac": "aa:bb:cc:00:00:99",
                                      "is_wired": True}])
hm._topo.update({"ts": 0.0, "sw_by_mac": {}, "wired": {}})
sweep(snap("home", t_pull))
inc2 = infra_open()[0]
check("  a client the controller placed behind another switch is never named",
      "Shield - Bedroom" not in inc2.get("cause", ""))
hm.NET_CLIENT = None
hm._topo.update({"ts": 0.0, "sw_by_mac": {}, "wired": {}})

# ── 4 · recovery clears ─────────────────────────────────────────────────────
gear_state(offline=False)
sweep(snap("home", _T.now))
check("gear back online to the controller: the incident clears",
      infra_open() == [])

# ── 5 · fail open ───────────────────────────────────────────────────────────
def _boom():
    raise RuntimeError("controller unreachable")
hm.GEAR_FN = _boom
sweep(snap("not_home", _T.now))
check("a controller that errors: no gear list, no invented finding, no crash",
      infra_open() == [])
hm.GEAR_FN = None
sweep(snap("not_home", _T.now))
check("no controller at all: consciously uncovered — nothing invented",
      infra_open() == [])

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

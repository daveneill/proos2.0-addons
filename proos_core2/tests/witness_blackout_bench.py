"""One dead integration is not forty dead devices.
Run: python3 tests/witness_blackout_bench.py

A-6, RULED BY DAVE 16 AUG 2026 — *"yeah 2"*: **name the real fault.**

WHAT WAS MEASURED ON HIS OWN BOX THAT DAY. All **111** device trackers come from
**one** UniFi config entry, and ProOS deliberately prefers that controller's view
over a TCP probe for every watched device ("the controller's presence beats a
blind probe"). One config entry was therefore the single point of failure for the
entire second-signal layer — and `unavailable` was read as *the device is gone*.

So a UniFi reboot, a firmware update or an expired sign-in would have raised a
red OFFLINE fault on **every television in the house at the same instant**, each
one telling the installer to check a power cable nobody had unplugged. The van
roll the product exists to prevent, caused by the product.

Half the ruling is in `watcher.py` (silence is not evidence — benched in
`watcher_signal_claim_bench.py`). This is the other half.

WHAT THIS BENCH DRIVES
----------------------
`healthmon.witness_blackout_check()` and `healthmon.for_audience()`. Real calls.

 1. many witnesses going quiet at once, sharing ONE integration, SUSTAINED
    -> exactly ONE incident, naming the integration and counting the devices
 2. it says out loud that the devices are probably FINE — the failure is
    ProOS's ability to check them, not the devices
 3. a few quiet witnesses is NOT a blackout (one device's problem stays one
    device's problem)
 4. witnesses split across TWO integrations -> no claim (it cannot be named,
    so it is not named)
 5. an unreadable registry -> no claim (blind is not broken)
 6. it must SUSTAIN — a controller reboot clears itself, like a switch reboot
 7. FAULT CLASS (Dave, 16 Aug): this is an INSTALLER card and never reaches
    the homeowner's dashboard
 8. …and the class defaults CLOSED: a check that forgets to declare an
    audience is an installer's card, never a homeowner's
"""
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_bo_"))

from proos import netmap as _nm                                  # noqa: E402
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
hm.STATE_PATH = os.path.join(tempfile.mkdtemp(prefix="proos_bs_"), "st.json")
hm.CLIENT = object()          # presence only; the registry is stubbed below

NOW = 5_000_000.0


def registry(entry_map, entry_title="UniFi Network", domain="unifi"):
    """Stub HA's registries: {sensor_eid: entry_id}."""
    entries = [{"entry_id": e, "domain": domain,
                "title": entry_title if e == "E1" else "Other Network"}
               for e in sorted(set(entry_map.values()))]
    entities = [{"entity_id": s, "config_entry_id": e}
                for s, e in entry_map.items()]
    _nm.load_registries = lambda *a, **k: (entries, [], entities)


def report(n_mute, bound, entry="E1", start=0):
    muted = [{"name": "Device %d" % i, "entity": "media_player.d%d" % i,
              "sensor": "device_tracker.d%d" % i}
             for i in range(start, start + n_mute)]
    return {"witness_mute": muted, "witness_bound": bound}


def blackouts():
    return [i for i in hm.incidents() if i["kind"] == "witness_blackout"]


def reset():
    hm._first_bad.clear()
    hm._open.clear()


def sustained(rep):
    """Drive TWO sweeps, INFRA_SECS apart — the only way to reach the card.

    THE BENCH BUG THIS EXISTS TO PREVENT (found 16 Aug by mutation-testing this
    very file): the negative cases below were originally driven with a SINGLE
    call. A single call can never open an incident, because the first sighting
    only starts the sustain clock — so "no card appeared" was true no matter
    what the code did. Removing the guard those checks were meant to protect
    left them GREEN. A check that cannot fail is not a check, and the only
    reason this one was caught is that every change here gets mutation-tested."""
    reset()
    hm.witness_blackout_check(NOW, set(), rep)
    hm.witness_blackout_check(NOW + hm.INFRA_SECS + 1, set(), rep)


# ── 1 · the real thing: a fleet of witnesses goes dark together ────────────
reset()
registry({"device_tracker.d%d" % i: "E1" for i in range(16)})
seen = set()
hm.witness_blackout_check(NOW, seen, report(16, 16))
check("a first sighting accuses nobody — the window has not elapsed",
      len(blackouts()), 0)

seen = set()
hm.witness_blackout_check(NOW + hm.INFRA_SECS + 1, seen, report(16, 16))
inc = blackouts()
check("sustained: exactly ONE incident, not sixteen", len(inc), 1)
check("  …and it NAMES the integration", "UniFi Network" in inc[0]["title"])
check("  …and counts the devices", "16 devices" in inc[0]["title"])
check("  …at critical severity", inc[0]["severity"], "critical")

# ── 2 · it says the devices are probably fine ─────────────────────────────
cause = inc[0]["cause"]
check("the card says this is ONE integration, not 16 faulty devices",
      "not 16" in cause)
check("  …that the devices themselves are almost certainly fine",
      "almost certainly" in cause)
check("  …that ProOS is NOT accusing any of them",
      "NOT raising a fault" in cause)
check("  …and what was actually lost: the independent way to CHECK them",
      "independent way to CHECK" in cause)
check("  …it names the affected devices, so the total can be walked",
      "Device 0" in cause)

# ── 3 · FAULT CLASSES (Dave, 16 Aug) ──────────────────────────────────────
check("this is an INSTALLER card", inc[0]["audience"], hm.AUD_INSTALLER)
check("  …Pro sees it", len(hm.for_audience(inc, hm.AUD_INSTALLER)), 1)
check("  …the homeowner's dashboard does NOT",
      hm.for_audience(inc, hm.AUD_HOME), [])

# the class defaults CLOSED — an undeclared card stays inside Pro
reset()
hm._ensure("hm-test-default", {
    "kind": "test", "room": "site", "slug": "site", "severity": "warning",
    "title": "a check that forgot to declare an audience",
    "cause": "x", "subject": "x", "actions": []}, quiet=True)
_d = hm.get("hm-test-default")
check("a card that declares NO audience defaults to installer-only",
      _d["audience"], hm.AUD_INSTALLER)
check("  …so it can never reach the homeowner by oversight",
      hm.for_audience([_d], hm.AUD_HOME), [])

# ── 3b · the harness can actually OPEN a card (so the negatives mean something)
sustained(report(16, 16))
check("CONTROL: the two-sweep harness does open a card when it should",
      len(blackouts()), 1)

# ── 4 · a few quiet witnesses is not a blackout ───────────────────────────
sustained(report(2, 16))
check("two quiet witnesses out of sixteen is not a fleet outage",
      len(blackouts()), 0)

sustained(report(5, 40))
check("five out of forty is not a blackout either — it must be most of them",
      len(blackouts()), 0)

# ── 5 · it must be ONE integration, or it is not named ────────────────────
registry(dict({"device_tracker.d%d" % i: "E1" for i in range(8)},
              **{"device_tracker.d%d" % i: "E2" for i in range(8, 16)}))
sustained(report(16, 16))
check("witnesses split across TWO integrations -> no claim is made",
      len(blackouts()), 0)

# ── 6 · blind is not broken ───────────────────────────────────────────────
_saved = _nm.load_registries


def _boom(*a, **k):
    raise RuntimeError("registry unreadable")


_nm.load_registries = _boom
sustained(report(16, 16))
check("an unreadable registry -> ProOS says NOTHING, never guesses",
      len(blackouts()), 0)
_nm.load_registries = _saved

# ── 7 · a controller reboot clears itself ─────────────────────────────────
reset()
registry({"device_tracker.d%d" % i: "E1" for i in range(16)})
seen = set()
hm.witness_blackout_check(NOW, seen, report(16, 16))
seen = set()
hm.witness_blackout_check(NOW + 60, seen, report(16, 16))     # 1 min later
check("a one-minute controller reboot never opens a card", len(blackouts()), 0)

# and the recovery: witnesses come back, the sweep clears it
seen = set()
hm.witness_blackout_check(NOW + hm.INFRA_SECS + 1, seen, report(16, 16))
check("but a sustained one DOES open", len(blackouts()), 1)
seen = set()
hm.witness_blackout_check(NOW + hm.INFRA_SECS + 2, seen,
                          {"witness_mute": [], "witness_bound": 16})
hm._sweep_clears(seen)
check("  …and the witnesses returning clears it", len(blackouts()), 0)

# ── 8 · no watcher wired at all -> silence, not a crash ───────────────────
reset()
hm.WATCHERS = None
seen = set()
hm.witness_blackout_check(NOW + hm.INFRA_SECS + 1, seen)
check("no watcher injected -> nothing claimed, nothing raised",
      len(blackouts()), 0)


# ── 9 · THE FILTER LIVES IN THE API, NOT IN THE SURFACE ───────────────────
# Dave's ruling only holds if a homeowner's dashboard cannot RECEIVE an
# installer card — not merely decline to draw one. `/health/incidents` grew an
# `?audience=home` query this build, and the server applies `for_audience()`
# before serialising. These pin the function that route calls, and that the
# route calls it: a filter in a template is a habit; a filter you can only
# break by editing the server is a contract.
SRV = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
_h = SRV[SRV.index('if parts == ["health", "incidents"]'):]
_h = _h[:_h.index('if parts == ["presence"]')]
check("the incidents route reads the audience from the query",
      'get(\n                    "audience"' in _h or '"audience"' in _h)
check("  …and filters through the ONE shared function",
      "for_audience" in _h)

_f = SRV[SRV.index('if parts == ["health", "fix"]'):]
_f = _f[:_f.index('if parts == ["journal", "note"]')]
check("the REPAIR route refuses an installer card to the home surface",
      "403" in _f and "AUD_HOME" in _f)

# and the filter itself, driven both ways
_mix = [{"id": "a", "audience": hm.AUD_HOME}, {"id": "b"},
        {"id": "c", "audience": hm.AUD_INSTALLER}]
check("home sees ONLY what was explicitly released",
      [i["id"] for i in hm.for_audience(_mix, hm.AUD_HOME)], ["a"])
check("  …an UNDECLARED card is withheld from home, never leaked",
      [i["id"] for i in hm.for_audience(_mix, hm.AUD_HOME)], ["a"])
check("the installer sees everything — the mirror rule: he must read exactly "
      "what the homeowner reads, and the rest besides",
      [i["id"] for i in hm.for_audience(_mix, hm.AUD_INSTALLER)],
      ["a", "b", "c"])

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

"""Frozen session — DRIVEN, not pinned. Run:
python3 tests/frozen_session_drive_bench.py

AUDIT FINDING A-2 (15 Aug 2026). The strongest claim ProOS makes about itself is
this one:

    the network witness proves the device is streaming while its integration
    reports dead  =>  the session is frozen  =>  reload the integration

Its only bench (`frozen_heal_bench.py`) asserts the SHAPE OF THE CODE — "block
found", "gate present", a regex for `reload_config_entry`. A rewrite that keeps
those words and breaks the mechanism passes the gate. That is exactly the class
Dave rejected on 12 Aug for the Assist tools — *"9 proven live, 13 benched, 4
partial, 17 words-only"* — and it had survived in the recovery path, which is the
half of the product that touches a customer's house.

PINS REWRITTEN 16 Aug 2026 (Stage 3 build 3, Core 1.0.445), not weakened.
This harness used to drive the frozen case with state "off". Under Dave's
actual-state ruling an integration that ANSWERS "off" has a live session —
off+traffic is now the off_with_traffic readings-disagree card (driven by
frozen_offtraffic_bench.py), and the TRUE frozen session is a DEAD link
(unavailable/unknown/absent) + traffic. Every mechanic pinned here is
unchanged; only the driven state moved from "off" to "unavailable".

THIS BENCH CALLS `healthmon._scan()`. Nothing here reads source text.

WHAT IT PROVES
--------------
 1. dead entity + witness showing traffic, SUSTAINED past FROZEN_SECS
    -> the frozen_session incident opens, critical, naming the room
 2. the same conditions BEFORE the window has elapsed -> nothing opens
    (a blip is not a fault; the sustain gate is real, not decorative)
 3. dead entity with NO traffic -> nothing opens
    (the witness is what distinguishes "off" from "frozen"; without traffic a
     dead entity is simply a dead entity)
 4. AUTO_HEAL off -> no reload is issued, ever. The card and its button are the
    whole answer; ProOS never restarts anything behind the installer's back.
 5. AUTO_HEAL on -> the integration reload IS issued, for the frozen entity
 6. the per-entity cooldown is honoured: a second sweep in the same window does
    NOT fire a second reload (sessmon's cooldown, shared with link_unstable, so
    two detectors can never storm one device)
 7. the device coming back clears the incident
"""
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_fz_"))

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


# ── harness: controlled clock, silent journal, a client that records ───────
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


class _Client:
    """Records every service call so a reload can be proven, not inferred."""

    def __init__(self):
        self.calls = []

    def _req(self, method, path, data=None):
        self.calls.append((method, path, dict(data or {})))
        return {}

    def reloads(self):
        return [c for c in self.calls if "reload_config_entry" in c[1]]


hm.time = _T
hm.journal = _J
hm.STATE_PATH = os.path.join(tempfile.mkdtemp(prefix="proos_hz_"), "st.json")

SRC = "media_player.family_room_apple_tv"
RATE = "sensor.apple_tv_family_room_data_rate_2"
WIT = {SRC: {"sensors": [RATE], "min": 0.25}}


class _Act:
    key = "watch_apple_tv"
    source_eid = SRC
    targets = []
    provisional = False


class _Ctrl:
    _record_fault = None
    activities = {"watch_apple_tv": _Act()}


class _Proj:
    @staticmethod
    def load():
        return {"areas": {"family_room": {
            "committed": True, "name": "Family Room", "area_id": "family_room",
            "sources": [{"entity": SRC}]}}}


def snap(state, rate):
    return {SRC: {"state": state, "attributes": {"friendly_name":
                                                 "Family Room Apple TV"}},
            RATE: {"state": str(rate), "attributes": {}}}


def sweep(state="unavailable", rate=1.5, witnesses=WIT):
    hm.scan(snap(state, rate), _Proj, lambda r: _Ctrl(), witnesses)


def frozen():
    return [i for i in hm.incidents() if i["kind"] == "frozen_session"]


def reset_state():
    hm._first_bad.clear()
    hm._open.clear()


# ── 1 · sustained dead-entity + traffic opens the incident ─────────────────
reset_state()
hm.AUTO_HEAL = False
hm.CLIENT = _Client()

sweep()                                   # first sighting: starts the clock
check("a first sighting does not accuse — the window has not elapsed",
      len(frozen()), 0)

_T.now += hm.FROZEN_SECS + 1              # sustain past the gate
sweep()
inc = frozen()
check("sustained: the frozen_session incident opens", len(inc), 1)
check("  …at critical severity", inc[0]["severity"], "critical")
check("  …naming the room", "Family Room" in inc[0]["title"])
check("  …and it says the device is alive while the session is dead",
      "network witness" in (inc[0].get("cause") or ""))

# ── 2 · no traffic = no accusation (the witness IS the distinction) ────────
reset_state()
sweep(state="unavailable", rate=0.0)
_T.now += hm.FROZEN_SECS + 1
sweep(state="unavailable", rate=0.0)
check("dead entity with NO traffic is just a dead entity", len(frozen()), 0)

# ── 3 · no witness bound = no accusation ──────────────────────────────────
reset_state()
sweep(witnesses={})
_T.now += hm.FROZEN_SECS + 1
sweep(witnesses={})
check("no witness bound -> ProOS says nothing (blind is not broken)",
      len(frozen()), 0)

# ── 4 · AUTO_HEAL OFF: never touches the house ────────────────────────────
reset_state()
hm.AUTO_HEAL = False
hm.CLIENT = _Client()
hm._sess.clear()
sweep()
_T.now += hm.FROZEN_SECS + 1
sweep()
check("auto-heal OFF: the incident opens", len(frozen()), 1)
check("  …and NOTHING is reloaded — the card is the whole answer",
      hm.CLIENT.reloads(), [])

# ── 5 · AUTO_HEAL ON: the repair actually fires ───────────────────────────
reset_state()
hm.AUTO_HEAL = True
hm.CLIENT = _Client()
hm._sess.clear()
sweep()
_T.now += hm.FROZEN_SECS + 1
sweep()
rl = hm.CLIENT.reloads()
check("auto-heal ON: the integration reload IS issued", len(rl), 1)
check("  …for the frozen entity", rl[0][2].get("entity_id"), SRC)

# ── 6 · the cooldown stops a reload storm ─────────────────────────────────
_T.now += 60
sweep()
check("a second sweep inside the cooldown does NOT reload again",
      len(hm.CLIENT.reloads()), 1)

# ── 7 · recovery clears it ────────────────────────────────────────────────
_T.now += 60
sweep(state="playing", rate=1.5)
check("the device coming back clears the incident", len(frozen()), 0)

hm.AUTO_HEAL = False
print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

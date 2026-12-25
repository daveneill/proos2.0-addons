"""Area drift is DETECTED and REPORTED — never silently fought.
Run: python3 tests/membership_drift_bench.py

STAGE 5 BUILD 3 (16 Aug 2026). The audit: "the membership question still
has two answers (record vs HA area) with no reconciler for area drift —
the literal mechanism of 'we go back in and it's no longer assigned'."

The two answers are BOTH Dave's rulings, and they answer two different
questions: membership.area_of (5 Aug) answers "what room is this entity
in" for monitoring and room views; the committed record (4 Aug, the
quarantine retirement) is the only truth about what a committed room's
ACTIVITIES are built from. What was missing is the RECONCILER: when a
committed member's HA area drifts away from its committed room, nothing
noticed — activities kept firing while every room view filed the device
somewhere else, silently.

The reconciler is a READING plus a REPORT, never a rewrite: the retired
auto-janitor stays retired (tenet 12 — ProOS never fights HA), so the
check raises a health card naming the device, its committed room and
where HA now places it, with the repair in the installer's hands.

DRIVEN — the real membership_drift_check with a fake registry:
 1. HA area == committed room -> silence
 2. a member drifted to ANOTHER room -> a card, after the DRIFT_SECS
    sustain, naming device + both rooms; the repair is Pro's, not a
    silent write-back
 3. a member whose HA area was CLEARED -> the card says "no room"
 4. inside the sustain window -> no card yet (an installer mid-move
    never sees a flap)
 5. drift repaired -> the card clears on the next pass
 6. ONE resolver: an entity-level override back to the committed room
    beats the device area — membership.area_of decides, nothing else
 7. registry unreadable -> nothing said (blind is not broken)
 8. SOURCE PINS: the check resolves through membership.area_of and never
    writes to HA (no assign/set/_req in it)
"""
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_md_"))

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
    now = 2_000_000.0

    @staticmethod
    def time():
        return _T.now


hm.time = _T
hm.STATE_PATH = os.path.join(tempfile.mkdtemp(prefix="proos_md2_"), "st.json")
hm.CLIENT = object()   # present; the stubbed registries below do the reading

EID = "media_player.bedroom_apple_tv"


class Proj:
    @staticmethod
    def load():
        return {"areas": {"bedroom": {
            "committed": True, "name": "Bedroom", "area_id": "bedroom",
            "display": None, "sources": [EID], "audio": []}}}

    @staticmethod
    def _area_members(rec):
        return [e for e in ([rec.get("display")] + list(rec.get("sources") or [])
                            + list(rec.get("audio") or [])) if e]


def registries(ent_area=None, dev_area=None, present=True):
    entities = ([{"entity_id": EID, "area_id": ent_area,
                  "device_id": "dev1", "name": "Bedroom Apple TV"}]
                if present else [])
    devices = [{"id": "dev1", "area_id": dev_area}]
    _nm.load_registries = lambda *a, **k: ([], devices, entities)
    _nm.load_areas = lambda *a, **k: {"bedroom": "Bedroom", "study": "Study"}


def drift_cards():
    return [i for i in hm.incidents() if i["kind"] == "membership_drift"]


def sweep(run):
    seen = set()
    run(seen)
    hm._sweep_clears(seen)


def tick():
    fn = getattr(hm, "membership_drift_check", None)   # absent pre-fix -> red
    if fn:
        sweep(lambda seen: fn(_T.now, seen, Proj))


def reset():
    hm._first_bad.clear()
    hm._open.clear()
    _T.now = 2_000_000.0


# 1 · in place: silence
reset()
registries(ent_area=None, dev_area="bedroom")
tick()
check("a member sitting in its committed room raises nothing", drift_cards(), [])

# 2 · drifted to another room: a card, sustained, with the repair in Pro
reset()
registries(ent_area=None, dev_area="study")
tick()
check("inside the sustain window: no card yet (an installer mid-move "
      "never sees a flap)", drift_cards(), [])
_T.now += getattr(hm, "DRIFT_SECS", 120) + 1
tick()
cards = drift_cards()
# RE-PINNED 17 Dec 2026, register 1995 — Dave 18:29: "when something is taken out of a room or integration removed its needs
# to be forgotten and not monitored". The platform's room wins: a member moved to another room raises NO card.
check("a member moved to another room raises no card — the platform's room wins (1995)", len(cards), 0)

# 3 · area cleared entirely: the card says no room
reset()
registries(ent_area=None, dev_area=None)
tick()
_T.now += getattr(hm, "DRIFT_SECS", 120) + 1
tick()
cards = drift_cards()
check("a member taken out of every room raises no card — it is forgotten (1995)", cards, [])

# 5 · repaired: the card clears on the next pass
registries(ent_area=None, dev_area="bedroom")
tick()
check("drift repaired: the card clears", drift_cards(), [])

# 6 · one resolver: the entity-level override decides
reset()
registries(ent_area="bedroom", dev_area="study")
tick()
_T.now += getattr(hm, "DRIFT_SECS", 120) + 1
tick()
check("an entity-level override back to the room beats the device area — "
      "membership.area_of decides", drift_cards(), [])

# 4b · STAGE 1 (23 Aug 2026, register 254): the record's OWN identity is
# dead — the home renamed or rebuilt the room. The device did not move;
# the card must say so, and must NOT tell the installer to re-assign a
# device that is exactly where it belongs.
reset()
Proj.load = staticmethod(lambda: {"areas": {"becs_office": {
    "committed": True, "name": "Bec's Office", "area_id": "becs_office",
    "display": None, "sources": [EID], "audio": []}}})
registries(ent_area=None, dev_area="bec_s_office")
_nm.load_areas = lambda *a, **k: {"bec_s_office": "Bec's Office",
                                  "study": "Study"}
tick()
_T.now += getattr(hm, "DRIFT_SECS", 120) + 1
tick()
cards = drift_cards()
check("a DEAD stored identity raises one card", len(cards), 1)
_c = cards[0]["cause"] if cards else ""
_t = cards[0]["title"] if cards else ""
check("  ...the card says the room was renamed or rebuilt, not that the "
      "device moved", "renamed or rebuilt" in _t or "renamed or rebuilt" in _c)
check("  ...it says the device did NOT move", "did not move" in _c)
# Register 2021 (Dave, 18 Dec 2026: "commit should just be save"): the fix
# is now worded "save the room again" — same fix, the platform's word.
check("  ...the fix it names is saving the room again, never re-assign the device",
      "save the room again" in _c and "e-assign" not in _c)
check("  ...and when the two rooms wear ONE name, it says that too — "
      "never 'committed to X but filed in X'",
      "same name" in _c)
# 2c (23 Aug 2026, register 260): the card CARRIES its own repair — a
# one-tap act that runs the same proven reconciler a commit runs. The
# tap is the consent; ProOS never runs it on its own.
check("  ...and the card carries the one-tap 'Adopt its new home' act",
      (cards[0].get("actions") if cards else None),
      [{"kind": "adopt_home", "room": "becs_office",
        "label": "Adopt Its New Home"}])

# 4c · live identity, drifted member, and the OTHER room wears the same
# name: the card disambiguates instead of printing X-but-X.
reset()
Proj.load = staticmethod(lambda: {"areas": {"bedroom": {
    "committed": True, "name": "Bedroom", "area_id": "bedroom",
    "display": None, "sources": [EID], "audio": []}}})
registries(ent_area=None, dev_area="bedroom2")
_nm.load_areas = lambda *a, **k: {"bedroom": "Bedroom",
                                  "bedroom2": "Bedroom"}
tick()
_T.now += getattr(hm, "DRIFT_SECS", 120) + 1
tick()
cards = drift_cards()
check("moved to a room wearing the same name: no card (1995)", cards, [])
# restore the original fixtures for the checks below
Proj.load = staticmethod(lambda: {"areas": {"bedroom": {
    "committed": True, "name": "Bedroom", "area_id": "bedroom",
    "display": None, "sources": [EID], "audio": []}}})

# 4d · areas unreadable but entities present: a real drift still cards,
# and it must be the ORDINARY drift card — a dead identity is never
# claimed off an empty area reading (blind is not broken).
reset()
registries(ent_area=None, dev_area="study")
_nm.load_areas = lambda *a, **k: {}
tick()
_T.now += getattr(hm, "DRIFT_SECS", 120) + 1
tick()
cards = drift_cards()
check("areas unreadable: never a 'renamed or rebuilt' card claimed blind, and no moved card (1995)", cards, [])
_nm.load_areas = lambda *a, **k: {"bedroom": "Bedroom", "study": "Study"}

# 4e · STAGE 2a (23 Aug 2026, register 256): the card speaks the LIVE
# name — a room renamed in HA must not card under its old stored name.
reset()
Proj.load = staticmethod(lambda: {"areas": {"bedroom": {
    "committed": True, "name": "Old Bedroom", "area_id": "bedroom",
    "display": None, "sources": [EID], "audio": []}}})
registries(ent_area=None, dev_area="study")
_nm.load_areas = lambda *a, **k: {"bedroom": "New Bedroom",
                                  "study": "Study"}
tick()
_T.now += getattr(hm, "DRIFT_SECS", 120) + 1
tick()
cards = drift_cards()
check("a renamed room whose member moved: no card (1995)", cards, [])
_nm.load_areas = lambda *a, **k: {"bedroom": "Bedroom", "study": "Study"}
Proj.load = staticmethod(lambda: {"areas": {"bedroom": {
    "committed": True, "name": "Bedroom", "area_id": "bedroom",
    "display": None, "sources": [EID], "audio": []}}})

# 7 · registry unreadable: nothing said
reset()
registries(present=False)
_nm.load_registries = lambda *a, **k: ([], [], [])
tick()
_T.now += getattr(hm, "DRIFT_SECS", 120) + 1
tick()
check("no registry: nothing said — blind is not broken", drift_cards(), [])

# 8 · source pins
src = open(os.path.join(HERE, "..", "proos", "healthmon.py"),
           encoding="utf-8").read()
import re                                                        # noqa: E402
body = re.search(r"def membership_drift_check\(.*?(?=\ndef |\nclass )",
                 src, re.S)
# CODE only: neighbouring comment blocks quote route names ("POST /…") and a
# record of a write is not a write.
body = re.sub(r"^\s*#.*$", "", body.group(0) if body else "", flags=re.M)
check("SOURCE PIN: the check resolves through membership.area_of",
      "membership.area_of(" in body)
check("SOURCE PIN: the check never writes to HA — report, never rewrite",
      not re.search(r"set_entity_area|_req\(|call_service|POST", body))

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

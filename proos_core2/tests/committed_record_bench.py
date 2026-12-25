"""The record is the truth — bench. Run: python3 tests/committed_record_bench.py

MOTIVATING FAILURE (found 4 Aug 2026, the one-line bug behind a week of
"we keep going backwards"):

    controller._committed_cluster()  did
        rec = project.load()["areas"].get(self.area)      # self.area is a NAME
    but the project is KEYED BY area_id ("key by the IMMUTABLE area_id,
    never the name" — project.py). `_resolve_rec()` exists precisely to
    accept either, and this was the ONE call site that didn't use it.

    So it returned None for EVERY room, ALWAYS, and every committed room's
    runtime was built from DISCOVERY instead of its own record. Family
    Room's `watch_family_room_shield` (the Google Cast twin, which is not
    in the record and never can be) was therefore permanently provisional,
    and "commit didn't fully apply" could never clear.

RULES PINNED
------------
* a committed room resolves by area_id — and ONLY by area_id (re-pinned
  13 Sep 2026, register 441: the name tolerance let a record be found by
  a stale copy of a name; a name is resolved to an id at the door,
  server.resolve_area_id, before it reaches project.py)
* committed-but-unbuildable NEVER silently falls back to discovery
  ("a wrong answer is worse than none")
* an uncommitted room still discovers, exactly as before
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from proos import project                                    # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


TV = "media_player.family_room_tv"
SHD = "media_player.family_room_shield_2"

PROJ = {"version": 1, "areas": {
    # keyed by area_id, exactly as project.suggest() writes it
    "family_room": {"area_id": "family_room", "name": "Family Room",
                    "committed": True, "display": TV, "sources": [TV, SHD],
                    "audio": [], "kind": "tv"},
    "study": {"area_id": "study", "name": "Study", "committed": False,
              "display": None, "sources": [], "audio": []},
    "garage": {"area_id": "garage", "name": "Garage", "committed": True,
               "display": None, "sources": [], "audio": [], "kind": "music"},
}}

# ── the id resolves; a name does NOT (register 441) ────────────────────────
check("committed room resolves by AREA_ID",
      (project.committed_record(PROJ, "family_room") or {}).get("name"),
      "Family Room")
check("a room NAME resolves nothing here — names are input, resolved to an id at the door",
      project.committed_record(PROJ, "Family Room"), None)
check("the controller is keyed by area_id and asks by area_id",
      "project.committed_record(project.load(), self.area_id)" in
      open(os.path.join(os.path.dirname(__file__), "..", "proos", "controller.py"), encoding="utf-8").read(), True)

# ── what is NOT a committed, buildable record ──────────────────────────────
check("uncommitted room -> None (discovery is correct for it)",
      project.committed_record(PROJ, "study"), None)
check("committed but no display -> None (nothing to build)",
      project.committed_record(PROJ, "garage"), None)
check("unknown room -> None", project.committed_record(PROJ, "cellar"), None)
check("empty project -> None", project.committed_record({}, "family_room"),
      None)
check("junk project -> None, never raises",
      project.committed_record(None, "family_room"), None)

# ── the honesty rule: is this room committed AT ALL? ───────────────────────
# Distinguishes "uncommitted, discovery is right" from "committed but the
# record can't be built" — the second must raise, never guess.
check("is_committed by name is NOT a thing any more (reg 441)", project.is_committed(PROJ, "Family Room"), False)
check("is_committed by id", project.is_committed(PROJ, "family_room"), True)
check("uncommitted room is not committed",
      project.is_committed(PROJ, "study"), False)
check("committed-but-displayless IS committed (it is a MUSIC room)",
      project.is_committed(PROJ, "garage"), True)
check("unknown room is not committed",
      project.is_committed(PROJ, "cellar"), False)

# ── a legacy record keyed by NAME is moved onto its id by reconcile_area_ids
#    (from where its devices actually sit), never matched by its words ──────
LEGACY = {"areas": {"Family Room": {"name": "Family Room", "committed": True,
                                    "display": TV, "sources": [TV]}}}
check("a legacy name-keyed record is not found by the room's ID until it is moved",
      project.committed_record(LEGACY, "family_room"), None)
_moved = project.reconcile_area_ids(
    LEGACY, [{"area_id": "family_room", "name": "Family Room"}],
    [{"entity_id": TV, "device_id": "d1", "area_id": None}],
    [{"id": "d1", "area_id": "family_room"}])
check("  …reconcile moves it onto the live id its devices sit in",
      ([m.get("to") for m in _moved], list(LEGACY["areas"].keys())), (["family_room"], ["family_room"]))
check("  …and from then on it resolves by id",
      (project.committed_record(LEGACY, "family_room") or {}).get("display"), TV)

# ── SOURCE PIN: the controller must use the resolver, never a raw get ──────
_ctrl = open(os.path.join(os.path.dirname(__file__), "..", "proos",
                          "controller.py"), encoding="utf-8").read()
check("controller resolves through committed_record()",
      "project.committed_record(" in _ctrl, True)
check("controller no longer does a raw name-keyed dict get",
      'project.load().get("areas") or {}).get(self.area)' in _ctrl, False)
check("a committed room NEVER falls through to discover_av",
      "if _committed:" in _ctrl and "self._record_fault" in _ctrl, True)

# ── A MUSIC ROOM IS NOT A FAULT (regression found live, 4 Aug) ─────────────
# The first cut of the never-fall-back rule keyed on is_committed() alone, so
# every committed MUSIC room (no display, by design — Office, Study, Ryan's
# Room, all publishing verdicts perfectly) reported "the room's record can't
# be read". The fault is only real when the record NAMES a display and the
# cluster still can't be built.
check("the fault test requires a DISPLAY in the record, not just committed",
      '_rec.get("committed") and _rec.get("display")' in _ctrl, True)
check("…and is_committed() alone no longer gates it",
      "_p.is_committed(_p.load(), self.area" in _ctrl, False)
check("a music room resolves to no AV cluster (correct) …",
      project.committed_record(PROJ, "garage"), None)
check("… and that is NOT a record fault",
      bool((PROJ["areas"]["garage"]).get("display")), False)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

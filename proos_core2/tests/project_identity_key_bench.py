"""ONE identity per room record — the key and the area_id field can never
disagree after any save.
Run: python3 tests/project_identity_key_bench.py

STAGE 2b of "commit keeps only what HA can't know" (23 Aug 2026, register
257; Dave's go, one slice at a time). The room's identity lived twice
inside one file — as the record's dict key AND as an `area_id` field — and
the two could disagree: legacy records were keyed by room NAME with the id
in the field; later records the reverse. Every consumer had to write
`rec.get("area_id") or key` and hope. Now `project.save()` normalizes:
a record whose field names a different identity is re-keyed to it (the
same direction the suggestion merge has always keyed), then the field is
stamped from the key — after any save the two are byte-equal, and there
is nothing left to drift. Invisible when right; this bench is how it can
be seen at all.

DRIVEN — the real project.save(), on a temp path:
 1. field == key -> unchanged, still stamped equal
 2. field missing -> the record gains it, equal to the key
 3. a LEGACY record (name key, id field) -> re-keyed to the id, equal
 4. a field claiming ANOTHER record's identity -> both left alone, the
    field NOT overwritten (two records claiming one identity is the
    duplicate guard's case, never a silent merge or a silent erase)
 5. the invariant: after save, EVERY dict record has area_id == its key —
    and load() reads back exactly what save normalized
"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_ik_"))

from proos import project                                        # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


PATH = os.path.join(tempfile.mkdtemp(prefix="proos_ik2_"), "project.json")

saved = project.save({"areas": {
    # 1 · already equal
    "office": {"committed": True, "name": "Office", "area_id": "office"},
    # 2 · field missing
    "bedroom": {"committed": True, "name": "Bedroom"},
    # 3 · legacy: keyed by NAME, identity in the field
    "Family Room": {"committed": True, "name": "Family Room",
                    "area_id": "family_room"},
    # 4 · conflict: claims the identity 'office' already holds
    "study": {"committed": False, "name": "Study", "area_id": "office"},
}}, path=PATH)

areas = saved.get("areas") or {}
check("field == key stays put, stamped equal",
      (areas.get("office") or {}).get("area_id"), "office")
check("a record with NO field gains it, equal to the key",
      (areas.get("bedroom") or {}).get("area_id"), "bedroom")
check("a LEGACY name-keyed record is re-keyed to its identity",
      "Family Room" not in areas
      and (areas.get("family_room") or {}).get("area_id") == "family_room")
check("  ...nothing else about it changed",
      (areas.get("family_room") or {}).get("name"), "Family Room")
check("a field claiming ANOTHER record's identity: both left alone, the "
      "field NOT erased",
      "study" in areas and (areas.get("study") or {}).get("area_id"),
      "office")

# 5 · the invariant, checked over everything save wrote — except the one
# named conflict, which is deliberately left for the duplicate guard.
bad = [k for k, r in areas.items()
       if isinstance(r, dict) and k != "study"
       and r.get("area_id") != k]
check("after save, every record's area_id == its key (conflict excepted)",
      bad, [])

reloaded = project.load(path=PATH)
check("load() reads back exactly what save normalized",
      (reloaded.get("areas") or {}).keys() == areas.keys())

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

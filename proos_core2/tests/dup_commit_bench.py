"""
Duplicate-commit guard bench — run: python3 tests/dup_commit_bench.py

A12 (3 Aug): one entity committed to two rooms poisons attribution.
POST /project refuses (409) and names the rooms. Pinned rules:
duplicates ACROSS committed rooms report; duplicates WITHIN one room
are fine (A1 first-role-wins); uncommitted rooms never count.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos.project import duplicate_members                    # noqa: E402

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
ATV = "media_player.atv"

clean = {"areas": {
    "family_room": {"committed": True, "name": "Family Room",
                    "display": TV, "sources": [TV, ATV]},
    "office": {"committed": True, "name": "Office",
               "speakers": ["media_player.office_homepod"]}}}
check("clean project -> no duplicates", duplicate_members(clean), [])
check("same entity twice WITHIN a room is fine (A1 handles roles)",
      duplicate_members({"areas": {"x": {"committed": True, "name": "X",
                                         "display": TV, "sources": [TV]}}}),
      [])

dup = {"areas": {
    "family_room": {"committed": True, "name": "Family Room",
                    "sources": [ATV]},
    "bedroom": {"committed": True, "name": "Bedroom", "sources": [ATV]}}}
d = duplicate_members(dup)
check("cross-room duplicate reported", len(d), 1)
check("  names the entity", d[0]["entity"], ATV)
check("  names BOTH rooms", sorted(d[0]["rooms"]),
      ["Bedroom", "Family Room"])

half = {"areas": {
    "family_room": {"committed": True, "name": "Family Room",
                    "sources": [ATV]},
    "bedroom": {"committed": False, "name": "Bedroom", "sources": [ATV]}}}
check("uncommitted rooms never count", duplicate_members(half), [])

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

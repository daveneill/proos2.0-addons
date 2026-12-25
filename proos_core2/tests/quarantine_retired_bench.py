"""The no-auto-room quarantine is RETIRED — withdrawal pin.
Run: python3 tests/quarantine_retired_bench.py

Withdrawn ideas keep their benches (tenet 12), so the withdrawal cannot
creep back.

WHY IT WENT (Dave, 4 Aug 2026): "we only had this because on onboarding
devices would auto add and create rooms and felt this was not required,
so you built a way it would unassign after being assigned — that sounds
like it is going against HA, which is what's leading to some of these
issues."

He was right. ProOS was deriving room membership from HA's areas and then
fighting HA to keep that derivation clean, on a 45-second loop, forever.
The costs: a room assigned in HA silently reverted, with no incident and
no journal the installer could see; commissioning had to write an
invisible entity-area "pin" to protect devices from our own janitor; and
Pro could say "in this room" and "Not in a room" about one device.

THE STANDING RULE THIS PINS
---------------------------
The committed record is the only truth about what is in a room. HA is a
device and protocol layer; its areas are an input to SUGGESTIONS and a
courtesy for HA's own UI — never ProOS truth, and never something ProOS
fights. A DELIBERATE placement still writes HA's area (POST
/project/assign); what is gone is the automatic un-placement.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

_HERE = os.path.dirname(__file__)
PROJECT = open(os.path.join(_HERE, "..", "proos", "project.py"),
               encoding="utf-8").read()
SERVER = open(os.path.join(_HERE, "..", "server.py"), encoding="utf-8").read()
CONFIG = open(os.path.join(_HERE, "..", "config.yaml"), encoding="utf-8").read()

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


# ── the function, the loop, the option: all gone ───────────────────────────
from proos import project                                    # noqa: E402
check("quarantine_auto_rooms() no longer exists",
      hasattr(project, "quarantine_auto_rooms"), False)
check("…and is not defined anywhere in project.py",
      "def quarantine_auto_rooms" in PROJECT, False)
check("the background loop is gone",
      "def _quarantine_loop" in SERVER, False)
check("…and no thread starts it",
      "proos-no-auto-room" in SERVER, False)
check("the /project/suggest call is gone",
      "quarantine_auto_rooms(" in SERVER, False)
check("the add-on option is gone from the defaults",
      "auto_room_quarantine" in CONFIG, False)
check("PROOS_QUARANTINE_SEC is gone", "PROOS_QUARANTINE_SEC" in SERVER, False)

# ── the tombstone explains WHY, so nobody rebuilds it ──────────────────────
check("a tombstone records the withdrawal",
      "NO-AUTO-ROOM QUARANTINE — RETIRED" in PROJECT, True)
check("…and names the rule that replaced it",
      "the committed record is the only truth" in PROJECT.lower(), True)

# ── what MUST still work: deliberate placement ─────────────────────────────
check("a deliberate placement still writes the HA area",
      'parts == ["project", "assign"]' in SERVER, True)
# RE-PINNED, register 817 (Dave 13 Oct 08:43 "yes"): platform 2026.10.1 refuses a room on an entity with no name of its
# own ("set the area on its device instead"), so the placement goes through roomplace.place — still the platform's area,
# still cleared on an empty area_id; now on the DEVICE for such an entity.
check("…through roomplace.place (the platform's road: device or entity), clearing on an empty area_id",
      "_rp.place(_client, eid, aid or None)" in SERVER, True)

# ── and the thing that replaced it: the record is the truth ────────────────
check("committed_record() is the one resolver",
      hasattr(project, "committed_record"), True)
check("record_from_labels() can heal a lost record",
      hasattr(project, "record_from_labels"), True)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

"""Backups ride the platform's own schedule — Dave's ruling 2 Oct 2026, register 662.
Run: python3 tests/backups_ride_the_platform_schedule_bench.py

Read on Dave's box: the platform's automatic backup ran daily (local + cloud) AND ProOS's
own loop took a second full 2 GB backup each day — two on 28 Sep after a restart. Ruling:
"let the platform do it". BEHAVIOUR, driven:
 1. the platform's config reads as Pro's card: on, its time (or "the box chooses"), keep,
    full, encrypted, where it goes, when it last ran
 2. "never" reads as off; a config the box did not give reads as unknown, not off
 3. Pro's edit becomes only the fields it changed — the platform keeps where backups go,
    the encryption key and the add-on list
 4. a bad time or count is refused before anything reaches the box
 5. Core runs no backup schedule of its own any more
"""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import platform_backup as pb  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


BOX = {"config": {"schedule": {"recurrence": "daily", "time": None, "days": []},
                  "retention": {"copies": 3, "days": None},
                  "create_backup": {"agent_ids": ["hassio.local", "cloud.cloud"], "include_all_addons": True,
                                    "include_database": True, "password": "secret"},
                  "last_completed_automatic_backup": "2026-10-03T05:39:02+10:00"}}
c = pb.summarise(BOX)
check("1 · on", c["enabled"], True)
check("1 · the box chooses the time (None, never a guessed one)", c["time"], None)
check("1 · keeps 3, full, encrypted", (c["keep"], c["full"], c["encrypted"]), (3, True, True))
check("1 · goes off the box too (cloud)", c["off_device"], True)
check("1 · when it last ran", c["last_completed"], "2026-10-03T05:39:02+10:00")
check("1 · the key itself is never handed on", "secret" in repr(c), False)
check("2 · never reads as off", pb.summarise({"config": {"schedule": {"recurrence": "never"}}})["enabled"], False)
check("2 · nothing said reads as unknown, not off", pb.summarise({})["enabled"], None)
f = pb.update_fields({"enabled": True, "time": "3:5", "keep": 7}, c)
check("3 · on at a time + keep → schedule and retention only",
      f, {"schedule": {"recurrence": "daily", "time": "03:05"}, "retention": {"copies": 7, "days": None}})
check("3 · off → recurrence never, nothing else", pb.update_fields({"enabled": False}, c), {"schedule": {"recurrence": "never"}})
check("3 · where backups go and the key are never sent",
      "agent_ids" in repr(pb.update_fields({"full": False}, c)) or "password" in repr(pb.update_fields({"full": False}, c)), False)
for bad in ({"time": "25:00", "enabled": True}, {"keep": 0}):
    try:
        pb.update_fields(bad, c)
        check("4 · refused: %r" % bad, False)
    except ValueError:
        check("4 · refused: %r" % bad, True)
src = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
check("5 · Core runs no backup loop of its own (no thread, no Supervisor backup on a timer)",
      ("_auto_backup_loop" in src) or ("_run_auto_backup" in src), False)
print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

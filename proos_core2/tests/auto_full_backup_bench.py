"""The box's own full backup, run automatically — only when the daily backups are healthy (register 1024).
Run: python3 tests/auto_full_backup_bench.py

Dave, 27 Oct 08:42, chose option 2. Measured 26 Oct (1023a): the Supervisor's no_current_backup clears only for its
own "full" backup type; the daily automatic backups are always "partial" to it even holding every add-on, so the
warning would return every few days and alert the phones (backup failure is critical). ProOS now applies the box's
own fix itself — but only when nothing is really wrong.

 1. DUE only when: the box reports no_current_backup AND offers create_full_backup; the daily backups are on, include
    every add-on and the database, and one completed within two days; ProOS has not tried in the last 20 h
 2. each missing condition is refused, with its reason (off; leaving out add-ons; none recent; no fix offered;
    already today; no problem at all)
 3. the attempt time is kept on disk — a restart does not make a second one the same day
 4. while ProOS's run is under way the card says so and does NOT alert a phone; after the grace window it is the
    plain card again and does alert (critical: backup failure)
 5. (wiring) the fault reader calls the check; the box's own suggestion is what is applied (SPELLING TEST)
"""
import os
import sys
import tempfile
import time

os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_autofb_")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import platformfaults as PF, proactive as P            # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


NOW = 2_000_000_000.0


def iso(t):
    from datetime import datetime, timezone
    return datetime.fromtimestamp(t, timezone.utc).isoformat()


RES = {"issues": [{"type": "no_current_backup", "context": "system"}],
       "suggestions": [{"type": "create_full_backup", "context": "system", "uuid": "u1"}]}
CFG = {"enabled": True, "full": True, "last_completed": iso(NOW - 6 * 3600)}

due, why = PF.auto_full_backup_due(RES, CFG, None, NOW)
check("1 · healthy, complete daily backups + the box wants its full type -> DUE", due, True)
cases = [
    ("off", RES, dict(CFG, enabled=False), None, "not on"),
    ("leaves out add-ons", RES, dict(CFG, full=False), None, "leave out the add-ons"),
    ("none recent", RES, dict(CFG, last_completed=iso(NOW - 3 * 86400)), None, "completed recently"),
    ("none ever", RES, dict(CFG, last_completed=None), None, "completed recently"),
    ("no fix offered", {"issues": RES["issues"], "suggestions": []}, CFG, None, "offers no full-backup fix"),
    ("already today", RES, CFG, NOW - 3600, "already made one today"),
    ("no problem", {"issues": [], "suggestions": []}, CFG, None, "no backup problem"),
]
for name, r, c, last, words in cases:
    d, w = PF.auto_full_backup_due(r, c, last, NOW)
    check("2 · %s -> refused, saying why" % name, (d, words in w), (False, True))
d, _w = PF.auto_full_backup_due(RES, CFG, NOW - 21 * 3600, NOW)
check("2 · the last try was yesterday -> due again", d, True)

PF.auto_record_attempt(NOW)
check("3 · the attempt time is on disk", PF.auto_last_attempt(), NOW)
PF._auto["since"] = None                                   # a "restart": memory gone, disk kept
check("3 · after a restart the same day it is NOT due again", PF.auto_full_backup_due(RES, CFG, PF.auto_last_attempt(), NOW + 60)[0], False)


class R:
    def entries(self): return []
    def repairs(self): return []
    def resolution(self): return RES


PF.refresh(R(), now=time.time())
PF.set_auto_fixing(time.time())
c = next(x for x in PF.cards() if x["subject"] == "supervisor:no_current_backup")
check("4 · while ProOS's run is under way the card says so", "ProOS is making the box's own full backup now" in c["cause"])
check("4 · …and it does NOT reach a phone", (c.get("auto_fixing"), P.incident_reaches_phone(c)), (True, False))
PF.set_auto_fixing(time.time() - PF.AUTO_GRACE_S - 5)
c = next(x for x in PF.cards() if x["subject"] == "supervisor:no_current_backup")
check("4 · past the grace window: the plain card, and it alerts (critical: backup failure)",
      (bool(c.get("auto_fixing")), "no full backup" in c["cause"], P.incident_reaches_phone(c)), (False, True, True))
PF.set_auto_fixing(None)

SRV = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
check("5 · (wiring) the fault reader runs the check, and the box's own suggestion is applied (SPELLING TEST)",
      "_auto_full_backup_maybe(snap)" in SRV and '"/resolution/suggestion/%s" % sug["uuid"]' in SRV
      and "_pf.auto_record_attempt(now)" in SRV, True)

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

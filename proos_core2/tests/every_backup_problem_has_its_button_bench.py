import os
"""EVERY BACKUP PROBLEM HAS ITS BUTTON, AND EVERY SWEEP CARD CAN BE CHECKED AGAIN (register 969t, 21 Oct 2026).

Dave, 09:42: "sort the 1 item that needs attention in my incidents on the gflip … I have enabled backups and done a
backup and it never clears … it has to have a solution in order to fix it". READ ON THE G-FLIP: the platform's
automatic backup schedule was on with NO location (agent_ids []), so every backup failed (backup_manager_error) and the
sweep's Backups card had no button and stood until the next day's sweep. DRIVES proos/sweep.py (check 8, cards,
acknowledge) and proos/platform_backup.py (update_fields) — no platform needed.
"""
import json, os, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); CORE = os.path.dirname(HERE)
sys.path.insert(0, CORE)
TMP = tempfile.mkdtemp()
os.environ["PROOS_DATA_DIR"] = TMP
from proos import sweep as SW
from proos import platform_backup as PB

passed = 0; failed = []
def check(name, cond):
    global passed
    if cond: passed += 1; print("  ok    " + name)
    else: failed.append(name); print("  FAIL  " + name)

now = time.time()
iso = lambda t: time.strftime("%Y-%m-%dT%H:%M:%S+00:00", time.gmtime(t))

class R:
    def __init__(self, c): self.c = c
    def backups(self): return self.c

def one(c):
    return SW.check_backups(R(c), now)[0]

base = {"enabled": True, "locations": ["hassio.local"], "last_completed": None, "last_attempted": None, "next": iso(now + 3600)}

it = one(dict(base, locations=[], last_attempted=iso(now - 20 * 3600)))
check("On with no location (the G-Flip, 21 Oct): a card that says so — nowhere to save, every backup fails",
      it["card"] and "nowhere to save" in it["words"])
check("…and its button chooses the box's own storage and backs up now",
      [a["kind"] for a in it["actions"]] == ["backup_location"] and "Back Up Now" in it["actions"][0]["label"])
it = one(dict(base, last_attempted=iso(now - 3600)))
check("On, a location, none completed, the last try failed: the card says the try failed and offers Back Up Now",
      it["card"] and "failed" in it["words"] and [a["kind"] for a in it["actions"]] == ["backup_now"])
it = one(dict(base, enabled=False))
check("Off: the card offers Turn On Daily Backups", [a["kind"] for a in it["actions"]] == ["backup_on"])
it = one(dict(base, last_completed=iso(now - 5 * 86400), next=iso(now - 4 * 86400)))
check("Overdue: Back Up Now", it["card"] and [a["kind"] for a in it["actions"]] == ["backup_now"])
it = one(dict(base, last_completed=iso(now - 3600), next=iso(now + 20 * 3600)))
check("A backup completed within the schedule: confirmed, no card", it["answer"] == SW.CONFIRMED and not it["card"])
# REGISTER 1023 — what a backup HOLDS (Dave's box, 26 Oct: daily backups ran and left out every add-on, ProOS Core
# included; this check said "confirmed" while the box's own Supervisor said "no current backup").
it = one(dict(base, full=False, last_completed=iso(now - 3600), next=iso(now + 20 * 3600)))
check("1023 · recent backups that LEAVE OUT the add-ons are a problem, not confirmed",
      it["answer"] == SW.PROBLEM and it["card"] and "leave out the add-ons" in it["words"] and "ProOS Core" in it["words"])
check("1023 · …and the card's button includes ProOS and backs up now",
      [a["kind"] for a in it["actions"]] == ["backup_full"] and it["actions"][0]["label"] == "Include ProOS in Backups")
it = one(dict(base, full=True, last_completed=iso(now - 3600), next=iso(now + 20 * 3600)))
check("1023 · full backups within the schedule: confirmed", it["answer"] == SW.CONFIRMED and not it["card"])
# the platform's own no_current_backup card carries the same fix, in plain words
from proos import platformfaults as PF                        # noqa: E402

class _PR:
    def entries(self): return []
    def repairs(self): return []
    def resolution(self): return {"issues": [{"type": "no_current_backup", "context": "system"}]}

PF.refresh(_PR(), now=now)
_c = next(c for c in PF.cards() if c["subject"] == "supervisor:no_current_backup")
check("1023 · the box's no-current-backup card says what it means — no FULL backup; ProOS Core is an add-on",
      "no full backup" in _c["cause"] and "ProOS Core is an add-on" in _c["cause"])
check("1023 · …and carries Include ProOS in Backups before Check Again",
      [a["kind"] for a in _c["actions"]] == ["pf_full_backup", "pf_recheck"])
SRV = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "server.py"), encoding="utf-8").read()
check("1023 · (wiring) both buttons run one routine that sets include_all_addons + database, backs up, then asks the "
      "box's own Supervisor to re-check (SPELLING TEST)",
      'if k == "backup_full":\n        return _backup_include_addons_now(iid)' in SRV
      and 'if act["kind"] == "pf_full_backup":\n        return _backup_include_addons_now(iid)' in SRV
      and 'create_backup={"include_all_addons": True, "include_database": True}' in SRV
      and '_supervisor_req("POST", "/resolution/healthcheck", None)' in SRV)
check("1023a · (wiring) the box's own fix is applied when it offers one — measured: only a Supervisor 'full' backup "
      "clears no_current_backup (SPELLING TEST)",
      'g.get("type") == "create_full_backup"' in SRV and '"/resolution/suggestion/%s" % sug["uuid"]' in SRV
      and "def _full_backup_wait():" in SRV)

# the sweep's cards — Check Again on every one, Acknowledge kept in the report
rep = {"at": now, "items": [one(dict(base, locations=[]))]}
with open(SW.LAST_PATH, "w") as fh:
    json.dump(rep, fh)
cs = SW.cards(now)
check("Every sweep card carries Check Again after its own fix",
      [a["kind"] for a in cs[0]["actions"]] == ["backup_location", "sweep_recheck"])
check("…a sweep card can be acknowledged (it used to answer 'no such incident')",
      SW.acknowledge(cs[0]["id"], now) == {"id": cs[0]["id"]} and SW.cards(now)[0].get("acknowledged"))
check("…an id that is no card is refused", SW.acknowledge("sw-nothing", now) is None)

# turning backups on in Pro names a location when the platform has none
f = PB.update_fields({"enabled": True}, {"enabled": False, "locations": []}, "hassio.local")
check("Pro's Turn On with no location names the box's own storage", f.get("create_backup", {}).get("agent_ids") == ["hassio.local"])
f = PB.update_fields({"enabled": True, "full": True}, {"enabled": False, "locations": []}, "hassio.local")
check("…and a Full choice in the same edit keeps it (not overwritten)",
      f["create_backup"].get("agent_ids") == ["hassio.local"] and f["create_backup"].get("include_database") is True)
f = PB.update_fields({"enabled": True}, {"enabled": False, "locations": ["cloud.x"]}, "hassio.local")
check("…a location the platform already has is left alone", "agent_ids" not in f.get("create_backup", {}))
f = PB.update_fields({"enabled": True}, {"enabled": False, "locations": []}, None)
check("…no local agent read, nothing invented", "create_backup" not in f)

print("\n%d passed, %d failed" % (passed, len(failed)))
sys.exit(1 if failed else 0)

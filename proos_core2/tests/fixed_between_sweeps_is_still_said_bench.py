"""A fault fixed between sweeps is still said — plan item 7, register 646 (rig T3h).
Run: python3 tests/fixed_between_sweeps_is_still_said_bench.py

The rig found it: with the installer's outlet bound, ProOS power-cycled a dead Apple TV
and had it back in under a minute — before the 60-second messenger ever saw it faulted.
Nobody was told it happened. BEHAVIOUR, driven:
 1. a recovery in the watcher's audit log since the last sweep is said once, as what
    happened ("… is back … ProOS brought it back at …")
 2. said once only — the next sweep says nothing
 3. a recovery older than Core's start is not news
 4. overnight it is not said (quiet hours: nobody needs yesterday's fixed problems)
 5. a device already announced as faulted is closed out by the normal path, not twice
"""
import os
import sys
import tempfile
import time
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", "/tmp/proos_bench_between")
os.makedirs(os.environ["PROOS_DATA_DIR"], exist_ok=True)
from proos import proactive as P  # noqa: E402

# REGISTER 1022 (critical only by default): this bench drives the delivery MACHINERY — episodes, cooldown, quiet
# hours, close-outs — for devices whose notifications switch is ON. WHO may notify is pinned, driven, in
# tests/notifications_critical_only_bench.py.
P.Proactive._item_allowed = lambda self, it: True

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


class Phone:
    def __init__(self):
        self.sent = []

    def _req(self, method, path, data=None):
        if path == "/api/services":
            return [{"domain": "notify", "services": {"mobile_app_dave": {}}}]
        if path.startswith("/api/services/notify/"):
            self.sent.append(data or {})
        return {}


AUD = tempfile.mktemp()


class W:
    audit_path = AUD

    def __init__(self, items):
        self.items = items

    def report(self):
        return {"items": self.items}


def iso(t):
    return datetime.fromtimestamp(t, timezone.utc).isoformat()


def make(items, quiet=False, state=None):
    P._quiet = (lambda: quiet)
    ph = Phone()
    pr = P.Proactive(ph, W(items), enabled=lambda: True)
    pr._state = dict(state or {})
    pr._save = lambda: None
    return pr, ph


now = time.time()
P._BOOT = now - 300
ITEM = {"entity": "remote.fr_atv", "name": "Family Room Apple TV", "status": "ok"}
with open(AUD, "w") as fh:
    fh.write("%s\tremote.fr_atv\tfault\toffline\n" % iso(now - 400))
    fh.write("%s\tremote.fr_atv\trecovered\t\n" % iso(now - 390))        # before Core started
    fh.write("%s\tremote.fr_atv\tfault\toffline\n" % iso(now - 60))
    fh.write("%s\tremote.fr_atv\tattempt_done\tassist\n" % iso(now - 30))
    fh.write("%s\tremote.fr_atv\trecovered\t\n" % iso(now - 20))
pr, ph = make([ITEM])
pr.sweep()
check("1 · a recovery since the last sweep is said", [m.get("title") for m in ph.sent], ["Family Room Apple TV is back"])
check("1 · …as what happened", "ProOS brought it back" in (ph.sent[0].get("message", "") if ph.sent else ""))
check("3 · the one before Core started is not news", len(ph.sent), 1)
pr.sweep()
check("2 · said once only", len(ph.sent), 1)
pr, ph = make([ITEM], quiet=True)
pr.sweep()
check("4 · overnight it is not said", ph.sent, [])
pr, ph = make([ITEM], state={"Family Room Apple TV": {"stage": "notified", "at": now - 50}})
pr.sweep()
check("5 · a device already announced is closed out once, not twice",
      [m.get("title") for m in ph.sent], ["Family Room Apple TV is back"])
os.remove(AUD)
print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

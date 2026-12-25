"""Health cards reach the phone — plan item 6, register 645, G-41.
Run: python3 tests/health_cards_reach_the_phone_bench.py

Until 1.0.805 proactive.py read the watcher only: a critical Health card (committed
device unreachable, Core not running) and the household's own "TV never came on" never
left Pro. Ruling R2 is OWED; built to the 1 Oct plan's recommendation, in one function
(proactive.incident_reaches_phone). RE-PINNED 26 Oct 2026 (register 1022) to Dave's ruling — critical only by
default; any other card reaches a phone only when its device's notifications switch is on. BEHAVIOUR, driven:
 1. a household card (TV never came on) does NOT reach the phone by default; with that TV's switch on it does, once,
    in its own words
 2. a critical installer card reaches the phone; an installer warning does not
 3. the same card on the next sweep is not said again (the episode machinery)
 4. a card that clears is closed out once ("Resolved: …")
 5. a card about a device the watcher already faulted is not said twice (that device's switch on)
 6. quiet hours hold a card — unless it answers a person's own act just now (that device's switch on)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", "/tmp/proos_bench_cards_phone")
os.makedirs(os.environ["PROOS_DATA_DIR"], exist_ok=True)
from proos import proactive as P  # noqa: E402
for _d in ("dev_tv", "dev_atv"):            # register 1022: every run starts with every switch OFF (the default)
    P.set_device_optin(_d, False)
PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1; print("PASS  " + name)
    else:
        FAIL.append(name); print("FAIL  " + name + "  wanted %r got %r" % (want, got))


class Phone:
    def __init__(self):
        self.sent = []

    def _req(self, method, path, data=None):
        if path == "/api/services":
            return [{"domain": "notify", "services": {"mobile_app_dave": {}}}]
        if path.startswith("/api/services/notify/"):
            self.sent.append(data or {})
        return {}

    def entity_registry(self):
        return [{"entity_id": "remote.fr_atv", "device_id": "dev_atv"},
                {"entity_id": "media_player.fr_atv", "device_id": "dev_atv"},
                {"entity_id": "media_player.fr_tv", "device_id": "dev_tv"}]


class W:
    def __init__(self, items=None):
        self.items = items or []

    def report(self):
        return {"items": self.items}


CARDS = []
MISSED = {"id": "hm-1", "kind": "activity_missed", "audience": "home", "severity": "warning",
          "title": "Family Room — Family Room TV never came on", "cause": "Asked for Watch Apple TV at 3:09 pm …",
          "subject": "media_player.fr_tv", "fired": {"activity": "watch_apple_tv"}}
CRIT = {"id": "hm-2", "kind": "core_blind", "audience": "installer", "severity": "critical",
        "title": "ProOS — Room status is not running", "cause": "…", "subject": "sweep"}
WARN = {"id": "hm-3", "kind": "update_pending", "audience": "installer", "severity": "warning",
        "title": "ProOS Core 1.0.805 is available", "cause": "…", "subject": "update.proos_core_update"}
ATV = {"id": "hm-4", "kind": "committed_unavailable", "audience": "installer", "severity": "critical",
       "title": "Family Room — committed device unreachable", "cause": "…", "subject": "media_player.fr_atv"}


def make(watch=None, quiet=False):
    P._quiet = (lambda: quiet)
    ph = Phone()
    pr = P.Proactive(ph, W(watch), enabled=lambda: True, incidents=lambda: list(CARDS))
    pr._state = {}
    pr._save = lambda: None
    return pr, ph


CARDS[:] = [MISSED]
pr, ph = make()
pr.sweep()
check("1 · (1022) by default the household's card does NOT reach the phone — not on the critical list", ph.sent, [])
P.set_device_optin("dev_tv", True)
pr, ph = make()
pr.sweep()
check("1 · with the TV's notifications switch on, the card reaches the phone", [m.get("title") for m in ph.sent], [MISSED["title"]])
check("1 · …in its own words", ph.sent[0].get("message") if ph.sent else None, MISSED["cause"])
CARDS[:] = [CRIT, WARN]
pr, ph = make()
pr.sweep()
check("2 · a critical card reaches the phone; an installer warning does not", [m["title"] for m in ph.sent], [CRIT["title"]])
pr.sweep()
check("3 · the same card is not said again next sweep", len(ph.sent), 1)
CARDS[:] = []
pr.sweep()
check("4 · a cleared card is closed out once", [m["title"] for m in ph.sent][-1:], ["Resolved: " + CRIT["title"]])
pr.sweep()
check("4 · …and only once", len(ph.sent), 2)
P.set_device_optin("dev_atv", True)
CARDS[:] = [ATV]
pr, ph = make(watch=[{"name": "Family Room Apple TV", "entity": "remote.fr_atv", "status": "fault", "guidance": "…"}])
pr.sweep()
check("5 · a card about a device the watcher already faulted is not said twice",
      [m["title"] for m in ph.sent], ["Family Room Apple TV needs attention"])
CARDS[:] = [CRIT]
pr, ph = make(quiet=True)
pr.sweep()
check("6 · quiet hours hold a notice nobody is waiting for", ph.sent, [])
CARDS[:] = [MISSED]
pr, ph = make(quiet=True)
pr.sweep()
check("6 · …but not the answer to a person's own press", [m["title"] for m in ph.sent], [MISSED["title"]])
print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

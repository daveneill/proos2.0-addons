"""A dead switch is one message — register 654 (rig T1d; Claims #7).
Run: python3 tests/a_dead_switch_is_one_message_bench.py

Rig T1: with the Bedroom Switch off, the phone got FOUR messages — the switch's card, and
"Bedroom Apple TV needs attention", "Bedroom Shield needs attention", "Bedroom TV needs
attention", each saying its switch is offline. The switch test's own words: "one critical
card names the gear and the three devices behind it (not three device cards); phone push".
BEHAVIOUR, driven:
 1. a switch card going out → the boxes the watcher says have NO PATH are not pushed too
 2. …the switch card is pushed, once
 3. a box faulted for any other reason in the same pass is still pushed
 4. the watcher can say "no path" a scan BEFORE the switch card exists (rig T1d, second
    run): the box waits for the card and is then covered by it — never said on its own
 4b. if no switch card comes within the hold, the box is said on its own — nothing goes
    unsaid
 5. switch back: one close-out for the switch, none for boxes never announced
 6. …and the watcher's "recovered" lines for those boxes are not said as "X is back" either
    (they came back WITH the switch; a box that recovered from another fault still is)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", "/tmp/proos_bench_one_msg")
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
        return []


class W:
    def __init__(self, items):
        self.items = items

    def report(self):
        return {"items": self.items}


def nopath(name, ent):
    return {"name": name, "entity": ent, "status": "fault", "verdict": "no_path",
            "guidance": "%s has no network path: Bedroom Switch is offline." % name}


GEAR = {"id": "hm-g", "kind": "infra_down", "severity": "critical", "audience": "installer",
        "title": "Network gear offline — Bedroom Switch",
        "cause": "… The controller had 3 wired devices behind it …", "subject": "gear_f4"}
ITEMS = [nopath("Bedroom Apple TV", "remote.br_atv"), nopath("Bedroom Shield", "remote.br_sh"),
         nopath("Bedroom TV", "media_player.br_tv"),
         {"name": "Office", "entity": "media_player.office", "status": "fault", "verdict": "offline",
          "guidance": "Office is off the network."}]
CARDS = [GEAR]
P._quiet = lambda: False
ph = Phone()
pr = P.Proactive(ph, W(ITEMS), enabled=lambda: True, incidents=lambda: list(CARDS))
pr._state = {}
pr._save = lambda: None
pr.sweep()
titles = [m.get("title") for m in ph.sent]
check("1 · no-path boxes are not pushed beside the switch's card",
      [t for t in titles if t and t.startswith("Bedroom")], [])
check("2 · the switch card is pushed, once", titles.count("Network gear offline — Bedroom Switch"), 1)
check("3 · a box faulted for another reason is still pushed", any("Office" in (t or "") for t in titles))

clock = {"t": 1_790_000_000.0}
P._now = lambda: clock["t"]
ph2 = Phone()
LATE = []
pr2 = P.Proactive(ph2, W([nopath("Bedroom TV", "media_player.br_tv")]), enabled=lambda: True,
                  incidents=lambda: list(LATE))
pr2._state = {}
pr2._save = lambda: None
pr2.sweep()                                   # the watcher knows first; no card yet
check("4 · a no-path box is not said before its switch's card exists", ph2.sent, [])
clock["t"] += 60
LATE.append(GEAR)
pr2.sweep()                                   # the card arrives a scan later
check("4 · …and once the card arrives, only the card is said",
      [m.get("title") for m in ph2.sent], ["Network gear offline — Bedroom Switch"])

ph4 = Phone()
pr4 = P.Proactive(ph4, W([nopath("Bedroom TV", "media_player.br_tv")]), enabled=lambda: True,
                  incidents=lambda: [])
pr4._state = {}
pr4._save = lambda: None
pr4.sweep()
clock["t"] += P._NOPATH_HOLD + 1
pr4.sweep()
check("4b · no switch card within the hold → the box is said on its own",
      [m.get("title") for m in ph4.sent], ["Bedroom TV needs attention"])

# 5 · the switch comes back
CARDS.clear()
pr.watcher.items = [dict(i, status="ok", verdict="ok") for i in ITEMS]
before = len(ph.sent)
pr.sweep()
after = [m.get("title") for m in ph.sent[before:]]
check("5 · one close-out for the switch", [t for t in after if "Bedroom Switch" in (t or "")],
      ["Resolved: Network gear offline — Bedroom Switch"])
check("5 · none for the boxes that were never announced",
      [t for t in after if t and t.startswith("Bedroom") ], [])

# 6 · the between-sweeps recoveries of boxes that only ever lost their path
import tempfile, time as _time
from datetime import datetime, timezone
AUD = tempfile.mktemp()
now = _time.time()
P._BOOT = now - 600
iso = lambda t: datetime.fromtimestamp(t, timezone.utc).isoformat()
with open(AUD, "w") as fh:
    fh.write("%s\tremote.br_atv\tfault\tno_path\n" % iso(now - 300))
    fh.write("%s\tremote.br_atv\trecovered\t\n" % iso(now - 20))
    fh.write("%s\tmedia_player.office\tfault\toffline\n" % iso(now - 300))
    fh.write("%s\tmedia_player.office\trecovered\t\n" % iso(now - 20))


class WA(W):
    audit_path = AUD


ph3 = Phone()
items3 = [{"name": "Bedroom Apple TV", "entity": "remote.br_atv", "status": "ok"},
          {"name": "Office", "entity": "media_player.office", "status": "ok"}]
pr3 = P.Proactive(ph3, WA(items3), enabled=lambda: True, incidents=lambda: [])
pr3._state = {}
pr3._save = lambda: None
pr3.sweep()
t3 = [m.get("title") for m in ph3.sent]
check("6 · a box that only lost its path is not said as 'is back'", "Bedroom Apple TV is back" in t3, False)
check("6 · a box that recovered from another fault still is", "Office is back" in t3)
os.remove(AUD)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

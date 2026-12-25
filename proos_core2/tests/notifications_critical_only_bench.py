"""Notifications — critical only by default, phones and iPads only — DRIVEN (register 1022; audit 1013 step 6).
Run: python3 tests/notifications_critical_only_bench.py

Dave, 26 Oct 2026: 16:03 "notifications should only be critical notifications by default and other can be enabled or
disabled maybe a device can be enabled or disabled from notifications disabled by default"; 16:06 the critical list
("start with those": the security system, smoke / CO / water-leak, locks, the box itself down, the network core down,
backup or storage failure) and "no wall displays"; 19:20 phones and iPads; the switch on the device's page in Pro.

THROUGH THE REAL MESSENGER (proactive.Proactive.sweep) with a stand-in platform:
 1. a lock, a smoke sensor, a water-leak sensor and the alarm panel going offline reach the phone
 2. an Apple TV and a Sonos going offline do NOT (not critical, switch off by default)
 3. switching the Sonos's notifications on sends it; switching it off again silences it
 4. cards: the box's own job stopped, network gear offline, no current backup, low free space and the sweep's
    Backups card reach the phone; a failing integration, a household "TV never came on" card and a card merely
    marked severity critical about an Apple TV do not
 5. a device that may not notify is never "back" on a phone either (between-sweep recoveries)
 6. recipients: only the ProOS iPhone/iPad apps' services get the alert — never the wall display or an emulator;
    no recipient list (not injected / unreadable) behaves as before
 7. the REAL server _alert_recipients reads the platform's store: ProOS app registrations in, Android app out
"""
import json
import os
import sys
import tempfile

_DATA = tempfile.mkdtemp(prefix="proos_notify_")
os.environ["PROOS_DATA_DIR"] = _DATA
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import proactive as P                                 # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


REG = [
    {"entity_id": "lock.front_door", "device_id": "d_lock"},
    {"entity_id": "binary_sensor.hall_smoke", "device_id": "d_smoke", "original_device_class": "smoke"},
    {"entity_id": "binary_sensor.laundry_leak", "device_id": "d_leak", "device_class": "moisture"},
    {"entity_id": "alarm_control_panel.house", "device_id": "d_alarm"},
    {"entity_id": "remote.fr_atv", "device_id": "d_atv"},
    {"entity_id": "media_player.office_sonos", "device_id": "d_sonos"},
    {"entity_id": "binary_sensor.office_motion", "device_id": "d_motion", "original_device_class": "motion"},
]
SERVICES = ["mobile_app_iphone", "mobile_app_ipad", "mobile_app_unifi_display_for_arm64", "mobile_app_sdk_gphone64_arm64"]


class Box:
    def __init__(self):
        self.sent = []

    def _req(self, method, path, data=None):
        if path == "/api/services":
            return [{"domain": "notify", "services": {s: {} for s in SERVICES}}]
        if path.startswith("/api/services/notify/"):
            self.sent.append((path.rsplit("/", 1)[1], (data or {}).get("title")))
        return []

    def entity_registry(self):
        return REG


class W:
    def __init__(self, items):
        self.items, self.audit_path = items, None

    def report(self):
        return {"items": self.items}


def fault(eid, name, kind="device"):
    return {"entity": eid, "name": name, "status": "fault", "kind": kind, "guidance": "g"}


P._quiet = lambda: False
P.RECIPIENTS_FN = lambda: {"mobile_app_iphone", "mobile_app_ipad"}


def run(items, cards=()):
    box = Box()
    pr = P.Proactive(box, W(items), incidents=lambda: list(cards))
    pr._state, pr._save = {}, (lambda: None)
    pr.sweep()
    return box, sorted({t for _s, t in box.sent})


ITEMS = [fault("lock.front_door", "Front Door Lock"), fault("binary_sensor.hall_smoke", "Hall Smoke"),
         fault("binary_sensor.laundry_leak", "Laundry Leak"), fault("alarm_control_panel.house", "House Alarm", "security"),
         fault("remote.fr_atv", "Family Room Apple TV", "media"), fault("media_player.office_sonos", "Office Sonos", "audio"),
         fault("binary_sensor.office_motion", "Office Motion")]
box, titles = run(ITEMS)
for n in ("Front Door Lock", "Hall Smoke", "Laundry Leak", "House Alarm"):
    check("1 · %s offline reaches the phone (critical)" % n, "%s needs attention" % n in titles)
for n in ("Family Room Apple TV", "Office Sonos", "Office Motion"):
    check("2 · %s offline does NOT reach the phone (not critical, switch off)" % n, "%s needs attention" % n in titles, False)

P.set_device_optin("d_sonos", True)
_b, titles = run(ITEMS)
check("3 · the Sonos's notifications switched ON -> it reaches the phone", "Office Sonos needs attention" in titles)
P.set_device_optin("d_sonos", False)
_b, titles = run(ITEMS)
check("3 · …switched OFF again -> silent", "Office Sonos needs attention" in titles, False)

CARDS = [
    {"id": "c1", "kind": "core_blind", "severity": "critical", "audience": "installer", "title": "ProOS — Room status is not running", "subject": "sweep"},
    {"id": "c2", "kind": "infra_down", "severity": "critical", "audience": "installer", "title": "Network gear offline — USW 24", "subject": "gear_aa"},
    {"id": "c3", "kind": "platform_box", "severity": "warning", "audience": "installer", "title": "No Current Backup", "subject": "supervisor:no_current_backup"},
    {"id": "c4", "kind": "platform_box", "severity": "warning", "audience": "installer", "title": "Low Free Space", "subject": "supervisor:free_space"},
    {"id": "c5", "kind": "sweep", "severity": "warning", "audience": "installer", "title": "Sweep — Backups", "subject": "sweep:8:Backups"},
    {"id": "c6", "kind": "platform_integration", "severity": "warning", "audience": "installer", "title": "Bec's Lamp — Not Connecting", "subject": "entry:e1"},
    {"id": "c7", "kind": "activity_missed", "severity": "warning", "audience": "home", "title": "Family Room TV never came on", "subject": "media_player.fr_tv"},
    {"id": "c8", "kind": "committed_unavailable", "severity": "critical", "audience": "installer", "title": "Family Room — Apple TV unreachable", "subject": "remote.fr_atv"},
]
_b, titles = run([], CARDS)
for t in ("ProOS — Room status is not running", "Network gear offline — USW 24", "No Current Backup", "Low Free Space", "Sweep — Backups"):
    check("4 · card '%s' reaches the phone (critical)" % t, t in titles)
for t in ("Bec's Lamp — Not Connecting", "Family Room TV never came on", "Family Room — Apple TV unreachable"):
    check("4 · card '%s' does NOT (not on the list; 'severity critical' alone no longer counts)" % t, t in titles, False)

# 5 · between-sweep recoveries
AUD = os.path.join(_DATA, "audit.log")
with open(AUD, "w", encoding="utf-8") as fh:
    for ent in ("remote.fr_atv", "lock.front_door"):
        fh.write("2099-01-01T00:00:00Z\t%s\tfault\toffline\n2099-01-01T00:00:30Z\t%s\trecovered\t\n" % (ent, ent))
w = W([{"entity": "remote.fr_atv", "name": "Family Room Apple TV", "status": "ok"},
       {"entity": "lock.front_door", "name": "Front Door Lock", "status": "ok"}])
w.audit_path = AUD
box = Box()
pr = P.Proactive(box, w, incidents=lambda: [])
pr._state, pr._save = {"_audit_at": 1.0}, (lambda: None)
pr.sweep()
said = [t for _s, t in box.sent]
check("5 · a lock that came back between sweeps is said once", "Front Door Lock is back" in said)
check("5 · an Apple TV that came back is NOT said (it may not notify)", "Family Room Apple TV is back" in said, False)

# 6 · recipients
box, _t = run([fault("lock.front_door", "Front Door Lock")])
check("6 · only the ProOS iPhone/iPad services receive the alert", sorted({s for s, _ in box.sent}), ["mobile_app_ipad", "mobile_app_iphone"])
check("6 · …never the wall display or an emulator",
      any(s in ("mobile_app_unifi_display_for_arm64", "mobile_app_sdk_gphone64_arm64") for s, _ in box.sent), False)
P.RECIPIENTS_FN = None
box, _t = run([fault("lock.front_door", "Front Door Lock")])
check("6 · no recipient list injected -> every registered device, as before", len({s for s, _ in box.sent}), 4)
P.RECIPIENTS_FN = lambda: (_ for _ in ()).throw(RuntimeError("store unreadable"))
box, _t = run([fault("lock.front_door", "Front Door Lock")])
check("6 · an unreadable list never silences a critical alert (behaves as before)", len({s for s, _ in box.sent}), 4)

# 7 · the real server _alert_recipients over a stand-in platform store
SRV = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()


def lift(name):
    i = SRV.index("def %s(" % name)
    j = SRV.index("\n\n\n", i)
    return SRV[i:j]


store = os.path.join(_DATA, "core.config_entries")
with open(store, "w", encoding="utf-8") as fh:
    json.dump({"data": {"entries": [
        {"domain": "mobile_app", "data": {"app_id": "au.com.protechsystems.ProOS", "device_name": "iPhone"}},
        {"domain": "mobile_app", "data": {"app_id": "au.com.protechsystems.ProOSPro", "device_name": "iPad"}},
        {"domain": "mobile_app", "data": {"app_id": "io.homeassistant.companion.android", "device_name": "unifi_display for arm64"}},
        {"domain": "hue", "data": {}}]}}, fh)
import re as _re                                                    # noqa: E402
ns = {"json": json, "re": _re, "_HA_STORAGE_ENTRIES": store, "_PUSH_APP_PREFIX": "au.com.protechsystems.ProOS"}
exec(lift("_slug_ha"), ns)  # noqa: S102
exec(lift("_alert_recipients"), ns)  # noqa: S102
check("7 · the real _alert_recipients: the ProOS iPhone and iPad apps in, the Android wall display out",
      ns["_alert_recipients"](), {"mobile_app_iphone", "mobile_app_ipad"})
ns["_HA_STORAGE_ENTRIES"] = os.path.join(_DATA, "missing")
check("7 · store unreadable -> None (the messenger then behaves as before)", ns["_alert_recipients"](), None)

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

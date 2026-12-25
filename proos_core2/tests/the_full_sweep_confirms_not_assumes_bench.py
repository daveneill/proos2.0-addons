"""The Full Assist Sweep confirms, never assumes — Dave's ruling R1, register 663.
Run: python3 tests/the_full_sweep_confirms_not_assumes_bench.py

The sweep's contents are docs/ProOS_Full_Assist_Sweep_2026-10-02.md. Every check ends in
confirmed / problem / unknown, with evidence. BEHAVIOUR, driven with fake readers:
 1. a healthy house: every check confirms, each line carries its reading's time
 2. "could not confirm" is never counted as okay — a device with no witness, a dead
    witness, no controller, an unreadable reader: each is UNKNOWN with its reason
 3. a TV the network has not seen for more than the sweep's day is a PROBLEM card; one that
    was on the network within the day (now resting) is confirmed
 4. an integration in use that is not loaded is a problem card quoting the platform's state;
    an ignored discovery is not checked
 5. problems already on Health are referenced, not carded twice
 6. backups: off → problem; last one older than the box's own schedule → problem
 7. a reader that raises makes only its own check unknown — the sweep still finishes
 8. the daily schedule: "ran today" is read from the saved report, so a restart does not
    run a second sweep; before the time it is not due
 9. the sweep's cards appear in Health and clear when a later sweep reads them right
10. check 4 — the integration's own words: quoted verbatim, attached to the device whose
    address they name; an error is a card, a warning a line; a Pair button ONLY for an
    integration whose pairing Pro can run; nothing from other integrations; words from before
    a successful repair are history; an integration that said nothing in a day is confirmed
"""
import os
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_sweep_")
from proos import sweep as SW  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


NOW = time.mktime((2026, 10, 3, 7, 0, 30, 0, 0, -1))
iso = SW._iso


class R:
    def __init__(self, **over):
        self.o = over

    def _(self, k, default):
        v = self.o.get(k, default)
        if isinstance(v, Exception):
            raise v
        return v

    def vitals(self):
        return self._("vitals", {"sweep": {"label": "Room status", "ok": True, "overdue": False, "age_s": 2, "last_ok": NOW}})

    def self_update(self):
        return self._("upd", {"installed_version": "1.0.822", "latest_version": "1.0.822", "last_changed": iso(NOW)})

    def phones(self):
        return self._("phones", ["mobile_app_dave"])

    # PLAN B1 (3 Oct 2026): a phone is confirmed by the last real outcome of an alert to
    # it, not by its notify service existing — the healthy house has one delivered alert
    def push_status(self):
        return self._("push", {"Dave": {"ok": True, "words": "delivered to Apple", "at": NOW - 600}})

    def phone_names(self):
        return self._("phone_names", {"mobile_app_dave": "Dave"})

    def config_entries(self):
        return self._("entries", [{"entry_id": "ce_tv", "domain": "samsungtv_smart", "title": "Family Room TV", "state": "loaded"},
                                  {"entry_id": "ce_atv", "domain": "apple_tv", "title": "Family Room Apple TV", "state": "loaded"},
                                  {"entry_id": "ce_ign", "domain": "samsungtv", "title": "Samsung TV (native)",
                                   "state": "not_loaded", "source": "ignore"}])

    # FIXTURE 17 Dec 2026, register 1999: the sweep now reads the platform's room, so the sample house's devices are in it.
    def registries(self):
        return ([{"entry_id": "ce_tv", "data": {"host": "192.168.8.160"}}], [{"id": "d_tv", "config_entries": ["ce_tv", "ce_ign"], "area_id": "family_room"}, {"id": "d_atv", "config_entries": ["ce_atv"], "area_id": "family_room"}],
                [{"entity_id": "media_player.fr_tv", "device_id": "d_tv"},
                 {"entity_id": "media_player.fr_atv", "device_id": "d_atv"},
                 {"entity_id": "remote.fr_atv", "device_id": "d_atv"}])

    def project(self):
        return {"areas": {"family_room": {"committed": True, "name": "Family Room", "area_id": "family_room",
                                          "display": "media_player.fr_tv", "sources": ["media_player.fr_atv"]}}}

    def watchers(self):
        return self._("watch", {"items": [
            {"entity": "media_player.fr_tv", "name": "Family Room TV", "status": "standby", "witness_sensor": "device_tracker.tv"},
            {"entity": "remote.fr_atv", "name": "Family Room Apple TV", "status": "ok", "witness_sensor": "device_tracker.atv"}]})

    def states(self):
        return self._("states", {"device_tracker.tv": {"state": "home", "last_changed": iso(NOW - 600)},
                                 "device_tracker.atv": {"state": "home", "last_changed": iso(NOW - 900)}})

    def incidents(self):
        return self._("incs", [])

    def gear(self):
        return self._("gear", {"aa": {"name": "Rack Switch", "online": True}})

    def activities(self, room):
        return self._("acts", [{"label": "Watch Apple TV", "entity_id": "script.x"}, {"label": "TV Off", "entity_id": "script.y"}])

    def backups(self):
        t = getattr(self, "t", NOW)
        return self._("bk", {"enabled": True, "last_completed": iso(t - 3 * 3600), "next": iso(t + 21 * 3600)})

    def system_log(self):
        return self._("log", [])

    def savant(self):
        return self._("sav", {"enabled": False})


_run = SW.run


def _go(r, now=None, **k):
    r.t = now or NOW
    return _run(r, now=now, **k)


SW.run = _go


def by(rep, check):
    return [i for i in rep["items"] if i["check"] == check]


def answers(rep):
    return {i["answer"] for i in rep["items"]}


# 1 · healthy
rep = SW.run(R(), now=NOW)
check("1 · a healthy house: every line confirms", answers(rep), {"confirmed"})
check("1 · …and every confirmed line carries when its reading was true",
      all(i["evidence_at"] for i in rep["items"]), True)
# 5 Oct 2026 (Dave: the sweep lists what it checked; the alarm list is the one count of
# problems) — the headline still counts all three answers, problems as "on Health"
check("1 · the headline counts all three", rep["headline"].endswith("0 could not be confirmed · 0 on Health")
      and rep["headline"].startswith("%d checked" % len(rep["items"])))

# 1c · B1: per phone, from the last real outcome
r1 = SW.run(R(push={"Dave": {"ok": False, "words": "no Apple push key is loaded in ProOS Core", "at": NOW - 60}}), now=NOW)
p1 = [i for i in r1["items"] if i["check"] == "1c"]
check("1c · a phone whose last alert died is a PROBLEM, with the reason, as a card",
      [(i["answer"], "no Apple push key" in i["words"], i["card"]) for i in p1], [("problem", True, True)])
r2 = SW.run(R(push={}), now=NOW)
p2 = [i for i in r2["items"] if i["check"] == "1c"]
check("1c · a phone with no record of any alert is COULD NOT CONFIRM — never counted as okay",
      [i["answer"] for i in p2], ["unknown"])
check("1c · …and says how to find out (send a test)", "Send a test" in p2[0]["words"])
check("4 · an ignored discovery is not checked", sorted(i["subject"] for i in by(rep, "2")), ["Family Room Apple TV", "Family Room TV"])

# 2 · unknowns
rep = SW.run(R(watch={"items": [{"entity": "media_player.fr_tv", "name": "Family Room TV", "status": "ok"}]},
               gear=None), now=NOW + 60)
d = by(rep, "3")
check("2 · a device with no witness is UNKNOWN, with why", [(i["answer"], "no network witness" in i["words"]) for i in d if "TV" in i["subject"] and "Apple" not in i["subject"]], [("unknown", True)])
check("2 · no controller is UNKNOWN, never okay", [i["answer"] for i in by(rep, "6")], ["unknown"])
check("2 · unknowns are counted, not hidden", rep["counts"]["unknown"] >= 2)
rep = SW.run(R(states={"device_tracker.tv": {"state": "unavailable", "last_changed": iso(NOW)},
                       "device_tracker.atv": {"state": "home", "last_changed": iso(NOW)}}), now=NOW + 120)
check("2 · a witness that is itself not answering is UNKNOWN", [i["answer"] for i in by(rep, "3") if "Family Room TV" in i["subject"]], ["unknown"])

# 3 · not seen since the last sweep. NOTE 1087: this fake TV carries no kind and no state, so the 9 Aug ruling (a display
# reporting off/standby leaves the network in standby — resting) does not apply to it; that case is pinned in
# the_sweep_lets_a_resting_tv_rest_bench.py.
t3 = NOW + 86400
rep = SW.run(R(states={"device_tracker.tv": {"state": "not_home", "last_changed": iso(t3 - SW.PERIOD_S - 60)},
                       "device_tracker.atv": {"state": "not_home", "last_changed": iso(t3 - SW.PERIOD_S + 60)}}), now=t3)
tv = [i for i in by(rep, "3") if i["subject"].startswith("Family Room TV")][0]
atv = [i for i in by(rep, "3") if "Apple" in i["subject"]][0]
check("3 · not seen for more than a day → a problem card", (tv["answer"], tv["card"]), ("problem", True))
check("3 · …saying since when, from the witness's own time", "has not seen it since" in tv["words"])
check("3 · seen within the day (resting now) → confirmed", atv["answer"], "confirmed")

# 4 · integration not loaded
rep = SW.run(R(entries=[{"entry_id": "ce_tv", "domain": "samsungtv_smart", "title": "Family Room TV",
                         "state": "setup_retry", "reason": "Connection refused"},
                        {"entry_id": "ce_atv", "domain": "apple_tv", "title": "Family Room Apple TV", "state": "loaded"}]),
             now=NOW + 86400 * 2)
bad = [i for i in by(rep, "2") if i["answer"] == "problem"]
check("4 · an integration in use that is not loaded is a problem card", [(i["subject"], i["card"]) for i in bad], [("Family Room TV", True)])
check("4 · …quoting the platform's own state and reason", "'setup_retry' (Connection refused)" in bad[0]["words"])

# 5 · already on Health → referenced
rep = SW.run(R(watch={"items": [{"entity": "media_player.fr_tv", "name": "Family Room TV", "status": "fault",
                                 "guidance": "offline", "witness_sensor": "device_tracker.tv"}]},
               gear={"aa": {"name": "Rack Switch", "online": False}}), now=NOW + 86400 * 3)
refs = [i for i in rep["items"] if i["answer"] == "problem"]
check("5 · problems already on Health are referenced, never carded twice", [i["card"] for i in refs], [False, False])

# 6 · backups
rep = SW.run(R(bk={"enabled": False}), now=NOW + 86400 * 4)
check("6 · automatic backups off → problem card", [(i["answer"], i["card"]) for i in by(rep, "8")], [("problem", True)])
rep = SW.run(R(bk={"enabled": True, "last_completed": iso(NOW - 5 * 86400), "next": iso(NOW + 3600)}), now=NOW + 86400 * 5)
check("6 · last backup older than the box's schedule → problem", by(rep, "8")[0]["answer"], "problem")

# 7 · a reader that raises
rep = SW.run(R(entries=RuntimeError("socket closed")), now=NOW + 86400 * 6)
check("7 · a reader that raises makes its check unknown, with the reason",
      [(i["answer"], "socket closed" in i["words"]) for i in by(rep, "2")], [("unknown", True)])
check("7 · …and the sweep still finished", rep["state"], "done")

# 8 · schedule
SW.save_cfg({"time": "07:00"})
# TEN CALENDAR DAYS, NOT TEN DAYS OF SECONDS (5 Oct 2026). NOW + 86400*10 crossed the
# 4 Oct daylight-saving change, landing at 08:00:30 local on a Melbourne machine, so
# "an hour before" was already past 07:00 and the gate closed on Dave's own clock. The
# assertion is unchanged; the day is built as a local time, as sweep.due() reads it.
day = time.mktime((2026, 10, 13, 7, 0, 30, 0, 0, -1))
before = day - 3600
check("8 · before the time it is not due", SW.due(before), False)
check("8 · after the time, with no sweep today, it is due", SW.due(day), True)
SW.run(R(), now=day + 5)
check("8 · after today's sweep (as after a Core restart) it is not due again", SW.due(day + 600), False)

# 9 · cards in Health, cleared by a good sweep
SW.run(R(phones=[]), now=day + 700)
cs = SW.cards(now=day + 800)
check("9 · the sweep's find is a Health card", [c["title"] for c in cs], ["Sweep — Alerts to phones"])
check("9 · …with a stable id (same thing, same card)", SW.cards()[0]["id"] == cs[0]["id"])
SW.run(R(), now=day + 900)
check("9 · a later sweep that reads it right clears it", SW.cards(), [])

# 10 · the integration's own words
t10 = NOW + 86400 * 20
LOG = [{"name": "custom_components.samsungtv_smart.media_player", "level": "ERROR",
        "message": ["[192.168.8.160] Error connecting: token refused"], "timestamp": t10 - 600, "count": 3},
       {"name": "custom_components.samsungtv_smart.switch", "level": "WARNING",
        "message": ["[192.168.8.160] Cannot activate Art Mode on Family Room TV: TV is not reachable"], "timestamp": t10 - 900, "count": 4},
       {"name": "custom_components.samsungtv_smart.switch", "level": "ERROR",
        "message": ["old error"], "timestamp": t10 - 2 * 86400, "count": 1},
       {"name": "homeassistant.components.media_player", "level": "WARNING",
        "message": ["Updating samsungtv_smart media_player took longer than the scheduled update interval"],
        "timestamp": t10 - 60, "count": 64}]
rep = SW.run(R(log=LOG), now=t10)
w = by(rep, "4")
tv = [i for i in w if i["subject"] == "Family Room TV"]
check("10 · the error is quoted verbatim, with count and when", any("token refused' — 3 times" in i["words"] for i in tv))
check("10 · …and is a card with a Pair button (Pro can run that pairing)",
      [(i["card"], [a["kind"] for a in i["actions"]]) for i in tv if "token" in i["words"]], [(True, ["pair"])])
check("10 · a warning is a line, not a card", [i["card"] for i in tv if "Art Mode" in i["words"]], [False])
check("10 · a word from more than a day ago is not today's", any("old error" in i["words"] for i in w), False)
check("10 · the platform's own media_player logger is not the integration's word", any("scheduled update" in i["words"] for i in w), False)
check("10 · an integration that said nothing is confirmed", [i["answer"] for i in w if i["subject"] == "Family Room Apple TV"], ["confirmed"])
cs = [c for c in SW.cards(now=t10) if c["subject"].startswith("sweep:4")]
# RE-PINNED 21 Oct 2026 (969t), cause recorded: this pinned the card's actions as exactly ["pair"]. Every sweep card
# now also carries Check Again (Dave: an incident must never stand with no way to fix it). The rule survives: the
# card carries the Pair action to Health, first, and Check Again after it.
check("10 · the card carries the Pair action to Health (then Check Again)", [a["kind"] for c in cs for a in c["actions"]], ["pair", "sweep_recheck"])
SW.mark_acted("ce_tv", now=t10 + 30)
rep = SW.run(R(log=LOG), now=t10 + 60)
check("10 · after a successful Pair the old words are history — confirmed",
      [i["answer"] for i in by(rep, "4") if i["subject"] == "Family Room TV"], ["confirmed"])
ATV_LOG = [{"name": "homeassistant.components.apple_tv", "level": "ERROR", "message": ["Failed to connect"],
            "timestamp": t10 + 100, "count": 2}]
rep = SW.run(R(log=ATV_LOG, entries=[{"entry_id": "ce_tv", "domain": "apple_tv", "title": "Family Room TV", "state": "loaded"},
                               {"entry_id": "ce_atv", "domain": "apple_tv", "title": "Family Room Apple TV", "state": "loaded"}]),
             now=t10 + 120)
errs = [i for i in by(rep, "4") if "Failed to connect" in i["words"]]
check("10 · an error from an integration Pro cannot pair is still a card…", bool(errs) and all(i["card"] for i in errs))
check("10 · …with NO Pair button (no button that does nothing)", [a for i in errs for a in i["actions"]], [])

# D1 · the integration's own "re-pair required" at WARNING is a card with the Pair button
td = t10 + 3600   # after the acted mark above
_wl = [{"name": "custom_components.samsungtv_smart.media_player", "level": "WARNING", "timestamp": td - 300, "count": 10,
        "message": ["[192.168.8.160] IP Control art-mode read for 192.168.8.160: token rejected (code -32700): Parse error — re-pair required — re-pair via the integration options"]}]
rd = SW.run(R(log=_wl), now=td)
d1 = [i for i in rd["items"] if i["check"] == "4" and i["answer"] == "problem"]
check("D1 · a pairable integration asking for a re-pair at WARNING is a card", [i["card"] for i in d1], [True])
check("D1 · …with the Pair button", [a.get("kind") for i in d1 for a in (i.get("actions") or [])], ["pair"])
_wl2 = [{"name": "custom_components.samsungtv_smart.media_player", "level": "WARNING", "timestamp": td - 300, "count": 2,
         "message": ["[192.168.8.160] Cannot activate Art Mode: TV is not reachable"]}]
rd2 = SW.run(R(log=_wl2), now=td)
check("D1 · an ordinary warning stays a report line (no card, no button)",
      [(i["card"], i.get("actions") or []) for i in rd2["items"] if i["check"] == "4" and i["answer"] == "problem"], [(False, [])])

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

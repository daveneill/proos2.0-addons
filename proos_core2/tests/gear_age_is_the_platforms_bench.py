"""
The gear card's age is the platform's own record, and an integration reload never clears or restarts it.
run: python3 tests/gear_age_is_the_platforms_bench.py

REGISTER 926 item 4 (Dave, 17 Oct 2026: "any incident reported needs to be actual and not virtual"). Read on the box:
the card said "US 24 PoE 250W … has been offline to the network controller for 31 minutes" (later "97 minutes"). The
tracker's own recorder history: home until 12 Oct 18:01:24, not_home from 13 Oct 16:16:14, and since then only one-to-two-
second "unavailable" blips each time the UniFi integration reloaded (13:05:45, 13:11:26 today …). Each blip read
"unknown", the check skipped it, the sweep cleared the card, and it reopened with a fresh age — re-alerting the phones.
DRIVEN: healthmon.gear_down_since on those rows, then healthmon._infra_check with the controller's reading and that
history, through a reload blip and a recovery. Fails on 1.0.973 (no gear_down_since; the blip clears the card).
"""
import os
import sys
import tempfile
import time
from datetime import datetime

os.environ["TZ"] = "Australia/Melbourne"
time.tzset()
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_gage_")
from proos import netmap as _nm                                  # noqa: E402
_nm.load_registries = lambda *a, **k: ([], [], [])
from proos import healthmon as hm                                # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


def ts(iso):
    return datetime.fromisoformat(iso).timestamp()


# the box's own rows for device_tracker.us_24_poe_250w (recorder, read 17 Oct 2026), oldest first — abridged only in
# the run of identical unavailable/not_home blips, every state change kept in order
BOX = [("2026-10-07T15:25:33+11:00", "unavailable"), ("2026-10-07T15:25:33.906277+11:00", "home"),
       ("2026-10-11T02:52:18+11:00", "unavailable"), ("2026-10-11T02:52:20+11:00", "home"),
       ("2026-10-12T17:12:24+11:00", "unavailable"), ("2026-10-12T18:01:10+11:00", "home"),
       ("2026-10-12T18:01:23+11:00", "unavailable"), ("2026-10-12T18:01:24+11:00", "home"),
       ("2026-10-13T16:16:14+11:00", "not_home"),
       ("2026-10-13T16:48:12+11:00", "unavailable"), ("2026-10-13T16:48:14+11:00", "not_home"),
       ("2026-10-16T22:16:23+11:00", "unavailable"), ("2026-10-16T22:16:24+11:00", "not_home"),
       ("2026-10-17T13:05:45+11:00", "unavailable"), ("2026-10-17T13:05:46+11:00", "not_home"),
       ("2026-10-17T13:11:26+11:00", "unavailable"), ("2026-10-17T13:11:27+11:00", "not_home")]
ROWS = [(ts(t), s) for t, s in BOX]
DROP = ts("2026-10-13T16:16:14+11:00")

r = hm.gear_down_since(ROWS)
check("the box's history → offline since 13 Oct 16:16:14 (first not_home after the last home)", r == ("since", DROP))
check("the reload blips (unavailable) say nothing either way", hm.gear_down_since(ROWS[:9]) == ("since", DROP))
check("never home in the kept history → 'at least since' the oldest row",
      hm.gear_down_since([(100.0, "unavailable"), (200.0, "not_home"), (300.0, "not_home")]) == ("before", 200.0))
check("newest reading home → online", hm.gear_down_since(ROWS[:8]) == ("online", None))
check("nothing read → nothing claimed", hm.gear_down_since([]) is None and hm.gear_down_since(None) is None)


class _T:
    now = ts("2026-10-17T13:20:00+11:00")

    @staticmethod
    def time():
        return _T.now


hm.time = _T
hm.STATE_PATH = os.path.join(tempfile.mkdtemp(prefix="proos_gage2_"), "st.json")
MAC, ENT = "74:83:c2:0c:0d:65", "device_tracker.us_24_poe_250w"
asked = []
hm.GEAR_HISTORY_FN = lambda e: (asked.append(e), ROWS)[1]


def scan(online, full=True):
    hm.GEAR_FN = lambda: {MAC: {"name": "US 24 PoE 250W", "online": online, "entity": ENT}}
    seen = set()
    hm._infra_check(_T.now, {}, seen, full=full)
    hm._sweep_clears(seen)
    return [i for i in hm.incidents() if i["kind"] == "infra_down"]


cards = scan(False)
c = cards[0]["cause"] if cards else ""
check("the card says when, from the platform: 'since 4:16 pm Tue 13 Oct'", "since 4:16 pm Tue 13 Oct" in c)
check("…and how long: '3 days, 21 hours'", "3 days, 21 hours" in c)
check("…and says where the time came from", "from the platform's own history" in c)
check("…and gives the fix for gear that has been taken out", "delete it in the UniFi controller" in c)
check("…with no minutes counter of Core's own", "minutes" not in c)
first_id, first_since = cards[0]["id"], cards[0].get("since")

_T.now += 5
check("the integration reloads (tracker unavailable → online UNKNOWN): the card STAYS",
      [i["id"] for i in scan(None, full=False)] == [first_id])
check("…its opening time is untouched (no re-open, no fresh age, no new phone alert)",
      [i.get("since") for i in hm.incidents() if i["kind"] == "infra_down"] == [first_since])
check("…and the gear stays on the watcher's down list while nothing says otherwise", hm.gear_down() == ["US 24 PoE 250W"])
_T.now += 1
cards = scan(False, full=False)
check("back to not_home: the same card, the same history-read age", [i["id"] for i in cards] == [first_id]
      and "since 4:16 pm Tue 13 Oct" in cards[0]["cause"])
check("the recorder was asked once for the whole run, not every sweep", asked == [ENT])

check("the controller says ONLINE: the card clears", scan(True) == [] and hm.gear_down() == [])

# a fresh drop keeps the 16 Aug wording, timed from the history
hm._gear_since.clear()
NOW = _T.now
hm.GEAR_HISTORY_FN = lambda e: [(NOW - 600, "home"), (NOW - 5, "not_home")]
c = (scan(False) or [{}])[0].get("cause", "")
check("a drop seconds ago: 'just went offline' with the reboot note (Dave's 16 Aug wording kept)",
      "just went offline" in c and "reboot" in c)
scan(True)

# history that can't be read: no number of Core's own
hm._gear_since.clear()
hm.GEAR_HISTORY_FN = lambda e: None
c = (scan(False) or [{}])[0].get("cause", "")
check("history unreadable: the card says it could not read how long — never a number of its own",
      "could not be read from the platform's history" in c and "minute" not in c)

src = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
check("the server gives the gear check the platform's recorder", "_healthmon_mod.GEAR_HISTORY_FN = _gear_history" in src)
# 926g (seen on the box after 1.0.974): the platform's history answers one day from the start unless an end is given —
# 30 days back with no end returned [] and the card said "could not be read". The request must carry end_time=now.
_g = src[src.index("def _gear_history("):src.index("def _network_integration_present(")]
check("…asking for the whole window up to now (end_time), not the platform's default one day",
      "&end_time=%s" in _g and "quote(_now.isoformat())" in _g)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

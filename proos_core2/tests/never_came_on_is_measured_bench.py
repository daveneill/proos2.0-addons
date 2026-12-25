"""
"Never came on" is raised only when the display's own history shows it never came on.
run: python3 tests/never_came_on_is_measured_bench.py

REGISTER 926 item 2 (Dave, 17 Oct 2026: "I am all for incidents being reported but not when they are fake … any incident
reported needs to be actual and not virtual"). Read on the box: Bedroom TV on from 12:47:34; Watch Apple TV fired 12:52:31;
the TV switched off outside ProOS at 12:52:55 → Health raised "Bedroom — Bedroom TV never came on" and held it. The box's
own recorder, asked from 12:52:30: [("2026-10-17T01:52:30+00:00", "on"), ("2026-10-17T01:52:55.782791+00:00", "off")].
DRIVEN: cmdstate.decide_cmd (the room machine, unchanged) with a fresh memory as after a Core restart, then
cmdstate.confirm_miss with those recorder rows and with a real miss's rows.
Fails on 1.0.971: confirm_miss does not exist; the published miss is decide_cmd's alone.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp()
from proos import cmdstate                                # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


FIRED = 1792201951.0                                      # 12:52:31 +11:00 (Watch Apple TV, the box's last_triggered)
NOW = FIRED + 1800
snap = {"script.proos_bedroom_watch_apple_tv": {"state": "off", "attributes": {"last_triggered": FIRED}}}
cmds = [("watch_apple_tv", "script.proos_bedroom_watch_apple_tv", "Watch Apple TV"),
        ("tv_off", "script.proos_bedroom_tv_off", "TV Off")]

# the room as Core sees it after a restart: dark, no memory of the on-session
cs = cmdstate.decide_cmd("bedroom", snap, cmds, False, {}, now=NOW)
check("decide_cmd (unchanged) still proposes a miss for a dark room with no memory", bool(cs.get("missed")))

BOX = [("2026-10-17T01:52:30+00:00", "on"), ("2026-10-17T01:52:55.782791+00:00", "off")]   # read on the box
calls = []


def reader(rows):
    def _r(fired):
        calls.append(fired)
        return rows
    return _r


mem = {}
check("the box's real 12:52 history (on when asked, off 24 s later) → NO card",
      cmdstate.confirm_miss(cs["missed"], mem, reader(BOX)) is None)
check("…the recorder was asked from the fire", calls == [FIRED])
cmdstate.confirm_miss(cs["missed"], mem, reader(BOX))
check("…and only once per command (the answer is kept for that fire)", calls == [FIRED])

# a display that really never came on
miss = {"key": "watch_apple_tv", "label": "Watch Apple TV", "fired_at": FIRED}
check("a display that stayed off from the fire → the card stands",
      cmdstate.confirm_miss(miss, {}, reader([("t0", "off")])) == miss)
check("unavailable → off after the fire, never on → the card stands",
      cmdstate.confirm_miss(miss, {}, reader([("t0", "unavailable"), ("t1", "off")])) == miss)
check("standby the whole time (no power reported) → the card stands",
      cmdstate.confirm_miss(miss, {}, reader([("t0", "standby")])) == miss)
check("off when asked, came on 20 s later, off again → NO card (it came on)",
      cmdstate.confirm_miss(miss, {}, reader([("t0", "off"), ("t1", "on"), ("t2", "off")])) is None)
check("playing counts as power, as in the room's own verdict",
      cmdstate.confirm_miss(miss, {}, reader([("t0", "playing"), ("t1", "off")])) is None)

# nothing could be read: nothing is claimed — and it is asked again next sweep
mem2, calls[:] = {}, []
check("recorder unreadable (None) → no card (an unmeasured fault is not raised)",
      cmdstate.confirm_miss(miss, mem2, reader(None)) is None)
check("…and nothing is remembered, so the next sweep asks again", "miss_read" not in mem2)
check("a reader that throws → no card, no crash", cmdstate.confirm_miss(miss, {}, lambda f: 1 / 0) is None)
check("no miss proposed → nothing asked", cmdstate.confirm_miss(None, {}, reader(BOX)) is None)

# a newer command is a new question
mem3 = {}
cmdstate.confirm_miss(miss, mem3, reader(BOX))
newer = dict(miss, fired_at=FIRED + 600)
check("a newer fire is asked afresh (its own answer)",
      cmdstate.confirm_miss(newer, mem3, reader([("t0", "off")])) == newer)

src = open(os.path.join(HERE, "..", "proos", "ctlbridge.py"), encoding="utf-8").read()
check("the room's publish passes every miss through confirm_miss before Health can see it",
      src.index("_miss = _confirm_miss(") < src.index('attrs["missed_activity"] = dict(_miss'))
check("…reading the display's own recorder history from just before the fire",
      '"/api/history/period/%s?filter_entity_id=%s&minimal_response&no_attributes"' in src
      and "float(fired_at) - 1" in src)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

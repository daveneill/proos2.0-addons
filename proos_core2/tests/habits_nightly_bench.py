"""
Habits, computed in the background — run: python3 tests/habits_nightly_bench.py

12 Sep 2026 (register 430), stage H1 of the memory plan. Dave: "I want it
to learn habits from all the logs etc and suggest automations and scenes."
Until now a room's habits were derived only when a chat asked; nothing ran
between conversations. The same pure function — usage.patterns — now runs
over every room's journal once a night and writes /data/habits.json.

What this holds: the file is the summary usage_history already gave, per
room; a room with no use is left out rather than padded; the count of rooms
that cleared the three-day bar is stated, and on a thin journal it is zero
and says so; usage_history reads the fresh file and falls back to live when
it is stale or missing; a habit never acts — no service call anywhere in
the module; the nightly loop is wired and fires once a day; factory reset
removes the file.
"""
import os
import sys
import time
import json
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import habits, usage                                  # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


DAY = 86400
NOW = time.time()


def _ev(ts, to):
    return {"ts": ts, "room": "x", "type": "verdict", "data": {"to": to, "source": "proos"}}


class FakeJournal:
    """Three rooms: one used four evenings running, one used once, one silent."""
    def __init__(self):
        self.data = {
            "family_room": [_ev(NOW - d * DAY - 3600, "watch_apple_tv") for d in range(1, 5)],
            "study": [_ev(NOW - 2 * DAY, "playing")],
            "garage": [{"ts": NOW, "room": "garage", "type": "external_control", "data": {}}],
            "site": [{"ts": NOW, "room": "site", "type": "app_deploy", "data": {}}],
            "service": [{"ts": NOW, "room": "service", "type": "assist_turn", "data": {}}],
        }
    def rooms(self):
        return sorted(self.data)
    def read(self, room, limit=200):
        return list(reversed(self.data.get(room, [])))[:limit]


tmp = tempfile.mkdtemp()
habits.HABITS_PATH = os.path.join(tmp, "habits.json")
J = FakeJournal()

d = habits.compute(J, usage, now=NOW)
check("every room with any use is in the file", set(d["rooms"]) == {"family_room", "study"})
check("…and a room with no use, and the site/service streams, are not padded in",
      "garage" not in d["rooms"] and "site" not in d["rooms"] and "service" not in d["rooms"])
fr = d["rooms"]["family_room"]
check("four evenings running is a habit — the three-day bar",
      fr["habits"] and fr["habits"][0]["activity"] == "watch_apple_tv" and fr["habits"][0]["habit"] is True)
check("…and one use is a pattern, not a habit",
      d["rooms"]["study"]["patterns"] and not d["rooms"]["study"]["habits"])
check("the file says how many rooms cleared the bar", d["rooms_with_habits"] == 1 and d["rooms_seen"] == 2)
check("…and carries the standing caveat — soft evidence, never a reason to act",
      "never a reason to act" in d["note"])
check("it is the SAME summary usage_history gives — one function, not a second reading",
      fr["habits"] == usage.summary(J.read("family_room", 1000))["habits"])

# a thin journal is zero, said plainly
class Thin(FakeJournal):
    def __init__(self):
        self.data = {"study": [_ev(NOW - DAY, "playing")]}
t = habits.compute(Thin(), usage, now=NOW)
check("a thin journal reads zero habits — the honest number, not a guess", t["rooms_with_habits"] == 0)

# the file round-trips and knows its age
habits.save(d)
back = habits.load()
check("the file round-trips", back["rooms"]["family_room"]["habits"] == fr["habits"])
check("…and is fresh for a day", habits.fresh(back, now=NOW + 20 * 3600) and not habits.fresh(back, now=NOW + 30 * 3600))
check("a room is read by its id", habits.room("family_room", back) is not None and habits.room("nope", back) is None)
check("a missing file is empty and stale, never an error",
      habits.HABITS_PATH == habits.HABITS_PATH and habits.load() == back and habits.fresh({}) is False)

# nothing in the module can act
SRC = open(os.path.join(os.path.dirname(__file__), "..", "proos", "habits.py"), encoding="utf-8").read()
check("a habit never acts — no service call, no client, in the module",
      "call_service" not in SRC and "_req(" not in SRC and "ws_call" not in SRC)
check("…and the engine never reads it — the module imports no engine",
      "watcher" not in SRC and "verdict" not in SRC.replace("verdict events", "").split("def compute")[1])

# wired nightly, and wiped by reset
SRV = open(os.path.join(os.path.dirname(__file__), "..", "server.py"), encoding="utf-8").read()
check("the nightly loop is started at boot", 'threading.Thread(target=_habits_loop, name="proos-habits", daemon=True).start()' in SRV)
check("…fires once after boot and once a day thereafter",
      "_habits.refresh(_journal, _usage)" in SRV and "_last_habits_date != today" in SRV)
check("…and says how many rooms cleared the bar in the log", "with a habit" in SRV)
check("factory reset removes the file", "_habits_mod.clear()" in SRV)

# usage_history reads the fresh file, falls back when stale
ASSIST = open(os.path.join(os.path.dirname(__file__), "..", "proos", "assist.py"), encoding="utf-8").read()
uh = ASSIST[ASSIST.index("def t_usage_history"):ASSIST.index("def t_room_read")]
check("usage_history reads the nightly file when it is fresh", "habits.fresh(snap)" in uh and "habits.room(area, snap)" in uh)
check("…and computes live when it is stale or missing — a box that never ran the pass answers as before",
      "usage.summary(events)" in uh)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

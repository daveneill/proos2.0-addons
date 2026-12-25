"""
Assist room_read (habit-weighted diagnosis) bench —
  run: python3 tests/assist_room_read_bench.py

Pro-Assistant habit layer, H4 (ProOS_Assist_Pro_Assistant_Design_2026-08-07):
when a room changes on its own, Assist STACKS the evidence — the live state,
whether it was just started externally (native remote / CEC), and what the room
is USUALLY doing at THIS time — and offers the smart CONFIRM ('looks like your
usual Apple TV — want the room set up?'). Core gathers the evidence
deterministically (usage.expectation matches the habit to now; the journal gives
recent external events); the JUDGEMENT stays the model's. Read-only, advisory —
never the verdict, never an action without the yes.
"""
import datetime as _dt
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import usage, assist                                  # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


def verdict(dt, to, source=None, external=False):
    return {"type": "verdict", "room": "family", "ts": dt.timestamp(),
            "data": {"to": to, "source": source, "external": external}}


# fixture: Apple TV every weekday EVENING (~20:00), 15 weekdays
events = []
d = _dt.datetime(2026, 6, 1, 20, 0, 0)          # Monday 8pm
n = 0
while n < 15:
    if d.weekday() < 5:
        events.append(verdict(d, "watch_apple_tv", "media_player.apple_tv"))
        n += 1
    d += _dt.timedelta(days=1)

# ── usage.expectation: the habit that matches a GIVEN moment ──────────────────
wk_evening = _dt.datetime(2026, 6, 8, 20, 30).timestamp()   # Monday 8:30pm
wk_morning = _dt.datetime(2026, 6, 8, 9, 0).timestamp()     # Monday 9am
we_evening = _dt.datetime(2026, 6, 6, 20, 30).timestamp()   # Saturday 8:30pm

e1 = usage.expectation(events, wk_evening)
check("weekday evening -> expects Apple TV", (e1 or {}).get("activity") == "watch_apple_tv")
check("weekday MORNING -> no expectation (wrong time)", usage.expectation(events, wk_morning) is None)
check("WEEKEND evening -> no expectation (weekday habit)", usage.expectation(events, we_evening) is None)
check("expectation carries the source", (e1 or {}).get("source") == "media_player.apple_tv")

# a one-off never becomes an expectation
one = [verdict(_dt.datetime(2026, 6, 8, 20, 0), "watch_tv", "tuner")]
check("a single occurrence is never expected", usage.expectation(one, wk_evening) is None)

# ── t_room_read: stacks live + recent external + expected-now ─────────────────
NOW = time.time()


class _Client:
    def __init__(self):
        self.calls = []

    def area_registry(self):
        return [{"area_id": "family", "name": "Family Room"}]

    def snapshot(self, ids):
        return {"sensor.proos_activity_family": {
            "state": "on", "attributes": {"external": True,
                                          "source": "media_player.apple_tv",
                                          "sentence": "On — TV, Apple TV"}}}

    def call_service(self, *a, **k):        # must NEVER be called by a read
        self.calls.append(a)


class _Proj:
    def load(self):
        return {"areas": {}}


# a fresh external_control event ~2 min ago, plus the habit fixture
jrnl_events = list(events) + [{
    "type": "external_control", "room": "family", "ts": NOW - 120,
    "data": {"to": "on", "note": "no ProOS activity fired — external"}}]

import proos.journal as _journal                                 # noqa: E402
_orig = _journal.read
_journal.read = lambda room, limit=200, since=None: list(jrnl_events)
# force a known expectation regardless of the wall clock the test runs at
_orig_exp = usage.expectation
usage.expectation = lambda evs, at, min_days=3: {
    "activity": "watch_apple_tv", "source": "media_player.apple_tv",
    "part_of_day": "evening", "day_type": "weekdays", "count": 15, "days": 15,
    "habit": True}
try:
    c = _Client()
    r = assist.ToolRunner(c, None, _Proj(), {}).t_room_read({"area_id": "family"})
    check("room_read reports the live state", (r.get("live") or {}).get("activity") == "on")
    check("room_read flags it was started externally",
          (r.get("live") or {}).get("external") is True)
    check("room_read surfaces the recent external event",
          len(r.get("recent_external") or []) == 1)
    check("room_read surfaces what's expected now",
          (r.get("expected_now") or {}).get("activity") == "watch_apple_tv")
    check("room_read note frames it as confirm-not-assume",
          "confirm" in (r.get("note") or "").lower()
          and "hint" in (r.get("note") or "").lower())
    check("room_read is READ-ONLY (fired no service)", c.calls == [])
finally:
    _journal.read = _orig
    usage.expectation = _orig_exp

# ── RE-ANCHORED BY THE CUT (19 Aug 2026, register 227) ──────────────────
# The doctrine was 3,216 words. Everything TOPIC-specific in it — true
# only when that subject arises — moved to the knowledge store (register
# 226), read when relevant instead of recited before every question. The
# rulings did not change and were not dropped: the pin follows the
# content. Delete one from the store and these fail.
from proos import knowledge as _kstore                            # noqa: E402

STORE = " ".join(" ".join(d["body"].lower().split())
                 for d in _kstore.shipped())

# ── registration + doctrine ──────────────────────────────────────────────────
names = [t["name"] for t in assist.TOOLS]
check("room_read registered in TOOLS", "room_read" in names)
check("room_read is universal (no gate)", "room_read" not in assist._TOOL_GATES)

doc = assist._system_prompt({"id": "h", "name": "Sam"}, "Home").lower()
check("doctrine tells Assist to stack the evidence / room_read", "room_read" in doc)
check("the smart CONFIRM, not an assertion (store)",
      "want the room set the way you like it" in STORE
      or ("looks like" in STORE and "confirm" in STORE))
check("doctrine keeps the habit a hint, never acts without yes",
      "never" in doc and "yes" in doc)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

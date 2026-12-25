"""
Usage patterns bench — run: python3 tests/usage_patterns_bench.py

Pro-Assistant habit layer, H2 (ProOS_Assist_Pro_Assistant_Design_2026-08-07):
turn the room JOURNAL Core already keeps (verdict + external_control events) into
per-room HABITS — what a room is used for, when, weekdays vs weekends, how often
started externally. PURE + READ-ONLY: it reads history, never the live verdict.
A habit is SOFT evidence for Assist to reason with, never a claim about the
room's state right now. One-offs are NOT habits; off/idle are not usage.
"""
import datetime as _dt
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import usage                                          # noqa: E402
from proos import assist                                         # noqa: E402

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


# ── fixture: Apple TV every weekday evening ~20:00 for 15 weekdays ────────────
events = []
d = _dt.datetime(2026, 6, 1, 20, 0, 0)          # a Monday, 8pm
added = 0
while added < 15:
    if d.weekday() < 5:                          # weekday only
        events.append(verdict(d, "watch_apple_tv",
                              "media_player.apple_tv", external=(added % 3 == 0)))
        added += 1
    d += _dt.timedelta(days=1)
# a one-off daytime tuner session — must NOT become a habit
events.append(verdict(_dt.datetime(2026, 6, 3, 14, 0), "watch_tv", "tuner"))
# noise the aggregator must ignore (off / idle are not "usage")
events.append(verdict(_dt.datetime(2026, 6, 3, 23, 0), "off"))
events.append(verdict(_dt.datetime(2026, 6, 3, 10, 0), "idle"))

pats = usage.patterns(events)
by = {p["activity"]: p for p in pats}

# 1. the recurring Apple TV is found, and correctly summarised
atv = by.get("watch_apple_tv") or {}
check("Apple TV pattern found", bool(atv))
check("Apple TV counted 15 times", atv.get("count") == 15)
check("Apple TV seen across 15 days", atv.get("days") == 15)
check("Apple TV is flagged a HABIT", atv.get("habit") is True)
check("Apple TV time-of-day = evening", atv.get("part_of_day") == "evening")
check("Apple TV day type = weekdays", atv.get("day_type") == "weekdays")
check("Apple TV source carried through", atv.get("source") == "media_player.apple_tv")
check("Apple TV external share ~0.33 (5 of 15)", atv.get("external_share") == 0.33)

# 2. the one-off is present but is NOT a habit
tv = by.get("watch_tv") or {}
check("one-off tuner is present", bool(tv))
check("one-off tuner is NOT a habit", tv.get("habit") is False)

# 3. off / idle are never usage
check("off is not a pattern", "off" not in by)
check("idle is not a pattern", "idle" not in by)

# 4. summary separates habits from all patterns, honestly
s = usage.summary(events)
hnames = [h["activity"] for h in s["habits"]]
check("summary habits = just the Apple TV", hnames == ["watch_apple_tv"])
check("summary reports observed days", s["observed_days"] >= 15)
check("summary carries the soft-evidence caveat", "never" in s.get("note", "").lower())

# 5. empty / junk never crashes
check("no events -> empty, no crash", usage.patterns([]) == [])
check("junk events -> empty, no crash", usage.patterns([{"x": 1}, None]) == [])

# ── the Assist tool surfaces it (whole path via a fake journal) ──────────────
class _Client:
    def area_registry(self):
        return [{"area_id": "family", "name": "Family Room"}]


class _Proj:
    def load(self):
        return {"areas": {}}


import proos.journal as _journal                                 # noqa: E402
_orig_read = _journal.read
_journal.read = lambda room, limit=200, since=None: list(events)
try:
    runner = assist.ToolRunner(_Client(), None, _Proj(), {})
    out = runner.t_usage_history({"area_id": "family"})
    check("tool returns the room's habits",
          any(h["activity"] == "watch_apple_tv" for h in out.get("habits", [])))
    check("tool accepts a room name too",
          assist.ToolRunner(_Client(), None, _Proj(), {}).t_usage_history(
              {"area_id": "Family Room"}).get("area_id") == "family")
finally:
    _journal.read = _orig_read

names = [t["name"] for t in assist.TOOLS]
check("usage_history registered in TOOLS", "usage_history" in names)
check("usage_history is universal (no gate)", "usage_history" not in assist._TOOL_GATES)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

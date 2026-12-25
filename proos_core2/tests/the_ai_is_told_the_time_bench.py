"""THE AI IS TOLD THE HOME'S TIME.
Run: python3 tests/the_ai_is_told_the_time_bench.py

Register 935, 18 Oct 2026. Read on the G-Flip: the panel's microphone heard "What time is it? What
time is it? What time is it?" (the repeats run together), the platform's own quick "what time is it"
did not match, the turn went to the AI, and the AI answered "Sorry, I can't read the current time
right now." -- asked again through Core the same minute, the same words. It had never been told the
time. Dave, 07:38: "asked time and it said it cant do that".

DRIVEN: the real _system_context with the clock and the timezone fixed.
"""
import os
import sys
import time

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["TZ"] = "Australia/Melbourne"
time.tzset()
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


assist._NOW = lambda: 1792269480.0          # Sun 18 Oct 2026, 7:38 AM in Melbourne (AEDT)
ctx = assist._system_context({"id": "u1", "name": "Dave"}, {})
check("the AI's context carries the home's date and time, read from the box's clock — got: " + ctx[:160],
      "Sunday 18 October 2026, 7:38 AM" in ctx)
check("  …in the home's own timezone, named", "(AEDT)" in ctx)
check("  …and short: the per-turn half stays inside its size budget (assist_cost_model_bench, < 600)",
      len(assist._system_context({"id": "zz", "name": "Zephyrina", "is_owner": True},
                                 {"area_id": "office", "area_name": "Office"})) < 600)
assist._NOW = lambda: 1792269480.0 + 3600 * 5
ctx2 = assist._system_context({"id": "u1", "name": "Dave"}, {})
check("  …read again each turn, never fixed at start-up", "12:38 PM" in ctx2)
doc = assist._system_doctrine({"id": "u1", "name": "Dave"}, "Home")
check("the clock is in the per-turn half only — the large cached doctrine does not change minute to minute",
      "It is now" not in doc)

print("\n%d checks passed, %d failed%s" % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

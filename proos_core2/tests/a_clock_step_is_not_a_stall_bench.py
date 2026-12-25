"""A clock step is not a stall — register 650 (found by the staging rig, T2, 2 Oct 2026).
Run: python3 tests/a_clock_step_is_not_a_stall_bench.py

The rig stepped the box's wall clock 24 hours. Every vital stamp looked a day old, Health
raised "ProOS — Health checks is not running" (critical) and it reached the phone — while
every subsystem was running perfectly. A box with no clock battery does exactly that step
when it reaches the time server after a boot. BEHAVIOUR, driven:
 1. the wall clock jumping a day FORWARD raises no "not running" card
 2. …nor jumping BACK (an age never goes negative into nonsense)
 3. real time passing past the patience still does raise it (the alarm is not disarmed)
 4. the card still SHOWS when the last good pass happened in wall time (for the glass)
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", "/tmp/proos_bench_clockstep")
os.makedirs(os.environ["PROOS_DATA_DIR"], exist_ok=True)

from proos import vitals                                       # noqa: E402
from proos import healthmon                                     # noqa: E402

healthmon.STATE_PATH = os.path.join(os.environ["PROOS_DATA_DIR"], "health_state.json")
PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


def blind_cards():
    return [i for i in healthmon.incidents() if i.get("kind") == "core_blind"]


for n in vitals.SUBSYSTEMS:
    vitals.stamp(n)
wall0 = time.time()
real_time = vitals.time.time
try:
    vitals.time.time = lambda: wall0 + 86400
    check("1 · the wall clock a day forward raises no 'not running' card", blind_cards(), [])
    vitals.time.time = lambda: wall0 - 86400
    check("2 · …nor a day back", blind_cards(), [])
finally:
    vitals.time.time = real_time

mono0 = time.monotonic()
real_mono = vitals.time.monotonic
try:
    vitals.time.monotonic = lambda: mono0 + vitals.SUBSYSTEMS["watcher"][1] + 5
    c = [i for i in blind_cards() if i.get("subject") == "watcher"]
    check("3 · real time past the patience still raises it", len(c), 1)
    r = vitals.read()["watcher"]
    check("4 · the last good pass is still shown in wall time", abs((r["last_ok"] or 0) - wall0) < 5)
finally:
    vitals.time.monotonic = real_mono

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

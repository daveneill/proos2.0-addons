"""The watcher THINKS when the house changes — not on a clock.
Run: python3 tests/watcher_event_wake_bench.py

STAGE 1 BUILD 2 (16 Aug 2026). Build 1 (1.0.438) made the watcher's eyes
fast: snapshot() serves pushed state. But evaluation still ran on its own
5-second clock, so a change could sit in the cache for up to 5 s before
anything thought about it. Now the event stream POKES the watcher the
moment a WATCHED entity (or its witness sensor) changes, and the clock
survives only as the reconciliation sweep.

RULES PINNED — by driving the real loop with real threads:
 1. poke() wakes the sleeping loop immediately (no waiting out the interval)
 2. poke_if_watched() wakes ONLY for entities the watcher actually watches —
    a busy house's unrelated events never burn CPU on re-evaluation
 3. a storm of pokes during one evaluation COALESCES into a single follow-up
    tick — never one tick per event
 4. with no stream and no pokes, the loop behaves exactly as before (the
    interval cadence stands — fail-open)
 5. HaStream hands every applied change to its on_change hook, and a broken
    hook can never kill the stream
"""
import os
import sys
import threading
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos.watcher import Watcher                             # noqa: E402
from proos.ha_stream import HaStream                          # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


class Client:
    def __init__(self, delay=0.0):
        self.calls = 0
        self.delay = delay

    def snapshot(self, eids):
        self.calls += 1
        if self.delay:
            time.sleep(self.delay)
        return {e: {"state": "on"} for e in eids}


def mk(delay=0.0):
    c = Client(delay)
    w = Watcher(c, watches=[{
        "name": "TV", "kind": "display", "entity": "media_player.tv",
        "healthy_when": "available", "ignore_states": [], "fault_after": 30,
        "power_aware": True, "platform": "samsungtv",
        "reach": {"sensor": "device_tracker.tv"}, "guidance": "g"}])
    return w, c


def wait_for(cond, secs=2.0):
    end = time.time() + secs
    while time.time() < end:
        if cond():
            return True
        time.sleep(0.02)
    return cond()


# 1 · poke wakes the loop immediately
w, c = mk()
w.run_forever(interval=30)                    # a clock too slow to help
check("the loop ticks once at start", wait_for(lambda: c.calls == 1))
time.sleep(0.3)
check("  …and then sleeps (no extra tick without a poke)", c.calls, 1)
w.poke()
check("poke() wakes it IMMEDIATELY — no waiting out the 30s interval",
      wait_for(lambda: c.calls == 2))

# 2 · only watched entities wake it
before = c.calls
w.poke_if_watched("light.hallway")
time.sleep(0.3)
check("an UNRELATED entity's change never wakes the watcher",
      c.calls, before)
w.poke_if_watched("media_player.tv")
check("a WATCHED entity's change wakes it", wait_for(lambda: c.calls == before + 1))
w.poke_if_watched("device_tracker.tv")
check("  …and so does its WITNESS sensor",
      wait_for(lambda: c.calls == before + 2))

# 3 · a storm coalesces
w2, c2 = mk(delay=0.25)                       # slow evaluation
w2.run_forever(interval=30)
wait_for(lambda: c2.calls >= 1)
for _ in range(8):
    w2.poke()                                 # 8 pokes land during one tick
time.sleep(1.2)
check("8 pokes during one evaluation coalesce (≤2 extra ticks, never 8)",
      c2.calls <= 3)

# 4 · fail-open: no pokes -> the old cadence exactly
w3, c3 = mk()
w3.run_forever(interval=1)
check("with no stream and no pokes the interval cadence stands",
      wait_for(lambda: c3.calls >= 2, 2.5))

# 5 · the stream hands changes to its hook, and a broken hook can't kill it
seen = []
s = HaStream("http://127.0.0.1:1", "tok")     # never started — direct drive
# The hook reads the cache AT CALL TIME: a woken consumer must always find
# the new state already there, so the ordering (cache first, hook second)
# is part of the contract, not an accident.
s.on_change = lambda eid: seen.append(
    (eid, s.snapshot([eid])[eid]["state"]))
s._seed([])
s._apply({"entity_id": "media_player.tv",
          "new_state": {"state": "on", "attributes": {}, "last_changed": "t"}})
check("HaStream hands every applied change to on_change, AFTER the cache "
      "holds it", seen, [("media_player.tv", "on")])
s.on_change = lambda eid: (_ for _ in ()).throw(RuntimeError("boom"))
try:
    s._apply({"entity_id": "light.x",
              "new_state": {"state": "on", "attributes": {},
                            "last_changed": "t"}})
    survived = True
except Exception:                                             # noqa: BLE001
    survived = False
check("a broken hook never kills the stream", survived)
check("  …and the event still reached the cache",
      s.snapshot(["light.x"])["light.x"]["state"], "on")

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

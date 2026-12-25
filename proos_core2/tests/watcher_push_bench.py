"""Core TELLS the glass when the truth changes — it is not polled for it.
Run: python3 tests/watcher_push_bench.py

STAGE 1 BUILD 3 (16 Aug 2026). Builds 1–2 made Core hear and think at push
speed; the glass still learned everything on a 15-second poll, and the Live
list only redrew on a tap (Dave: "the Live page is not actually live").
This build closes the loop: when anything the watcher REPORTS changes —
status, verdict, state, signal inputs — Core publishes a nudge on the SSE
bus the apps already had a socket for, and the surfaces refetch NOW.

RULES PINNED — by driving the real watcher and the real bus:
 1. a tick that CHANGES the report publishes exactly one nudge
 2. a tick that changes NOTHING publishes NOTHING — no heartbeat spam, the
    bus carries news, not noise
 3. a state change publishes again; the nudge follows the truth
 4. a broken publish hook can never break evaluation (fail-open)
 5. journal.publish() reaches a real subscriber queue verbatim
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos.watcher import Watcher                             # noqa: E402
from proos import journal                                     # noqa: E402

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
    def __init__(self):
        self.states = {"media_player.tv": "on",
                       "device_tracker.tv": "home"}

    def snapshot(self, eids):
        return {e: {"state": self.states.get(e)} for e in eids}


c = Client()
t = {"now": 3_000_000.0}
w = Watcher(c, watches=[{
    "name": "TV", "kind": "media", "entity": "media_player.tv",
    "healthy_when": "available", "ignore_states": [], "fault_after": 30,
    "power_aware": True, "platform": "apple_tv",
    "reach": {"sensor": "device_tracker.tv"}, "guidance": "g",
    "guidance_wedged": "gw"}], now=lambda: t["now"])
pubs = []
w.publish_fn = lambda: pubs.append(t["now"])

# 1 · first tick establishes the report — one nudge
w.tick()
check("the first tick publishes ONE nudge (the report came into being)",
      len(pubs), 1)

# 2 · a quiet house publishes nothing
for _ in range(5):
    t["now"] += 5
    w.tick()
check("five ticks with NOTHING changed publish NOTHING — news, not noise",
      len(pubs), 1)

# 3 · a real change publishes again
c.states["media_player.tv"] = "off"
t["now"] += 5
w.tick()
check("a state change publishes again — the nudge follows the truth",
      len(pubs), 2)
for _ in range(3):
    t["now"] += 5
    w.tick()
check("  …and goes quiet again once settled", len(pubs), 2)

# 4 · a broken hook never breaks evaluation
w.publish_fn = lambda: (_ for _ in ()).throw(RuntimeError("bus down"))
c.states["media_player.tv"] = "on"
t["now"] += 5
try:
    w.tick()
    ok = True
except Exception:                                             # noqa: BLE001
    ok = False
check("a broken publish hook can never break evaluation", ok)

# 5 · the bus itself: publish reaches a live subscriber verbatim
q = journal.subscribe()
try:
    journal.publish({"kind": "watchers", "ts": 1.0})
    check("journal.publish() reaches a real subscriber verbatim",
          q.get(timeout=1), {"kind": "watchers", "ts": 1.0})
finally:
    journal.unsubscribe(q)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

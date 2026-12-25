"""
Journal MASTER LOG bench — run: python3 tests/journal_master_bench.py

Dave, 12 Aug, after the proof run: ticks are my word; the journal is evidence
he can check against his own memory of the day. "The Evidence Timeline makes
sense to me… build a filtered master log that shows everything."

This bench pins the ONE mechanism behind that surface — journal.merged():
  1. Events from EVERY room appear, including 'service' (Assist's audit).
  2. One stream, newest first, regardless of which room's file held them.
  3. The room name rides on every event, so the glass can filter.
  4. The cap holds, and an empty journal answers [] — never an error.
  5. Filtering does NOT happen here: merged() serves everything, so every
     surface (Assist page, Health) filters the same truth.
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import journal                                       # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


with tempfile.TemporaryDirectory() as td:
    _dir, journal.JOURNAL_DIR = journal.JOURNAL_DIR, td
    with journal._lock:
        _rings, journal._rings = dict(journal._rings), {}
    try:
        # an empty journal answers plainly
        check("an empty journal merges to [] — never an error",
              journal.merged() == [])

        # events across three rooms, in a known order — spaced past the
        # journal's millisecond timestamp rounding so "newest" is unambiguous
        import time as _t
        journal.emit("bedroom", "verdict", {"from": "off", "to": "watch"})
        _t.sleep(0.003)
        journal.emit("office", "external_control", {"note": "powered on externally"})
        _t.sleep(0.003)
        journal.emit("service", "assist_action", {"tool": "app_launch"})
        _t.sleep(0.003)
        journal.emit("bedroom", "verdict", {"from": "watch", "to": "off"})

        evs = journal.merged()
        check("all rooms' events appear (%d)" % len(evs), len(evs) == 4)
        check("  …including the service journal — Assist's audit is IN the log",
              any(e["room"] == "service" for e in evs))
        check("  …newest first across rooms, not per file",
              [e["type"] for e in evs][:2] == ["verdict", "assist_action"]
              and evs[0]["room"] == "bedroom")
        check("  …every event carries its room, so the glass can filter",
              all(e.get("room") for e in evs))
        check("  …and no event was reshaped — ts/type/data intact",
              all(("ts" in e and "type" in e and isinstance(e.get("data"), dict))
                  for e in evs))

        # the cap holds. NOTE the sleep: the journal stamps to the millisecond,
        # and order WITHIN one millisecond across rooms is genuinely undefined
        # (no sequence number). The bench must not assert an order the
        # mechanism never promised — this bite was intermittent, red only when
        # the loop landed inside the same millisecond as the events above.
        _t.sleep(0.003)
        for i in range(30):
            journal.emit("lounge", "verdict", {"n": i})
        check("the cap holds (limit=10 -> 10, newest kept)",
              len(journal.merged(10)) == 10
              and journal.merged(10)[0]["data"].get("n") == 29)
        check("  …and an absurd limit is clamped, not obeyed",
              len(journal.merged(999999)) <= 1000)
    finally:
        journal.JOURNAL_DIR = _dir
        with journal._lock:
            journal._rings = _rings

# the route exists and serves merged() (code-structure pin)
srv = open(os.path.join(os.path.dirname(__file__), "..", "server.py"),
           encoding="utf-8").read()
# A 900-CHARACTER WINDOW IS A BRITTLE PIN (19 Aug 2026, register 237).
# Adding the tier gate to this route pushed "merged" past the window and
# the check failed — not because the route broke, but because the pin
# measured distance rather than meaning. Widened, and given the thing it
# should have been guarding all along: this route is the PROFESSIONAL'S
# record, and it now carries a tier gate.
_i = srv.index('["journal", "master"]')
_arm = srv[_i:_i + 2400]
check('GET /journal/master route exists and serves journal.merged()',
      "merged" in _arm)
check('  …and it is gated to the professional, not any authenticated caller',
      'installer access required' in _arm and 'is_owner' in _arm)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

"""An unseeded stream is not a healthy stream — the whole-house
"unavailable" window is closed.
Run: python3 tests/stream_seeded_bench.py

FOUND LIVE ON DAVE'S BOX (16 Aug 2026): Assist told him "the Sonos in
the Office is currently unavailable" while the box's own history shows
it paused, never unavailable, for hours — he had updated Core minutes
before asking. MEASURED CAUSE: _run_once sets _connected=True the
moment the socket subscribes, BEFORE the full-house seed result is
processed. In that window — reopened at EVERY Core restart and every
reconnect — healthy() said yes while the cache was empty, so
snapshot() served "unavailable" for the entire house. A false reading,
served with a straight face, at exactly the moments (updates,
reconnects) when someone is most likely to be testing.

THE RULE: healthy() requires SEEDED, not just connected. During the
window, callers fall back to REST — the truth, a beat slower — which
is the existing contract for an unhealthy stream. Nothing else changes.

DRIVEN — the real HaStream:
 1. connected + fresh but UNSEEDED → healthy() is False (the window
    is closed; REST serves)
 2. the seed lands → healthy() is True and snapshot serves the cache
 3. a NEW session (reconnect) reopens the not-yet-seeded state until
    the fresh seed lands — a reconnect cannot serve yesterday's cache
    as today's while the new seed is still in flight
 4. the stream's own status REPORTS seeded — the condition is stated,
    not believed
"""
import os
import sys
import tempfile
import time

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_ssb_"))
from proos.ha_stream import HaStream                             # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


s = HaStream("http://x:8123", "t")

# 1 · the window: connected, fresh, but not yet seeded
s._connected = True
s._last_rx = time.time()
check("connected + fresh but UNSEEDED is NOT healthy (the window is closed)",
      s.healthy(), False)

# 2 · the seed lands
s._seed([{"entity_id": "media_player.office_office", "state": "paused",
          "attributes": {}, "last_changed": "x"}])
check("the seed lands → healthy, and the cache serves the truth",
      (s.healthy(),
       s.snapshot(["media_player.office_office"])
       ["media_player.office_office"]["state"]),
      (True, "paused"))

# 3 · a reconnect reopens the not-yet-seeded state
reset = getattr(s, "_session_reset", None)
if reset is None:
    check("a reconnect reopens not-yet-seeded until the fresh seed lands",
          "missing", "built")
else:
    reset()
    s._connected = True
    s._last_rx = time.time()
    check("a reconnect reopens not-yet-seeded until the fresh seed lands",
          s.healthy(), False)
    s._seed([{"entity_id": "light.x", "state": "on", "attributes": {}}])
    check("  …and the fresh seed restores health", s.healthy(), True)

# 3b · SOURCE PIN (comments stripped): the reconnect path actually CALLS
# the reset — the bench drives _session_reset directly (a socketless
# harness cannot run _run_once), so without this pin a dropped call
# survives mutation while every driven check stays green.
_src = open(os.path.join(HERE, "..", "proos", "ha_stream.py"),
            encoding="utf-8").read()
_code = "\n".join(l.split("#")[0] for l in _src.splitlines())
_body = _code.split("def _run_once(", 1)[-1]
check("_run_once opens every session with _session_reset()",
      "self._session_reset()" in _body.split("def ", 1)[0], True)

# 4 · the condition is stated
check("status REPORTS seeded — stated, never believed",
      "seeded" in (s.status() or {}), True)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

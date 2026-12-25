"""The engine's events are READ before anything is built on them.
Run: python3 tests/music_events_tap_bench.py

STAGE 3 REMAINDER, BUILD 4 (16 Aug 2026). The audit's last music item:
"MA's push stream goes in the bin." Building its consumer BLIND would
mean guessing the engine's event names and shapes — the exact inventing
the rescue forbids. So the readings come first: a tap that holds one
listening connection and records the stream VERBATIM, behind a
Developer-gated route (/music/events/recent). The consumer gets built
from what this shows on Dave's real box.

The tap is deliberately dumb, and its honesty is the whole product:
 1. the route is the Developer's — anonymous, installer and tech are
    refused; the tap starts listening only when a Developer asks
 2. frames are recorded VERBATIM — stamped on receipt, counted by the
    engine's own event word, the raw frame kept
 3. an oversized frame is CUT AND SAYS SO (truncated flag + true size)
 4. the ring is bounded and the DROP COUNT is kept — a full ring never
    reads as "that's everything"
 5. a dead session is recorded honestly — connected false, the error
    kept, the reconnect counted
 6. "not listening" is never dressed as "quiet" — a tap that never ran
    says running=false
 7. the status carries the last-frame time, so "connected but silent"
    is visible too
"""
import io
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_met_"))

import server as srv                                             # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


# ── 1 · the route is the Developer's, and asking is what starts the tap ─────
class FakeTap:
    def __init__(self):
        self.started = 0

    def start(self):
        self.started += 1

    def snapshot(self, limit=100):
        return {"running": True, "limit": limit}


def get_recent(user):
    h = object.__new__(srv.Handler)
    h.path = "/music/events/recent"
    h.headers = {}
    h.rfile = io.BytesIO(b"")
    resp = {}
    h._send = lambda code, obj=None, **k: resp.update(code=code, obj=obj)
    h._auth = lambda: True
    h._user = user
    h.do_GET()
    return resp


srv._ma_tap = FakeTap()
check("anonymous → 403", get_recent(None).get("code"), 403)
check("an INSTALLER is refused",
      get_recent({"id": "i", "is_admin": True}).get("code"), 403)
check("a TECH is refused", get_recent({"id": "t"}).get("code"), 403)
check("the tap has not started for any of them", srv._ma_tap.started, 0)
r = get_recent({"id": "own", "is_owner": True})
check("the Developer gets the recording", r.get("code"), 200)
check("  …and asking is what starts the tap", srv._ma_tap.started, 1)
srv._ma_tap = None

# ── 2-7 · the tap itself ────────────────────────────────────────────────────
try:
    from proos import ma_tap as mt
except ImportError:
    print("note: proos.ma_tap missing — the tap does not exist yet (RED)")
    for name in ["frames recorded verbatim", "oversized frame cut and said",
                 "ring bounded with drop count", "dead session said honestly",
                 "never-ran says running=false", "last_rx visible"]:
        check(name, "missing", "built")
    print("\n%d checks passed, %d failed%s"
          % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
    sys.exit(1)


class FakeClient:
    """Scripted frame source; .frames is a list of raw JSON strings, then
    the scripted exception ends the session."""
    def __init__(self, frames, die=ConnectionError("WS closed by server")):
        self.frames, self.die = list(frames), die
        self.server_info = {"schema_version": 27}
        self._reader = self
        self.closed = False

    def connect(self):
        return self.server_info

    def close(self):
        self.closed = True

    def next_frame(self):
        if self.frames:
            return self.frames.pop(0)
        raise self.die


def tap_with(frames, conn=("h", 1, "t")):
    t = mt.MaTap(lambda: conn)
    fc = FakeClient(frames)
    t._mk = lambda h, p, tok: fc
    t._recv = lambda c: c._reader.next_frame()
    t._running = True                     # drive one session, no thread
    return t, fc


EV1 = '{"event":"player_updated","object_id":"sonos_1","data":{"state":"playing"}}'
EV2 = '{"event":"queue_updated","object_id":"sonos_1"}'
OTHER = '{"message_id":"9","result":[]}'

t, fc = tap_with([EV1, EV2, OTHER])
ok = t._listen_once()
snap = t.snapshot()
evs = snap.get("events") or []
check("frames recorded verbatim, stamped, counted by the engine's own word",
      ([e.get("event") for e in evs],
       [e.get("frame") for e in evs][:2],
       snap.get("by_type", {}).get("player_updated"),
       all(isinstance(e.get("ts"), float) for e in evs)),
      (["player_updated", "queue_updated", "other"], [EV1, EV2], 1, True))
check("  …a healthy session reports as one", ok, True)
check("  …and the session's end is recorded honestly",
      (snap.get("connected"), "closed" in str(snap.get("last_error"))),
      (False, True))

big = '{"event":"media_item_added","data":"' + "x" * (mt._FRAME_CAP + 500) + '"}'
t2, _ = tap_with([big])
t2._listen_once()
e2 = (t2.snapshot().get("events") or [])[0]
check("an oversized frame is CUT AND SAYS SO",
      (e2.get("truncated"), e2.get("size"), len(e2.get("frame"))),
      (True, len(big), mt._FRAME_CAP))

many = ['{"event":"e%d"}' % i for i in range(mt._RING + 5)]
t3, _ = tap_with(many)
t3._listen_once()
s3 = t3.snapshot(limit=mt._RING + 50)
check("the ring is bounded and the DROP COUNT is kept",
      (len(s3.get("events") or []), s3.get("dropped"), s3.get("total")),
      (mt._RING, 5, mt._RING + 5))

t4 = mt.MaTap(lambda: None)
s4 = t4.snapshot()
check("never-ran says running=false — silence is not dressed as quiet",
      (s4.get("running"), s4.get("events")), (False, []))

check("the status carries last_rx, so connected-but-silent is visible",
      isinstance(snap.get("last_rx"), float), True)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

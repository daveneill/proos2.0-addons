"""ONE standing engine connection serves every music request.
Run: python3 tests/music_connection_reuse_bench.py

STAGE 3 REMAINDER, BUILD 3 (16 Aug 2026). The audit: "every /music/*
request pays a fresh connect+handshake+auth to the engine." Measured
still true — all 34 anonymous call sites open a socket, complete the
websocket upgrade and authenticate, run one burst of commands, and
throw the connection away.

THE RULE: the anonymous client is POOLED — one standing connection,
callers serialised by a lease (the engine matches replies per
connection). A TRANSPORT failure (dead socket after idle, engine
restart) reconnects and retries ONCE; an ENGINE ANSWER — an API error,
an allowlist refusal — is the engine's word, raised to the caller with
the connection KEPT. A re-link to a different host/port/token replaces
the pooled connection. The OAuth flows keep their own dedicated
sockets (MA ties those flows to one socket by design — untouched).

DRIVEN — the real MaCommissioner with a fake engine client:
 1. two separate requests share ONE connection (the old code opened two)
 2. a dead socket reconnects and the command is retried ONCE — the
    caller sees the answer, not the corpse
 3. a second transport failure in the same call is RAISED — retry once,
    never a loop
 4. an engine ANSWER is raised to the caller and the connection is KEPT
 5. a re-link (new host) replaces the pooled connection
 6. the lease is held for the duration of a request (callers serialise)
"""
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_mcr_"))
from proos import ma as _ma                                      # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


class FakeEngine:
    """Counts connects; scripts per-command behaviour."""

    def __init__(self):
        self.connects = 0
        self.script = {}          # command -> value | Exception
        self.log = []

    def make(self, host, port, token, timeout=10.0):
        eng = self

        class _C:
            def __init__(self):
                self.server_info = {"schema_version": 27}
                self.closed = False

            def connect(self):
                eng.connects += 1
                return self.server_info

            def __enter__(self):
                self.connect()
                return self

            def __exit__(self, *a):
                self.close()

            def close(self):
                self.closed = True

            def command(self, command, **args):
                eng.log.append((command, dict(args)))
                v = eng.script.get(command)
                if isinstance(v, list):        # scripted sequence
                    v = v.pop(0) if v else None
                if isinstance(v, Exception):
                    raise v
                return v
        return _C()


def rig(conn=("h1", 1, "t1")):
    eng = FakeEngine()
    box = {"conn": conn}
    ma = _ma.MaCommissioner(lambda: box["conn"])
    ma._mk = eng.make
    return ma, eng, box


# 1 · one connection across requests
ma, eng, _ = rig()
eng.script["music/tracks/count"] = 7
ma.library_count("tracks")
ma.library_count("tracks")
check("two separate requests share ONE connection", eng.connects, 1)

# 2 · a dead socket reconnects and retries ONCE (try/except: on the OLD
# code the corpse is raised — that is the RED, not a crash)
ma, eng, _ = rig()
eng.script["music/tracks/count"] = [OSError("socket dead"), 42]
try:
    got2 = ma.library_count("tracks")
except OSError:
    got2 = "raised the corpse"
check("a dead socket reconnects and the caller sees the answer", got2, 42)
check("  …exactly one reconnect paid for it", eng.connects, 2)

# 3 · retry once, never a loop
ma, eng, _ = rig()
eng.script["music/tracks/count"] = [OSError("dead"), OSError("still dead")]
try:
    ma.library_count("tracks")
    got = "no raise"
except OSError:
    got = "raised"
check("a second transport failure is RAISED — retry once, never a loop",
      got, "raised")
check("  …and only the one retry connect was attempted", eng.connects, 2)

# 4 · an engine answer keeps the connection
ma, eng, _ = rig()
eng.script["music/tracks/count"] = [
    ConnectionError("MA 'music/tracks/count' error: 22 Admin access required"),
    5]
try:
    ma.library_count("tracks")
    got = "no raise"
except ConnectionError as e:
    got = "engine answer" if "Admin access" in str(e) else "wrong error"
check("an engine ANSWER is raised to the caller, not retried", got,
      "engine answer")
before = eng.connects
ma.library_count("tracks")
check("  …and the connection is KEPT for the next request",
      eng.connects, before)

# 5 · a re-link replaces the pooled connection
ma, eng, box = rig()
eng.script["music/tracks/count"] = 1
ma.library_count("tracks")
box["conn"] = ("h2", 2, "t2")
ma.library_count("tracks")
check("a re-link (new host) replaces the pooled connection",
      eng.connects, 2)

# 6 · the lease serialises callers
ma, eng, _ = rig()
held = {}


class _Probe(Exception):
    pass


def probing(command, **args):
    held["locked"] = ma._pool_lock.locked()
    return 0


eng.script["music/tracks/count"] = 3
ma.library_count("tracks")                     # build the pool
pool = getattr(ma, "_pool", None)              # absent on the OLD code: RED
if pool is not None:
    pool[0].command = probing
    ma.library_count("tracks")
check("the lease is HELD while a request runs (callers serialise)",
      held.get("locked"), True)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

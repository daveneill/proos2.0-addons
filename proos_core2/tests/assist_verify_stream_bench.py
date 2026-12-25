"""Verify rides the stream — fast when the truth is cached, patient never blind.
Run: python3 tests/assist_verify_stream_bench.py

STAGE 6 BUILD 3 (16 Aug 2026). The audit: "verify blocks for up to ~17
seconds and pulls up to nine full-house state dumps per call." Measured:
every re-check called client.snapshot(), and on the REST path that is
one FULL-HOUSE dump each — up to ~9 per verify — on a fixed 2-second
grid, holding the whole Assist turn while it slept.

Stage 1 already built the cure's foundation: with the HA event stream
healthy, client.snapshot() is a free read of the verbatim push cache —
no HTTP at all. So verify now asks the client whether the stream is
healthy and picks its re-check grid accordingly:

  stream healthy -> re-check every 0.25s (reads are free; a command that
                    lands in a second confirms in about a second, not on
                    the next 2s tick)
  REST fallback  -> the 2s grid stands, so the dump count NEVER grows

The PATIENCE is unchanged and honest either way: a slow driver still
gets its full _VERIFY_WAIT before any mismatch is called, and the
still-unconfirmed note still orders the model to investigate, not
conclude.

DRIVEN — the real t_verify with a fake clock and a fake client:
 1. stream healthy + the device confirms at ~0.5s -> verify returns in
    well under 2s, all_pass
 2. no stream -> the first re-check is not before the 2s grid, and the
    total snapshot count stays within the old bound (REST cost can
    never grow)
 3. stream healthy + never confirms -> still bounded by _VERIFY_WAIT,
    and the investigate-don't-conclude note still rides
 4. off/standby equivalence unchanged (regression guard)
"""
import os
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import assist                                        # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


class FakeTime:
    now = 0.0

    @classmethod
    def time(cls):
        return cls.now

    @classmethod
    def sleep(cls, d):
        cls.now += d


assist.time = FakeTime

EID = "media_player.tv"


class Stream:
    def healthy(self):
        return True


class Client:
    def __init__(self, stream=False, flip_at=None):
        self.stream = Stream() if stream else None
        self.flip_at = flip_at
        self.state = "on"
        self.calls = 0

    def snapshot(self, ids):
        self.calls += 1
        if self.flip_at is not None and FakeTime.now >= self.flip_at:
            self.state = "off"
        return {EID: {"state": self.state, "attributes": {}}}


def runner(client):
    r = object.__new__(assist.ToolRunner)
    r.client = client
    r.actions = []
    return r


def verify(client, expect="off"):
    FakeTime.now = 0.0
    return runner(client).t_verify(
        {"checks": [{"entity_id": EID, "expect_state": expect}]})


# 1 · stream healthy, confirms at 0.5s: fast, all_pass
c = Client(stream=True, flip_at=0.5)
out = verify(c)
check("stream healthy: a device confirming at ~0.5s verifies in under 2s",
      out.get("all_pass") is True and FakeTime.now < 2.0,
      True)

# 2 · no stream: the 2s grid stands and the dump count never grows
c = Client(stream=False, flip_at=0.5)
out = verify(c)
check("REST fallback: the first re-check waits for the 2s grid",
      out.get("all_pass") is True and 2.0 <= FakeTime.now <= 4.0)
c = Client(stream=False, flip_at=None)
c.state = "on"                                   # never confirms
out = verify(c)
check("REST fallback, never confirms: snapshot count stays within the old "
      "bound (got %d)" % c.calls, c.calls <= 10)

# 3 · stream healthy, never confirms: bounded patience + the honest note
c = Client(stream=True, flip_at=None)
out = verify(c)
check("stream healthy, never confirms: still bounded by _VERIFY_WAIT",
      FakeTime.now <= assist.ToolRunner._VERIFY_WAIT + 3)
check("  …and the investigate-don't-conclude note still rides",
      "investigate" in str(out.get("note", "")).lower())
check("  …and the mismatch is reported, not hidden",
      out.get("all_pass"), False)

# 4 · off/standby equivalence unchanged
c = Client(stream=True)
c.state = "standby"
out = verify(c, expect="off")
check("off vs standby is still never a failure", out.get("all_pass"), True)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

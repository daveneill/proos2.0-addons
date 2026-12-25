"""The registries are HEARD, not polled — and the cache cannot lie.
Run: python3 tests/registry_epoch_bench.py

19 Aug 2026, register 242. FOUND BY READING DAVE'S LIVE BOX, not by
guessing: the Supervisor's own log showed **three full websocket
connections — connect, upgrade, auth, one command, close — every two
seconds, steadily.** ~90 a minute. Around 130,000 a day. All three are
ctlbridge's 2-second sweep re-reading the AREA, DEVICE and ENTITY
registries — lists that change when an installer renames a room.

Stage 1's opening paragraph is about exactly this pattern: *"the websocket
HA uses to push every change in under a second was opened for one command
at a time and closed."* It fixed STATE. It left the REGISTRIES behind.

A CACHE IS A CLAIM ABOUT THE WORLD, so this is driven against a fake
platform speaking real frames, and the claims are the honesty rules:

 1. two reads in one sweep cost ONE round trip, not two
 2. THE PLATFORM'S OWN WORD DROPS IT — an area_registry_updated event and
    the next read goes back on the wire
 3. …and each registry is dropped independently of the others? NO — one
    counter, all three dropped, because a device move changes what an
    area read means. Pinned so the choice is deliberate.
 4. OUR OWN WRITE DROPS IT IMMEDIATELY, without waiting to be told: a
    rename through Core must never be followed by the list from before it
 5. A CACHE THAT WENT UNWATCHABLE IS NOT SERVED — the stream was healthy,
    we cached, then it lost the subscriptions. The entry stays put.
 6. NO STREAM, NO CACHE. Down, unseeded, stale, or unable to subscribe to
    the registry events -> every call reads live, exactly as before.
    A cache whose invalidation channel is dead must not serve.
 7. a reconnect is a new epoch — a reconnected cache is never a stale one
 8. a refused registry subscription does NOT kill the stream; state is
    what it exists for. It says so and stops anyone caching.
"""
import os
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import live_ha                                       # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


class Stream:
    """Stands in for HaStream with the two things a cache may ask it."""

    def __init__(self, watched=True, gen=1):
        self._watched, self._gen = watched, gen

    def registry_watched(self):
        return self._watched

    def registry_generation(self):
        return self._gen

    def bump(self):                       # the platform said a registry changed
        self._gen += 1


class Broken(Stream):
    def registry_watched(self):
        raise RuntimeError("stream exploded")


CALLS = []


def fake_ws(base, token, cmd, timeout=None, **kw):
    CALLS.append(cmd)
    return [{"area_id": "office", "name": "Office", "n": len(CALLS)}]


def client(stream):
    live_ha._WRITE_GEN[0] = 0
    del CALLS[:]
    c = live_ha.RestHAClient("home", "http://x", "tok")
    c.stream = stream
    return c


# The real ws_command is replaced for every case below — this bench is
# about WHEN we go on the wire, and how often.
import proos.ha_ws as _hw                                       # noqa: E402
_hw.ws_command = fake_ws

# ── 1 · a sweep pays once ────────────────────────────────────────────────
c = client(Stream())
a1 = c.area_registry()
a2 = c.area_registry()
check("two reads in one sweep cost ONE round trip", len(CALLS), 1)
check("  …and the second read is the same answer, not an empty one", a2, a1)
c.device_registry()
c.entity_registry()
c.device_registry()
c.entity_registry()
check("all three registries cache, so a sweep costs 3 and not 6",
      len(CALLS), 3)

# ── 2-3 · the platform's own word drops it ───────────────────────────────
c.stream.bump()
c.area_registry()
check("the platform saying a registry changed puts the next read on the wire",
      len(CALLS), 4)
c.device_registry()
c.entity_registry()
check("  …and it drops ALL THREE, not just the one that moved",
      len(CALLS), 6)
c.area_registry()
check("  …then it settles again", len(CALLS), 6)

# ── 4 · our OWN write drops it, without waiting to be told ───────────────
c = client(Stream())
c.area_registry()
check("cached", len(CALLS), 1)
live_ha.registry_written()            # Core renamed a room
c.area_registry()
check("OUR OWN rename is never followed by the list from before it",
      len(CALLS), 2)

# The three writes RestHAClient makes itself must each do this. Driven,
# because a write that forgets is invisible until a room reads wrong.
for label, call in (
        ("enabling an entity", lambda x: x.enable_entity("light.a")),
        ("moving an entity", lambda x: x.set_entity_area("light.a", "office")),
        ("moving a device", lambda x: x.set_device_area("dev1", "office"))):
    c = client(Stream())
    c.area_registry()
    before = len(CALLS)
    call(c)
    c.area_registry()
    check("%s drops the cache" % label, len(CALLS) > before + 1, True)

# ── 5 · A CACHE THAT WENT UNWATCHABLE IS NOT SERVED ─────────────────────
# The stream was healthy, we cached, and then it lost the registry
# subscriptions (a reconnect against an older platform). The entry is
# still sitting there. It must NOT be served — we can no longer be told
# about a rename, so we no longer know anything.
class Losable(Stream):
    pass


ls = Losable()
c = client(ls)
c.area_registry()
check("cached while the stream was watching", len(CALLS), 1)
ls._watched = False
c.area_registry()
c.area_registry()
check("once we can no longer be told about a rename, the entry is not served",
      len(CALLS), 3)

# ── 6 · no stream, no cache ──────────────────────────────────────────────
for label, s in (("there is no stream at all", None),
                 ("the stream cannot watch the registries", Stream(watched=False)),
                 ("the stream is broken", Broken())):
    c = client(s)
    c.area_registry()
    c.area_registry()
    c.area_registry()
    check("%s -> every read goes live, exactly as before" % label,
          len(CALLS), 3)

# ── 7 · a reconnect is a new epoch ───────────────────────────────────────
# Driven through the REAL HaStream: a fresh session must bump the
# generation, so nothing cached against the old one can be served.
from proos.ha_stream import HaStream                            # noqa: E402
hs = HaStream("http://x", "tok")
check("a stream that has never connected watches nothing",
      hs.registry_watched(), False)
# A mutation survived the first spelling of the next one: it bumped the
# counter BY HAND and then checked the counter went up, which tests this
# bench's arithmetic and nothing else. The bump must be IN the connect
# sequence, beside the subscriptions it makes valid.
check("a new session bumps the epoch, in the connect sequence itself",
      "self._reg_gen += 1\n            self._reg_watch = True" in
      open(os.path.join(HERE, "..", "proos", "ha_stream.py"),
           encoding="utf-8").read(), True)
# …and the REAL registry_watched must refuse to vouch while unhealthy —
# subscribed-but-unseeded is not knowing. (Another survivor: the fakes
# above override this method, so the real one was never run.)
hs._reg_watch = True
check("subscribed but not connected still watches NOTHING",
      hs.registry_watched(), False)
hs._connected = True
check("  …connected but unseeded, still nothing", hs.registry_watched(), False)
hs._seeded = True
import time as _t                                               # noqa: E402
hs._last_rx = _t.time()
check("  …connected, seeded and alive — NOW it may be trusted",
      hs.registry_watched(), True)
hs._last_rx = _t.time() - 10_000
check("  …and a stream gone silent stops vouching",
      hs.registry_watched(), False)

# ── 8 · the wiring itself, read from the source ─────────────────────────
SRC = open(os.path.join(HERE, "..", "proos", "ha_stream.py"),
           encoding="utf-8").read()
# COUNTED, NOT SPOTTED. A mutation swapped the area subscription for
# state_changed and survived: these three words also appear in the event
# ROUTER and in the commentary, so "is it in the file" proved nothing.
# Pinned inside the subscribe block itself.
_SUB = SRC[SRC.find("self._reg_watch = True"):]
_SUB = _SUB[:_SUB.find("pending_events = []")]
check("the subscribe block was found", len(_SUB) > 100, True)
for _i, et in ((3, "area_registry_updated"), (4, "device_registry_updated"),
               (5, "entity_registry_updated")):
    check("the stream SUBSCRIBES to %s, on its own id" % et,
          ("(%d, \"%s\")" % (_i, et)) in _SUB, True)
check("  …and nothing else has been slipped into those three ids",
      _SUB.count("_registry_updated"), 3)
check("  …on the SAME connection, so this costs no extra sockets",
      SRC.count("socket.create_connection"), 1)
check("a refused registry subscription does NOT kill the stream",
      'm.get("id") in (3, 4, 5) and not m.get("success", True)' in SRC
      and "self._reg_watch = False" in SRC, True)
check("  …and it SAYS the registries will be read live every time",
      "registries will be read live every time" in SRC, True)
check("state events are still routed exactly as before",
      'if seeded:\n                        self._apply(data)' in SRC, True)

# ── the choke point: every OTHER writer goes through _ws_call ───────────
SRV = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
_ad = SRV[SRV.find("def _ws_call("):]
_ad = _ad[:_ad.find("def _reload_entry(")]
check("the shared adapter drops the cache on a registry WRITE",
      'if "_registry/" in msg_type and not msg_type.endswith("/list")' in _ad,
      True)
check("  …and a /list is a READ, which must not bump it",
      'not msg_type.endswith("/list")' in _ad, True)
check("  …and a broken import can never break a write",
      "except Exception:" in _ad, True)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

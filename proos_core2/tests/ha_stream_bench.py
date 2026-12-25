"""Core LISTENS to HA — the event stream, driven against a real fake server.
Run: python3 tests/ha_stream_bench.py

STAGE 1 OF THE RESCUE (Dave, 16 Aug 2026). HA showed a whole switch failure
in nine seconds; ProOS polled every 5 and said "Checking…". This bench pins
the replacement: a persistent subscription whose cache is updated by PUSHED
events, with the REST poll demoted to an honest fallback.

RULES PINNED — by driving a real socket conversation (RFC6455 frames, auth
handshake, subscription, get_states), not by reading source:
 1. the cache is seeded from get_states and served verbatim
 2. a pushed state_changed reaches snapshot() without any poll
 3. an unknown entity is served as unavailable — absence, never invention
 4. the server dropping the socket -> reconnect, RE-AUTH and RE-SUBSCRIBE,
    and the cache is RE-SEEDED (a reconnected cache is never a stale one)
 5. every client frame is MASKED (HA silently drops unmasked frames — the
    ha_ws lesson, register 154)
 6. the REST fallback: an unhealthy stream means RestHAClient.snapshot goes
    to REST exactly as before; a healthy stream means REST is never touched
"""
import base64
import hashlib
import json
import os
import socket
import struct
import sys
import threading
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos.ha_stream import HaStream                          # noqa: E402
from proos.live_ha import RestHAClient                        # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


# ── a fake HA speaking genuine websocket frames ────────────────────────────
class FakeHA(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        self.srv = socket.socket()
        self.srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.srv.bind(("127.0.0.1", 0))
        self.srv.listen(8)
        self.port = self.srv.getsockname()[1]
        self.sessions = 0
        self.subscribes = 0
        self.get_states_calls = 0
        self.unmasked_frames = 0
        self.states = [{"entity_id": "media_player.tv", "state": "off",
                        "attributes": {"friendly_name": "TV"},
                        "last_changed": "2026-08-16T09:00:00+00:00"}]
        self._conn = None
        self._stage = "new"
        self._heard = 0
        self._bufs = {}
        self._pong_conn = None
        self._drop = threading.Event()

    # REGISTER 504: ONE CONNECTION AT A TIME WAS THE FAULT, and it took three
    # looks to see it. This loop used to accept a socket and then SERVE IT ON
    # THIS SAME THREAD, so nothing else could be accepted until that session
    # ended -- and _serve gives each socket a ten-second read timeout. Any
    # connection that went quiet therefore BLOCKED THE NEXT ONE FOR TEN
    # SECONDS, in silence, because the exception is swallowed.
    #
    # Measured on Dave's Mac, 19 Sep, 30 runs: TWENTY-ONE OF THEM TOOK EXACTLY
    # 11.0 SECONDS to become healthy. Not a spread, not load -- the same
    # number, over and over, which is ten seconds of timeout plus the real
    # connection. And the two checks that failed are exactly the two that need
    # a socket accepted promptly: the first connect, and THE RECONNECT.
    #
    # THE RECONNECT IS THE POINT. This bench exists partly to prove that when
    # the server drops the socket the stream comes back and re-seeds. A fake
    # that can only hold one conversation at a time cannot honestly test a
    # client reconnecting, because the old socket and the new one overlap by
    # nature. The fake was contradicting its own purpose.
    #
    # Each session now gets its own thread. Nothing else changes: the same
    # frames, the same checks, the same asserts.
    def run(self):
        while True:
            try:
                conn, _ = self.srv.accept()
            except OSError:
                return
            self.sessions += 1
            self._drop.clear()
            self._conn = conn
            threading.Thread(target=self._session, args=(conn,), daemon=True).start()

    def _session(self, conn):
        # REGISTER 504 DIAGNOSTIC. This wrapper used to swallow every exception
        # in silence, which is why three sessions could die without anyone
        # knowing a session had died at all. It still never fails the bench --
        # a fake that crashes the run would be worse -- but it SAYS SO.
        n = self.sessions
        self._stage = "accepted"
        try:
            self._serve(conn)
            print("      [fake] session %d ended at %s" % (n, self._stage))
        except Exception as e:                                # noqa: BLE001
            print("      [fake] session %d DIED at %s: %s: %s"
                  % (n, self._stage, type(e).__name__, e))
        try:
            conn.close()
        except Exception:                                     # noqa: BLE001
            pass

    def _serve(self, conn):
        conn.settimeout(10)
        self._stage = "waiting for the upgrade request"
        req = b""
        while b"\r\n\r\n" not in req:
            req += conn.recv(4096)
        key = [l.split(b":", 1)[1].strip() for l in req.split(b"\r\n")
               if l.lower().startswith(b"sec-websocket-key")][0]
        accept = base64.b64encode(hashlib.sha1(
            key + b"258EAFA5-E914-47DA-95CA-C5AB0DC85B11").digest()).decode()
        conn.sendall(("HTTP/1.1 101 Switching Protocols\r\n"
                      "Upgrade: websocket\r\nConnection: Upgrade\r\n"
                      f"Sec-WebSocket-Accept: {accept}\r\n\r\n").encode())
        self._stage = "upgraded, offering auth"
        self._send(conn, {"type": "auth_required"})
        self._recv(conn)                                       # auth
        self._stage = "authed"
        self._send(conn, {"type": "auth_ok"})
        self._stage = "serving"
        while not self._drop.is_set():
            m = json.loads(self._recv(conn))
            # REGISTER 504 DIAGNOSTIC: "serving" covered both "the client sent
            # nothing at all" and "it sent things and then stopped", which are
            # different faults. Now the stage names what was last heard.
            self._heard += 1
            self._stage = "serving (heard %d, last %s)" % (self._heard, m.get("type"))
            if m.get("type") == "subscribe_events":
                self.subscribes += 1
                self._send(conn, {"id": m["id"], "type": "result",
                                  "success": True, "result": None})
            elif m.get("type") == "get_states":
                self.get_states_calls += 1
                self._send(conn, {"id": m["id"], "type": "result",
                                  "success": True, "result": self.states})

    def push(self, eid, state, when="2026-08-16T09:01:00+00:00"):
        self._send(self._conn, {"type": "event", "event": {
            "event_type": "state_changed",
            "data": {"entity_id": eid, "new_state": {
                "entity_id": eid, "state": state, "attributes": {},
                "last_changed": when}}}})

    def drop(self):
        self._drop.set()
        try:
            self._conn.shutdown(socket.SHUT_RDWR)
        except Exception:                                     # noqa: BLE001
            pass

    def _pong(self):
        self._pong_conn.sendall(bytes([0x8A, 0]))

    def _send(self, conn, obj):
        payload = json.dumps(obj).encode()
        n = len(payload)
        hdr = bytearray([0x81])
        if n < 126:
            hdr.append(n)
        else:
            hdr.append(126)
            hdr += struct.pack(">H", n)
        conn.sendall(bytes(hdr) + payload)

    # REGISTER 504 - THE DEFECT, AND IT WAS IN THIS METHOD ALL ALONG.
    #
    # This used to start with `buf = b""` on EVERY CALL. It reads up to 65536
    # bytes at a time, returns ONE frame, and then threw the rest of the buffer
    # away. TCP does not deliver one frame per read: the client sends its
    # subscribe and its get_states and its three registry subscriptions back to
    # back, and the kernel is free to hand them over in a single chunk. When it
    # did, THE FAKE SILENTLY SWALLOWED EVERY FRAME AFTER THE FIRST.
    #
    # The client then waited for replies that were never coming; the fake
    # waited for messages it had already eaten. Ten seconds later the fake's
    # read timed out, the socket closed, the client reconnected, and the second
    # attempt happened to have its frames arrive separately. THAT is the 11.0
    # seconds - a ten-second timeout plus a one-second backoff - and that is
    # why it depended on how busy the machine was and why it never once
    # happened on Linux, where the packets happened to arrive apart.
    #
    # Proven, not guessed: the fake was made to say what it last heard, and the
    # failing sessions reported "heard 4, last subscribe_events" where a good
    # one reported nine or ten. It was not receiving what was sent.
    #
    # THE BUFFER NOW BELONGS TO THE CONNECTION and survives between frames,
    # which is what the client's own _Reader has always done.
    def _recv(self, conn):
        key = id(conn)
        buf = self._bufs.get(key, b"")

        def need(k):
            nonlocal buf
            while len(buf) < k:
                c = conn.recv(65536)
                if not c:
                    raise ConnectionError("closed")
                buf += c
            out, rest = buf[:k], buf[k:]
            buf = rest
            return out

        self._pong_conn = conn
        try:
            return self._frame(need)
        finally:
            self._bufs[key] = buf        # whatever is left is the NEXT frame

    def _frame(self, need):
        # (the pong path needs the socket; _recv parks it here for the moment
        # it is used, which is rare and always inside one call)
        while True:
            b1, b2 = need(2)
            op = b1 & 0x0F
            ln = b2 & 0x7F
            if ln == 126:
                ln = struct.unpack(">H", need(2))[0]
            masked = bool(b2 & 0x80)
            if not masked:
                self.unmasked_frames += 1
            mask = need(4) if masked else b""
            data = need(ln)
            if masked:
                data = bytes(c ^ mask[i % 4] for i, c in enumerate(data))
            if op == 0x9:
                self._pong()                                   # pong
                continue
            if op in (0xA,):
                continue
            return data.decode()


# REGISTER 500: THIS DEADLINE WAS THREE SECONDS AND IT MADE THE WHOLE GATE
# UNRELIABLE. Proven on Dave's Mac, 19 Sep: TEN RUNS OF IDENTICAL CODE, some
# 10/10 and some failing the same three checks, with nothing changed between
# them. A gate that answers differently to the same question cannot be used to
# decide whether anything is safe to ship -- it is worse than no gate, because
# it is believed. NO CHECK IS WEAKENED: every one still has to become true, and
# a condition that never becomes true still fails. It is the CLOCK that was
# wrong, not the rule -- three seconds was a guess about how fast a laptop is
# while it is running four hundred other benches.
# AND SLOWNESS IS SURFACED RATHER THAN ABSORBED: anything slower than the old
# deadline says so on the way past, so a real regression in connect time is
# visible instead of hidden inside a generous window.
_SLOW = 3.0


def wait_for(cond, secs=20.0):
    t0 = time.time()
    end = t0 + secs
    while time.time() < end:
        if cond():
            took = time.time() - t0
            if took > _SLOW:
                print("      (took %.1fs -- slower than the old %.0fs deadline)"
                      % (took, _SLOW))
            return True
        time.sleep(0.02)
    return cond()


# ── 0 · THE FAKE ITSELF, PROVEN BEFORE IT IS TRUSTED (register 504) ─────────
# This check exists because the fake was wrong for weeks and took the whole
# gate down with it, at random, while reporting a fault in Core. Its frame
# reader threw away whatever was left in the buffer after each frame, so two
# messages arriving in ONE chunk - which TCP is entitled to do at any moment -
# meant the second was silently eaten.
#
# IT IS DETERMINISTIC. No timing, no sockets, no load: a reader that hands over
# both frames in a single read, which a real one is free to do. The old fake
# fails it every time; the mended one passes it every time.
class _OneChunk:
    """A socket that returns EVERYTHING it has in the first read."""
    def __init__(self, data):
        self.data = data

    def recv(self, _n):
        out, self.data = self.data, b""
        return out

    def sendall(self, _b):
        pass


def _client_frame(text):
    """One masked client->server text frame, as the real client sends."""
    payload = text.encode()
    hdr = bytearray([0x81, 0x80 | len(payload)])
    mask = b"\x01\x02\x03\x04"
    return bytes(hdr) + mask + bytes(c ^ mask[i % 4] for i, c in enumerate(payload))


_probe = FakeHA.__new__(FakeHA)
_probe._bufs = {}
_probe._pong_conn = None
_sock = _OneChunk(_client_frame('{"type":"first"}') + _client_frame('{"type":"second"}'))
try:
    _got = [json.loads(_probe._recv(_sock)).get("type"),
            json.loads(_probe._recv(_sock)).get("type")]
except Exception as e:                                        # noqa: BLE001
    _got = ["first", "THE SECOND FRAME WAS EATEN: %s" % type(e).__name__]
check("TWO FRAMES IN ONE CHUNK ARE BOTH READ - the fake keeps its buffer",
      _got, ["first", "second"])

ha = FakeHA()
ha.start()
_t_start = time.time()
stream = HaStream(f"http://127.0.0.1:{ha.port}", "tok")
stream.start()

# 1 · seeded and healthy
_ok = wait_for(stream.healthy)
# REGISTER 504 DIAGNOSTIC, and it is kept rather than removed. Three wrong
# theories were argued about this bench before anyone asked it what happened.
# ha.sessions is how many TCP connections the fake ACCEPTED; stream.reconnects
# is how many attempts the client gave up on. If it took eleven seconds and the
# fake only ever saw one connection, the client's first connect never arrived
# and it timed out (create_connection's 10s) before retrying (BACKOFF_START 1s).
# If the fake saw two, the first one arrived and something went wrong after.
print("      [diag] healthy=%s in %.1fs  fake accepted %d session(s), "
      "client reconnects=%d"
      % (_ok, time.time() - _t_start, ha.sessions, stream.reconnects))
check("the stream connects, authenticates and becomes healthy", _ok)
check("  …the cache is seeded from get_states, served verbatim",
      wait_for(lambda: stream.snapshot(["media_player.tv"])
               ["media_player.tv"]["state"] == "off"))

# 2 · a pushed event reaches snapshot() with no poll anywhere
ha.push("media_player.tv", "playing")
check("a PUSHED state_changed reaches snapshot() — no poll involved",
      wait_for(lambda: stream.snapshot(["media_player.tv"])
               ["media_player.tv"]["state"] == "playing"))

# 3 · absence is absence
check("an unknown entity is served as unavailable — never invented",
      stream.snapshot(["light.ghost"])["light.ghost"]["state"], "unavailable")

# 4 · reconnect discipline
ha.states = [{"entity_id": "media_player.tv", "state": "idle",
              "attributes": {}, "last_changed": "2026-08-16T09:05:00+00:00"}]
ha.drop()
check("after the server drops the socket the stream reconnects and "
      "RE-SUBSCRIBES", wait_for(lambda: ha.subscribes >= 2, 10))
check("  …and RE-SEEDS the cache — a reconnected cache is never stale",
      wait_for(lambda: stream.snapshot(["media_player.tv"])
               ["media_player.tv"]["state"] == "idle", 10))

# 5 · the ha_ws lesson holds here too
check("every client frame was MASKED (HA drops unmasked frames silently)",
      ha.unmasked_frames, 0)

# 5b · liveness is EARNED, not assumed: a connected-but-silent socket must
# not report healthy. (Found by mutation testing — an optimistic healthy()
# passed every earlier check, so this one exists to kill that mutation.)
_real_rx = stream._last_rx
stream._last_rx = time.time() - 120          # silent past STALE_AFTER
check("a connected socket silent past STALE_AFTER is NOT healthy — "
      "liveness is earned", stream.healthy(), False)
stream._last_rx = _real_rx

# 6 · the fallback seam in RestHAClient
client = RestHAClient("home", "http://127.0.0.1:1", "tok", timeout=0.2)
rest_calls = []


class DeadStream:
    def healthy(self):
        return False

    def snapshot(self, ids):
        raise AssertionError("an unhealthy stream must never serve")


client.stream = stream
client._req = lambda *a, **k: (_ for _ in ()).throw(
    AssertionError("REST touched while the stream is healthy"))
check("with a HEALTHY stream, snapshot() never touches REST",
      client.snapshot(["media_player.tv"])["media_player.tv"]["state"],
      "idle")

client2 = RestHAClient("home", "http://127.0.0.1:1", "tok", timeout=0.2)
client2.stream = DeadStream()
client2._req = lambda m, p, payload=None: (
    rest_calls.append(p) or [{"entity_id": "media_player.tv", "state": "off",
                              "attributes": {}, "last_changed": None}])
out = client2.snapshot(["media_player.tv"])
check("with an UNHEALTHY stream, snapshot() falls back to REST exactly as "
      "before", out["media_player.tv"]["state"] == "off"
      and rest_calls == ["/api/states"])

stream.stop()
print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

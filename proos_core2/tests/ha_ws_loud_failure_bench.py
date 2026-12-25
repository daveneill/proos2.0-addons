"""The socket that must never lie quietly. Run: python3 tests/ha_ws_loud_failure_bench.py

AUDIT FINDING G-6 (15 Aug 2026). `ha_ws.py` is 204 lines carrying EVERY
WebSocket registry read and write in the product — areas, devices, entities,
registry updates, and since register 148 the config-entry lookup the witness
self-repair depends on. **No bench named it.**

That matters more than "one more untested file", because this module sits at the
root of the fault this codebase has now hit four separate times:

    register 143  a blind coverage guard read an empty answer as a real one
    register 148  the REST config-entry index returned [] instead of an error,
                  so the self-heal reported "no provider" on a box whose UniFi
                  entry was loaded — and the fix was to route it through HERE
    register 151  classify() judged sourcehood against an empty source list
    finding A-6   a tracker saying "I don't know" is read as "the device is gone"

Every one is the same shape: **an empty answer read as a real answer.** Routing
the config-entry read through `ws_command` was the fix for 148 — which makes
"does `ws_command` fail LOUDLY" a load-bearing assumption that nothing checked.

THIS BENCH DRIVES THE REAL `ws_command` against a fake socket that speaks real
RFC6455 frames. No source text is read. It plays HA back at the module: the HTTP
upgrade, the auth handshake, ping frames, fragmented delivery, and every way the
server can say no.

WHAT IT PROVES
--------------
 1. the happy path works at all — 101, auth_required, auth_ok, result
 2. the client frames are MASKED and well-formed (the server rejects unmasked
    client frames; a silent framing regression would look like a hang)
 3. an upgrade that is not 101            -> RAISES  (never returns empty)
 4. auth_invalid                          -> RAISES  (never returns empty)
 5. success:false                         -> RAISES, carrying HA's own error
 6. the server closing mid-conversation   -> RAISES
 7. ping frames are skipped, not mistaken for the answer
 8. a message for a DIFFERENT id is ignored — the answer is the one we asked for
 9. the socket is CLOSED on every path, success or failure (no fd leak in a
    process that runs for months)
10. an empty registry answers [] — because HA SAID so, which is the one case
    where empty is the truth
"""
import json
import os
import struct
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))

from proos import ha_ws  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


def raises(name, fn, expect_in=None):
    """The whole point of this bench: it must RAISE, not return."""
    global PASS
    try:
        out = fn()
    except Exception as e:                                       # noqa: BLE001
        if expect_in and expect_in.lower() not in str(e).lower():
            FAIL.append(name)
            print("FAIL  " + name + "  raised, but %r not in %r"
                  % (expect_in, str(e)))
            return
        PASS += 1
        print("PASS  " + name + "  (raised: %s)" % str(e)[:60])
        return
    FAIL.append(name)
    print("FAIL  " + name + "  RETURNED %r instead of raising" % (out,))


# ── a fake socket that actually speaks RFC6455 back ────────────────────────
def _server_frame(text):
    """One UNMASKED server text frame — what HA really puts on the wire."""
    p = text.encode()
    h = bytearray([0x81])
    if len(p) < 126:
        h.append(len(p))
    elif len(p) < 65536:
        h.append(126)
        h += struct.pack(">H", len(p))
    else:
        h.append(127)
        h += struct.pack(">Q", len(p))
    return bytes(h) + p


def _ctl_frame(opcode, payload=b""):
    return bytes([0x80 | opcode, len(payload)]) + payload


class FakeSock:
    """Scripted HA. `status` is the upgrade line; `msgs` are pushed after it.
    Records every client frame, unmasked, so the bench can read what was sent."""

    def __init__(self, msgs, status="HTTP/1.1 101 Switching Protocols",
                 close_after=None, chunk=None):
        self.out = b""                     # queued server bytes
        self.sent = []                     # decoded client messages
        self.raw_sent = []                 # raw client frames
        self.closed = False
        self._status = status
        self._msgs = list(msgs)
        self._handshook = False
        self._close_after = close_after    # frames delivered before EOF
        self._delivered = 0
        self._chunk = chunk                # deliver in N-byte pieces if set

    # -- client -> server
    def sendall(self, data):
        if not self._handshook and data.startswith(b"GET "):
            self._handshook = True
            self.out += (self._status + "\r\n"
                         "Upgrade: websocket\r\n"
                         "Connection: Upgrade\r\n\r\n").encode()
            self._pump()
            return
        self.raw_sent.append(data)
        # decode a masked client text frame
        b2 = data[1]
        ln = b2 & 0x7F
        i = 2
        if ln == 126:
            ln = struct.unpack(">H", data[2:4])[0]
            i = 4
        elif ln == 127:
            ln = struct.unpack(">Q", data[2:10])[0]
            i = 10
        masked = bool(b2 & 0x80)
        mask = data[i:i + 4] if masked else b""
        i += 4 if masked else 0
        body = data[i:i + ln]
        if masked:
            body = bytes(c ^ mask[k % 4] for k, c in enumerate(body))
        try:
            self.sent.append(json.loads(body.decode()))
        except Exception:                                        # noqa: BLE001
            self.sent.append(body)
        self._pump()

    def _pump(self):
        while self._msgs:
            if (self._close_after is not None
                    and self._delivered >= self._close_after):
                return
            m = self._msgs.pop(0)
            if isinstance(m, tuple):            # ("ping", b"") control frame
                self.out += _ctl_frame({"ping": 0x9, "pong": 0xA,
                                        "close": 0x8}[m[0]], m[1])
            else:
                self.out += _server_frame(json.dumps(m))
            self._delivered += 1
            if m and not isinstance(m, tuple) and m.get("_pause"):
                return
            # deliver exactly one message per client turn after the handshake
            if self._handshook and self.sent:
                return

    # -- server -> client
    def recv(self, n):
        if not self.out:
            return b""                    # EOF: the module must treat as closed
        take = min(n, self._chunk or n)
        out, self.out = self.out[:take], self.out[take:]
        return out

    def settimeout(self, t):
        pass

    def close(self):
        self.closed = True


def drive(msgs, **kw):
    """Run the REAL ws_command against a scripted HA. Returns (result, sock)."""
    sock = FakeSock(msgs, **kw)
    orig = ha_ws.socket.create_connection
    ha_ws.socket.create_connection = lambda *a, **k: sock
    try:
        r = ha_ws.ws_command("http://supervisor/core", "TKN",
                             "config/area_registry/list")
        return r, sock
    finally:
        ha_ws.socket.create_connection = orig


def drive_err(msgs, **kw):
    """Same, but hands back a callable so `raises()` can run it. The patch is
    installed INSIDE the closure — installing it here and restoring on the way
    out would leave the closure talking to a real socket (which is exactly what
    happened the first time this bench was run: five checks 'raised', but with
    a DNS error, proving nothing)."""
    sock = FakeSock(msgs, **kw)

    def go():
        orig = ha_ws.socket.create_connection
        ha_ws.socket.create_connection = lambda *a, **k: sock
        try:
            return ha_ws.ws_command("http://supervisor/core", "TKN",
                                    "config/area_registry/list")
        finally:
            ha_ws.socket.create_connection = orig
    return go, sock


AUTH_OK = [{"type": "auth_required", "ha_version": "2026.8"},
           {"type": "auth_ok", "ha_version": "2026.8"}]
AREAS = [{"area_id": "bedroom", "name": "Bedroom"}]


# ── 1 · the happy path ─────────────────────────────────────────────────────
res, sk = drive(AUTH_OK + [{"id": 1, "type": "result", "success": True,
                            "result": AREAS}])
check("the real registry answer comes back intact", res, AREAS)
check("  …and the socket is closed afterwards", sk.closed, True)

# ── 2 · the frames we PUT on the wire are legal ────────────────────────────
check("the auth token is sent when HA asks for it",
      sk.sent[0], {"type": "auth", "access_token": "TKN"})
check("the command carries id 1 and the requested type",
      sk.sent[1], {"id": 1, "type": "config/area_registry/list"})
check("every client frame is MASKED (HA drops unmasked client frames)",
      all(f[1] & 0x80 for f in sk.raw_sent), True)
check("  …and flagged FIN + text opcode",
      all(f[0] == 0x81 for f in sk.raw_sent), True)

# ── 3 · THE WHOLE POINT: every failure RAISES, none returns empty ──────────
fn, _ = drive_err(AUTH_OK, status="HTTP/1.1 401 Unauthorized")
raises("an upgrade that is not 101 RAISES (never returns [])", fn, "upgrade")

fn, _ = drive_err([{"type": "auth_required"},
                   {"type": "auth_invalid", "message": "Invalid access token"}])
raises("auth_invalid RAISES (never returns [])", fn, "auth failed")

fn, _ = drive_err(AUTH_OK + [{"id": 1, "type": "result", "success": False,
                              "error": {"code": "unknown_command",
                                        "message": "no such command"}}])
raises("success:false RAISES, carrying HA's own error", fn, "unknown_command")

fn, _ = drive_err(AUTH_OK, close_after=2)
raises("HA going silent mid-conversation RAISES", fn, "closed")

fn, _ = drive_err(AUTH_OK + [("close", b"")])
raises("a server CLOSE frame RAISES", fn, "closed by server")

# ── 4 · noise on the wire is not an answer ─────────────────────────────────
res, _ = drive(AUTH_OK + [("ping", b""), ("pong", b""),
                          {"id": 1, "type": "result", "success": True,
                           "result": AREAS}])
check("keepalive pings are skipped, never mistaken for the answer", res, AREAS)

res, _ = drive(AUTH_OK + [{"id": 7, "type": "result", "success": True,
                           "result": [{"area_id": "WRONG"}]},
                          {"id": 1, "type": "event", "event": {}},
                          {"id": 1, "type": "result", "success": True,
                           "result": AREAS}])
check("an answer to a DIFFERENT id is ignored — we read our own reply",
      res, AREAS)

# ── 5 · fragmentation must not change the answer ──────────────────────────
res, _ = drive(AUTH_OK + [{"id": 1, "type": "result", "success": True,
                           "result": AREAS}], chunk=3)
check("a frame arriving 3 bytes at a time still reads correctly", res, AREAS)

# ── 6 · the one case where EMPTY is the truth ─────────────────────────────
res, _ = drive(AUTH_OK + [{"id": 1, "type": "result", "success": True,
                           "result": []}])
check("HA saying 'no areas' returns [] — because HA SAID so", res, [])

# ── 7 · the socket is closed on the failure paths too ─────────────────────
sock = FakeSock(AUTH_OK, status="HTTP/1.1 500 Server Error")
_orig = ha_ws.socket.create_connection
ha_ws.socket.create_connection = lambda *a, **k: sock
try:
    try:
        ha_ws.ws_command("http://supervisor/core", "TKN", "x")
    except Exception:                                            # noqa: BLE001
        pass
finally:
    ha_ws.socket.create_connection = _orig
check("a failed command still closes its socket (no fd leak over months)",
      sock.closed, True)

# ── 8 · flow_progress, the other public door, obeys the same law ───────────
sockf = FakeSock([{"type": "auth_required"},
                  {"type": "auth_invalid", "message": "bad token"}])
_orig = ha_ws.socket.create_connection
ha_ws.socket.create_connection = lambda *a, **k: sockf
try:
    raises("flow_progress RAISES on auth failure too",
           lambda: ha_ws.flow_progress("http://supervisor/core", "TKN"),
           "auth failed")
finally:
    ha_ws.socket.create_connection = _orig

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

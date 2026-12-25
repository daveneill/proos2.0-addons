"""A client's voice becomes text — driven against a real fake transcriber.
Run: python3 tests/stt_stream_bench.py

STAGE 6, 19 Aug 2026 (register 240). Dave's ruling, asked and answered
today: **the platform's own cloud transcriber** — the one his box is
already set up for. We read that off the box before offering it rather
than assuming: two pipelines, the preferred one carrying
`stt.home_assistant_cloud` at **en-AU**.

WHY THIS NEEDED NEW CODE. `ha_ws.py` says so in its own first paragraph:
"connect, auth, one command, close". Transcription is not one command. It
is a command, a handler id the server hands back, N binary audio frames,
an empty frame meaning *that is all the audio*, and only then the answer.
Core had no client that could hold that conversation.

DRIVEN — a fake platform speaking genuine RFC6455 frames, not source
reading:
 1. the whole conversation, end to end: run -> handler -> audio -> text
 2. the audio is sent as BINARY frames, MASKED (unmasked frames are
    silently dropped by the platform — the ha_stream lesson, register 154)
 3. EVERY byte arrives, in order, each frame prefixed with the handler id
 4. the terminating empty frame is sent, or the platform waits forever
 5. the engine and language are READ off the run's events, never defaulted
 6. NOTHING IS EVER INVENTED:
      · empty audio in            -> refused before a socket is opened
      · a pipeline with no engine -> named, not guessed at
      · the run refused outright  -> the platform's own reason is repeated
      · an error event            -> its message, verbatim
      · ended with no transcript  -> said plainly
      · heard nothing (text "")   -> returned AS EMPTY, never filled in
"""
import base64
import hashlib
import json
import os
import socket
import struct
import sys
import threading

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import ha_ws                                       # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


class FakePlatform(threading.Thread):
    """Speaks the real `assist_pipeline/run` STT conversation.

    Every knob here exists to drive ONE failure the product can actually
    meet on a client's box, not to make the happy path convenient.
    """

    def __init__(self, text="turn on the lounge", handler=1,
                 refuse=None, no_handler=False, error=None,
                 end_without_text=False, engine="stt.home_assistant_cloud",
                 language="en-AU", bare_metadata=False):
        super().__init__(daemon=True)
        self.srv = socket.socket()
        self.srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.srv.bind(("127.0.0.1", 0))
        self.srv.listen(2)
        self.port = self.srv.getsockname()[1]
        self.text, self.handler = text, handler
        self.refuse, self.no_handler = refuse, no_handler
        self.error, self.end_without_text = error, end_without_text
        self.engine, self.language = engine, language
        self.bare_metadata = bare_metadata
        self.audio = b""                # every byte the client sent
        self.frames = 0                 # binary frames, excluding the ender
        self.ended = False              # the empty "that is all" frame
        self.unmasked = 0               # masking violations, counted
        self.bad_prefix = 0             # frames not carrying the handler id
        self.run_request = None
        self._buf = b""
        self.done = threading.Event()

    def run(self):
        try:
            conn, _ = self.srv.accept()
        except OSError:
            return
        try:
            self._serve(conn)
        except Exception:                                     # noqa: BLE001
            pass
        finally:
            self.done.set()
            try:
                conn.close()
            except Exception:                                 # noqa: BLE001
                pass

    def _serve(self, conn):
        conn.settimeout(10)
        req = b""
        while b"\r\n\r\n" not in req:
            req += conn.recv(4096)
        key = [l.split(b":", 1)[1].strip() for l in req.split(b"\r\n")
               if l.lower().startswith(b"sec-websocket-key")][0]
        accept = base64.b64encode(hashlib.sha1(
            key + b"258EAFA5-E914-47DA-95CA-C5AB0DC85B11").digest()).decode()
        conn.sendall(("HTTP/1.1 101 Switching Protocols\r\n"
                      "Upgrade: websocket\r\nConnection: Upgrade\r\n"
                      "Sec-WebSocket-Accept: %s\r\n\r\n" % accept).encode())
        self._send(conn, {"type": "auth_required"})
        self._recv(conn)
        self._send(conn, {"type": "auth_ok"})

        op, raw = self._recv(conn)
        self.run_request = json.loads(raw)
        rid = self.run_request.get("id")
        if self.refuse is not None:
            self._send(conn, {"id": rid, "type": "result", "success": False,
                              "error": {"code": "not_supported",
                                        "message": self.refuse}})
            return
        self._send(conn, {"id": rid, "type": "result", "success": True,
                          "result": None})
        rd = {} if self.no_handler else {"stt_binary_handler_id": self.handler}
        self._event(conn, rid, "run-start",
                    {"pipeline": "p1", "language": self.language,
                     "runner_data": rd})
        if self.no_handler:
            return
        self._event(conn, rid, "stt-start",
                    {"engine": self.engine,
                     "metadata": ({"format": "wav"} if self.bare_metadata
                                  else {"language": self.language,
                                        "format": "wav"})})
        if self.error is not None:
            self._event(conn, rid, "error", {"code": "stt-provider-error",
                                             "message": self.error})
            # DO NOT HANG UP ON A CLIENT MID-SEND. The first spelling
            # returned here, closing the socket while the client was still
            # pushing 30 kB of audio; the client got a broken pipe and
            # reported THAT instead of the platform's message. The bench
            # was measuring a race, not the behaviour. Drain until the
            # client itself goes away.
            try:
                while True:
                    self._recv(conn)
            except Exception:                                 # noqa: BLE001
                pass
            return
        # read audio until the empty (handler-only) frame
        while True:
            op, data = self._recv(conn)
            if op != 0x2:
                continue
            if data and data[0] != self.handler:
                self.bad_prefix += 1
            if len(data) <= 1:
                self.ended = True
                break
            self.frames += 1
            self.audio += data[1:]
        if self.end_without_text:
            self._event(conn, rid, "run-end", {})
            return
        self._event(conn, rid, "stt-end", {"stt_output": {"text": self.text}})
        self._event(conn, rid, "run-end", {})

    def _event(self, conn, rid, etype, data):
        self._send(conn, {"id": rid, "type": "event",
                          "event": {"type": etype, "data": data}})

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

    def _recv(self, conn):
        # THE BUFFER IS PER-CONNECTION, NOT PER-CALL. The first spelling of
        # this fake kept it local, so when the client's three audio frames
        # arrived in ONE tcp read it served frame 1 and threw the rest
        # away — and the terminating frame with it. The bench hung and the
        # blame looked like the client's. A fake that cannot receive is not
        # a test of anything.
        def need(k):
            while len(self._buf) < k:
                c = conn.recv(65536)
                if not c:
                    raise ConnectionError("closed")
                self._buf += c
            out, self._buf = self._buf[:k], self._buf[k:]
            return out

        while True:
            b1, b2 = need(2)
            op = b1 & 0x0F
            ln = b2 & 0x7F
            if ln == 126:
                ln = struct.unpack(">H", need(2))[0]
            elif ln == 127:
                ln = struct.unpack(">Q", need(8))[0]
            masked = bool(b2 & 0x80)
            if not masked:
                self.unmasked += 1
            mask = need(4) if masked else b""
            data = need(ln) if ln else b""
            if mask:
                data = bytes(c ^ mask[i % 4] for i, c in enumerate(data))
            if op in (0x9, 0xA):
                continue
            return op, data


def url(p):
    return "http://127.0.0.1:%d" % p


def speak(audio, **kw):
    f = FakePlatform(**kw)
    f.start()
    try:
        return ha_ws.stt_transcribe(url(f.port), "tok", audio, timeout=8.0), f
    finally:
        pass


# ── 1 · the whole conversation ────────────────────────────────────────────
AUDIO = bytes(range(256)) * 120                # 30,720 bytes: several frames
out, fake = speak(AUDIO)
fake.done.wait(5)
check("a recording comes back as the words that were said",
      out["text"], "turn on the lounge")

# ── 5 · engine and language are READ, not assumed ────────────────────────
check("the transcriber that did it is named from the run's own event",
      out["engine"], "stt.home_assistant_cloud")
check("  …and so is the language it listened in",
      out["language"], "en-AU")
# TWO MUTATIONS SURVIVED the first spelling of the pair above: hardcoding
# "stt.home_assistant_cloud" and "en-AU" passed, because those are exactly
# what this fake reports. A pin whose expected value is also the plausible
# WRONG value proves nothing. Driven again with a different box's answer —
# a box with a local transcriber listening in French — so a default dies.
_other, f5 = speak(AUDIO, engine="stt.something_else", language="fr-FR")
f5.done.wait(5)
check("  …on a DIFFERENT box, the engine is still read, not assumed",
      _other["engine"], "stt.something_else")
check("  …and so is its language",
      _other["language"], "fr-FR")
# AND A THIRD TIME, because a mutation survived the two above: the language
# is read at TWO points — the run's own start, and the transcriber's
# metadata — and the second was masking the first. A box whose transcriber
# reports no language of its own must still be understood from the run.
_bare, f6 = speak(AUDIO, language="de-DE", bare_metadata=True)
f6.done.wait(5)
check("  …a transcriber that states no language falls back to the RUN's",
      _bare["language"], "de-DE")

# ── 2-4 · the audio actually crossed the wire, intact and masked ─────────
check("EVERY byte of the recording arrived", fake.audio, AUDIO)
check("  …split across several frames, not one giant one",
      fake.frames > 1, True)
check("  …every frame carried the handler id the platform gave us",
      fake.bad_prefix, 0)
check("  …and every client frame was MASKED", fake.unmasked, 0)
check("the 'that is all the audio' frame was sent, so it does not hang",
      fake.ended, True)

# ── the request itself asks for transcription ONLY ───────────────────────
rq = fake.run_request
check("the run asks the platform to stop after transcribing",
      (rq.get("start_stage"), rq.get("end_stage")), ("stt", "stt"))
check("  …and states the audio format it is about to send",
      rq["input"]["sample_rate"], 16000)
check("  …with no pipeline named unless one was chosen",
      "pipeline" in rq, False)

# (A check(True, True) placeholder sat here for one run. A check that
# cannot fail is not a check — the whole point of this suite. Deleted; the
# driven one below is the claim.)
f3 = FakePlatform(text="ok")
f3.start()
ha_ws.stt_transcribe(url(f3.port), "tok", AUDIO, pipeline_id="abc123",
                     timeout=8.0)
f3.done.wait(5)
check("a chosen pipeline is named in the run, and it is the chosen one",
      f3.run_request.get("pipeline"), "abc123")


# ── 6 · NOTHING IS EVER INVENTED ─────────────────────────────────────────
def fails(audio, **kw):
    """Returns the sentence the failure was reported with."""
    try:
        speak(audio, **kw)
        return None
    except ConnectionError as e:
        return str(e)


check("no audio at all is refused before a socket is even opened",
      fails(b""), "no audio was recorded")
check("a pipeline that opened no audio channel is NAMED, not guessed at",
      "no speech-to-text engine set" in (fails(AUDIO, no_handler=True) or ""),
      True)
check("a refused run repeats the platform's OWN reason",
      "pipeline not found" in (fails(AUDIO, refuse="pipeline not found") or ""),
      True)
check("an error event is repeated verbatim",
      "the cloud service is unreachable"
      in (fails(AUDIO, error="the cloud service is unreachable") or ""), True)
check("ending with no transcript is SAID, not filled in",
      "without transcribing anything"
      in (fails(AUDIO, end_without_text=True) or ""), True)

# THE ONE THAT MATTERS MOST. A transcriber that heard nothing returns an
# empty string. That must come back AS EMPTY — a caller can say "I didn't
# catch that". If this ever returns a word, the product has invented
# speech that nobody spoke, which is the worst thing it could do.
_empty, f4 = speak(AUDIO, text="")
f4.done.wait(5)
check("hearing nothing comes back as NOTHING, never as a sentence",
      _empty["text"], "")

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

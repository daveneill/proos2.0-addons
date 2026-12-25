"""TALK GOES THROUGH THE CAMERA'S OFFICIAL TALK SESSION — register 700.
Run: python3 tests/protect_talk_is_the_official_session_bench.py

Dave, 7 Oct 2026: "we need to support the talk back and two-way audio" … "2. B" (build
push-to-talk now) … "Everything needs to support Unifi API not reverse engineered".
Read on his box the same day — the official Protect Integration API's talkback-session
for the Front Door (G6 Pro Entry): {"url": "rtp://192.168.8.176:7004", "codec": "opus",
"samplingRate": 24000, "bitsPerSample": 16}. The Talk button before this opened that
session and sent no sound at all.

RULES DRIVEN (the real proos.protecttalk; the camera and ffmpeg faked):
 1. the encoder command: PCM in at the camera's rate, the camera's codec out, RTP to its address
 2. an address that is not rtp://host:port, or a codec ProOS cannot send, is refused (nothing spawned)
 3. start asks the camera through client.talkback (the official session) and hands back its rate
 4. audio is written straight into the encoder; an ended session says so
 5. stop closes the encoder; a second stop is harmless
 6. a session with no audio for IDLE seconds is closed on its own
 7. a broken encoder ends the session with "the camera stopped listening"
 8. no more than MAX_SESSIONS at once; a non-camera id never reaches the camera
 10. (702) every session is RECORDED, without audio: opened, address, codec, slices, bytes, the time to the
     first slice, the longest gap, how it ended (stopped / went quiet / encoder gone), the encoder's last words;
     newest first; only the last LOG_KEEP; served at GET /protect/talk/log
 11. (707) how loud it was: peak, rms and silent slices — numbers only
 9. server.py: the routes check the camera exists and that Talk is turned on for it, and map the
    errors; unifi.talkback is the official integration path; the Dockerfile installs ffmpeg on a
    line of its own that cannot fail the build; the module ships in the zip
"""
from __future__ import annotations

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CORE = os.path.dirname(HERE)
sys.path.insert(0, CORE)
from proos import protecttalk as pt  # noqa: E402

PASS = 0
FAIL = []


def check(name, ok):
    global PASS
    if ok:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


class FakeIn:
    def __init__(self):
        self.data = b""
        self.closed = False
        self.broken = False

    def write(self, b):
        if self.broken:
            raise BrokenPipeError()
        self.data += b

    def flush(self):
        pass

    def close(self):
        self.closed = True


class FakeProc:
    def __init__(self, args):
        self.args = args
        self.stdin = FakeIn()
        self.waited = False

    def wait(self, timeout=None):
        self.waited = True
        return 0

    def kill(self):
        pass


SPAWNED = []


def popen(args, **kw):
    p = FakeProc(args)
    SPAWNED.append(p)
    return p


class Camera:
    def __init__(self, reply):
        self.reply = reply
        self.asked = []

    def talkback(self, cid):
        self.asked.append(cid)
        return self.reply


G6 = {"url": "rtp://192.168.8.176:7004", "codec": "opus", "samplingRate": 24000, "bitsPerSample": 16}
CAM = "65f1c0a1b2c3d4e5f6a7b8c9"

# 1 · the encoder command
a = pt.ffmpeg_args(G6["url"], "opus", 24000)
check("1 · reads 16-bit mono PCM at the camera's rate from the page",
      a[a.index("-f") + 1] == "s16le" and a[a.index("-ar") + 1] == "24000" and a[a.index("-ac") + 1] == "1" and "pipe:0" in a)
check("1 · encodes in the camera's own codec (opus) and sends RTP to the address it gave",
      "libopus" in a and a[-3:] == ["-f", "rtp", "rtp://192.168.8.176:7004"])
check("1 · aac too, if a camera asks for it", "aac" in pt.ffmpeg_args(G6["url"], "aac", 16000))

# 2 · refused before anything is spawned
for bad in ("http://192.168.8.176:7004", "rtp://x.y;rm -rf /:7004", "rtp://192.168.8.176", "", None):
    try:
        pt.ffmpeg_args(bad, "opus", 24000)
        ok = False
    except pt.TalkError as e:
        ok = e.status == 502
    check("2 · an address that is not rtp://host:port is refused: %r" % (bad,), ok)
try:
    pt.ffmpeg_args(G6["url"], "g711", 8000)
    ok = False
except pt.TalkError as e:
    ok = "g711" in e.message
check("2 · a codec ProOS cannot send is refused, by name", ok)
n = len(SPAWNED)
try:
    pt.start(Camera({"url": "file:///etc/passwd", "codec": "opus"}), CAM, popen=popen)
    ok = False
except pt.TalkError:
    ok = True
check("2 · …and start spawns nothing for it", ok and len(SPAWNED) == n)

# 3 · start
cam = Camera(G6)
r = pt.start(cam, CAM, popen=popen)
check("3 · start asks the camera for its talk session (the official API call)", cam.asked == [CAM])
check("3 · and hands the page the session, the camera's rate and codec",
      r["rate"] == 24000 and r["codec"] == "opus" and re.match(r"^[0-9a-f]{16}$", r["session"]) and pt.sessions() == 1)
sid = r["session"]
proc = SPAWNED[-1]

# 4 · audio
pt.audio(sid, b"\x01\x02" * 100)
pt.audio(sid, b"")
check("4 · the page's audio goes straight into the encoder, nothing kept", proc.stdin.data == b"\x01\x02" * 100)
try:
    pt.audio("0000000000000000", b"\x00")
    ok = False
except pt.TalkError as e:
    ok = e.status == 404
check("4 · audio for a session that does not exist: 'that talk session has ended'", ok)

# 5 · stop
check("5 · stop closes the encoder", pt.stop(sid) is True and proc.stdin.closed and proc.waited and pt.sessions() == 0)
check("5 · a second stop is harmless", pt.stop(sid) is False)

# 6 · idle
r = pt.start(Camera(G6), CAM, popen=popen)
p6 = SPAWNED[-1]
import time  # noqa: E402
check("6 · with audio arriving, nothing is closed", pt.reap(time.time() + pt.IDLE - 1) == 0)
check("6 · IDLE seconds of silence closes the session", pt.reap(time.time() + pt.IDLE + 1) == 1 and pt.sessions() == 0)
time.sleep(0.1)
check("6 · …and its encoder", p6.stdin.closed)

# 7 · broken encoder
r = pt.start(Camera(G6), CAM, popen=popen)
SPAWNED[-1].stdin.broken = True
try:
    pt.audio(r["session"], b"\x00\x00")
    ok = False
except pt.TalkError as e:
    ok = e.status == 410 and e.message == "the camera stopped listening"
check("7 · an encoder that went away ends the session and says so", ok and pt.sessions() == 0)

# 8 · limits
sids = [pt.start(Camera(G6), CAM, popen=popen)["session"] for _ in range(pt.MAX_SESSIONS)]
try:
    pt.start(Camera(G6), CAM, popen=popen)
    ok = False
except pt.TalkError as e:
    ok = e.status == 429
check("8 · no more than MAX_SESSIONS at once", ok)
for s in sids:
    pt.stop(s)
c8 = Camera(G6)
try:
    pt.start(c8, "../../etc", popen=popen)
    ok = False
except pt.TalkError as e:
    ok = e.status == 404
check("8 · an id that is not a camera never reaches the camera", ok and c8.asked == [])

# 10 · the record
class ErrPipe:
    def __init__(self, lines):
        self.lines = list(lines)

    def readline(self):
        return self.lines.pop(0) if self.lines else b""


def popen_err(args, **kw):
    p = FakeProc(args)
    p.stderr = ErrPipe([b"[rtp] Connection refused\n"])
    p.poll = lambda: 1
    SPAWNED.append(p)
    return p


pt._log.clear()
r1 = pt.start(Camera(G6), CAM, popen=popen)
pt.audio(r1["session"], b"\x00\x00" * 50)
time.sleep(0.05)
pt.audio(r1["session"], b"\x00\x00" * 50)
pt.stop(r1["session"])
r2 = pt.start(Camera(G6), CAM, popen=popen_err)
time.sleep(0.05)
pt.reap(time.time() + pt.IDLE + 1)
time.sleep(0.1)
lg = pt.log()
a, b = lg[1], lg[0]
check("10 · newest first, one record per session", [x["session"] for x in lg] == [r2["session"], r1["session"]])
check("10 · what arrived: slices, bytes, time to the first slice, the longest gap",
      a["slices"] == 2 and a["bytes"] == 200 and a["first_audio_s"] is not None and a["longest_gap_s"] >= 0.04)
check("10 · the camera's own address and codec are on the record",
      a["address"] == "rtp://192.168.8.176:7004" and a["codec"] == "opus" and a["rate"] == 24000)
check("10 · how each ended: stopped; went quiet", a["how"] == "stopped" and b["how"] == "went quiet" and b["slices"] == 0)
check("10 · the encoder's last words and exit code are kept", "Connection refused" in b["encoder_said"] and b["encoder_exit"] == 1)
check("10 · no audio is ever on the record", all(not isinstance(v, (bytes, bytearray)) for r in lg for v in r.values()))
for _ in range(pt.LOG_KEEP + 3):
    pt.stop(pt.start(Camera(G6), CAM, popen=popen)["session"])
check("10 · only the last LOG_KEEP sessions are kept", len(pt.log()) == pt.LOG_KEEP)
r3 = pt.start(Camera(G6), CAM, popen=popen)
SPAWNED[-1].stdin.broken = True
try:
    pt.audio(r3["session"], b"\x00\x00")
except pt.TalkError:
    pass
check("10 · an encoder that went away is recorded as such", pt.log()[0]["how"] == "encoder gone")

# 11 · (707) how loud it was
import struct  # noqa: E402
pt._log.clear()
r4 = pt.start(Camera(G6), CAM, popen=popen)
pt.audio(r4["session"], struct.pack("<4h", 0, 3, -2, 1))              # silence
pt.audio(r4["session"], struct.pack("<4h", 1000, -12000, 500, 0))     # a voice
pt.stop(r4["session"])
lr = pt.log()[0]
check("11 · the loudest sample is recorded (of 32767), and the overall level", lr["peak"] == 12000 and 0 < lr["rms"] < 12000)
check("11 · a silent slice is counted as silent; a loud one is not", lr["silent_slices"] == 1 and lr["slices"] == 2)
check("11 · the record never carries the running sums or any audio", not any(k.startswith("_") for k in lr))
r5 = pt.start(Camera(G6), CAM, popen=popen)
for _ in range(3):
    pt.audio(r5["session"], b"\x00\x00" * 400)
pt.stop(r5["session"])
check("11 · an all-silent session says so: peak 0, every slice silent", pt.log()[0]["peak"] == 0 and pt.log()[0]["silent_slices"] == 3)

# 9 · wiring
srv = open(os.path.join(CORE, "server.py"), encoding="utf-8").read()
uni = open(os.path.join(CORE, "proos", "unifi.py"), encoding="utf-8").read()
dock = open(os.path.join(CORE, "Dockerfile"), encoding="utf-8").read()
zipf = open(os.path.join(CORE, "zipfiles.txt"), encoding="utf-8").read().split()
check("9 · start checks the camera is this home's and that Talk is on for it",
      'return self._send(404, {"error": "that camera is not on this home\'s Protect"})' in srv
      and 'if not _cam.get("talkback"):' in srv
      and 'return self._send(403, {"error": "Talk is not turned on for this camera"})' in srv)
check("9 · audio, stop and both kinds of error are wired",
      "_pt.audio(parts[2], _pcm)" in srv and "_pt.stop(parts[2])" in srv
      and "except _pt.TalkError as e:" in srv and "except _u.ProtectError as e:" in srv)
check("9 · the talk session is the OFFICIAL integration API",
      'return self._req("POST", INTEGRATION, f"/v1/cameras/{cid}/talkback-session")' in uni)
check("9 · the Dockerfile installs ffmpeg on its own line that cannot fail the build",
      re.search(r'^RUN apk add --no-cache ffmpeg \|\| echo "[^"]+"$', dock, re.M) is not None)
check("9 · the module ships in the zip", "proos/protecttalk.py" in zipf)
check("10 · the record is served to signed-in callers at GET /protect/talk/log",
      'if parts[1:] == ["talk", "log"]:' in srv and '{"sessions": _pt.log(), "encoder": _pt.available()}' in srv
      and srv.index('if parts[1:] == ["talk", "log"]:') > srv.index('if parts[:1] == ["protect"] and len(parts) in (2, 3):'))

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

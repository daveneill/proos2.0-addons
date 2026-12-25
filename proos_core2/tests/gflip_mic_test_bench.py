"""THE G-FLIP MICROPHONE TEST — the script a USB-stick Linux runs, and Connect's two doors for it (register 970tt).
Run: python3 tests/gflip_mic_test_bench.py

Dave, 23 Oct 19:5x: "Microphone first"; yes to booting the G-Flip once from a USB stick. The test must measure the same
way as 936c (loudest 5 % of 20 ms frames = the voice, quietest 10 % = the hiss) and bring its recordings back to ProOS.

DRIVEN:
 1. Connect serves the script at GET /connect/m, byte for byte (the real relay over real HTTP)
 2. a result (gzip) is kept; anything else, or too large, is refused; after the closing date it is refused
 3. the script's own measuring step, run on made-up recordings (a quiet room, then a "voice" 30 dB louder), reports the
    speech, the hiss and the gap the way 936c measured
 4. the script is valid shell, touches nothing on the box's own drive (no mount, no dd, no writes outside its temp
    folder), and sends to Connect only
 5. it records at three input levels, the boost off first (the first real run clipped every take at +30 dB boost)
"""
import json
import math
import os
import re
import struct
import subprocess
import sys
import tempfile
import threading
import urllib.error
import urllib.request
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
RELAY_DIR = os.path.join(HERE, "..", "..", "connect", "relay")
_D = tempfile.mkdtemp(prefix="proos_mic_")
os.environ["PROOS_CONNECT_DIR"] = os.path.join(_D, "connect")
os.environ["PROOS_CONNECT_HOMES"] = os.path.join(_D, "pub", "homes.caddy")
import importlib.util  # noqa: E402

_spec = importlib.util.spec_from_file_location("relay", os.path.join(RELAY_DIR, "relay.py"))
relay = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(relay)

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  %s  wanted %r got %r" % (name, want, got))


relay.publish_homes = lambda st=None: "skipped"
srv = relay.ThreadingHTTPServer(("127.0.0.1", 0), relay.H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
B = "http://127.0.0.1:%d" % srv.server_address[1]
SCRIPT = open(os.path.join(RELAY_DIR, "mictest.sh"), "rb").read()

# 1
with urllib.request.urlopen(B + "/connect/m", timeout=5) as r:
    got = r.read()
check("1 · Connect serves the test at /connect/m, byte for byte", got, SCRIPT)


def post(body, ctype="application/gzip"):
    req = urllib.request.Request(B + "/connect/mictest", data=body, method="POST", headers={"Content-Type": ctype})
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


# 2
import gzip  # noqa: E402

code, j = post(gzip.compress(b"report"))
kept = os.path.join(_D, "connect", "mictest", j.get("kept", "x"))
check("2 · a result is kept on Connect", (code, os.path.exists(kept)), (200, True))
check("  …something that is not a result is refused", post(b"hello")[0], 400)
relay.MICTEST_MAX = 10
check("  …too large is refused", post(gzip.compress(b"x" * 100))[0], 413)
relay.MICTEST_MAX = 30 * 1024 * 1024
relay.MICTEST_UNTIL = 1
check("  …after the closing date it is refused", post(gzip.compress(b"x"))[0], 410)

# 3 · the script's measuring step on made-up recordings
py = re.search(r"python3 - >> report.txt 2>&1 <<'PY'\n(.*?)\nPY\n", SCRIPT.decode(), re.S).group(1)
W = tempfile.mkdtemp(prefix="proos_mic_wav_")


def tone(path, amp, secs=2, rate=48000, noise=60):
    import random
    rnd = random.Random(1)
    w = wave.open(path, "wb")
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(rate)
    data = []
    for i in range(secs * rate):
        v = int(amp * math.sin(2 * math.pi * 220 * i / rate)) if amp else 0
        v += rnd.randint(-noise, noise)
        data += [v, v]
    w.writeframes(struct.pack("<%dh" % len(data), *data))
    w.close()


tone(os.path.join(W, "quiet_1_0.wav"), 0)
tone(os.path.join(W, "speech_1_0.wav"), 3000)
out = subprocess.run([sys.executable, "-c", py], cwd=W, capture_output=True, text=True, timeout=60).stdout
line = next((ln for ln in out.splitlines() if ln.startswith("device 1,0 ch0")), "")
m = re.search(r"speech (-?[\d.]+).*quiet-room (-?[\d.]+).*speech-over-quiet (-?[\d.]+) dB", line)
check("3 · the measuring step reports the voice, the quiet room and the gap (936c's method)", bool(m), True)
if m:
    sp, qr, gap = float(m.group(1)), float(m.group(2)), float(m.group(3))
    check("  …a 3000-level voice over a ±60 hiss reads about 33 dB apart", 30 < gap < 40 and abs(sp - qr - gap) < 0.2, True)

# 4
check("4 · the script is valid shell", subprocess.run(["bash", "-n", os.path.join(RELAY_DIR, "mictest.sh")]).returncode, 0)
S = SCRIPT.decode()
check("  …touches nothing on the box's own drive (no mount, dd, mkfs, or writing outside its temp folder)",
      not re.search(r"\bmount\b|\bdd\b|mkfs|/dev/sd|/dev/nvme|> */(?!dev/null)", S), True)
# 970tt, 24 Oct: the first real run clipped a third of every take — every boost at maximum (+30 dB), as 927c.
lv = re.search(r'LEVELS="([^"]+)"', S)
check("5 · it records at three levels, the boost OFF first; nothing turns every control to a fixed high level",
      (bool(lv) and lv.group(1).split()[0].startswith("0:") and len(lv.group(1).split()) == 3, "80%" in S), (True, False))
check("  …each level is read back into the report", "sget 'Capture'" in S and "sget 'Internal Mic Boost'" in S)
check("  …and sends only to ProOS Connect", re.findall(r"https?://[^\s\"']+", S),
      ["https://proos-connect-syd.australiaeast.cloudapp.azure.com"])

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

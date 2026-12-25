"""AN APP'S RECORDING REACHES CORE — register 1204 (4 Nov 2026).
Run: python3 tests/an_app_recording_reaches_core_bench.py

Dave 4 Nov: on the iPad "Can you hear me" came back as "You", "can you", "Maybe", a word in Arabic, while the same voice
service fed the home's own voice from the box wrote every sentence correctly. So what the APP sends is what is wrong.
The app now hands over its last 30 s of exactly what it sent; Core keeps it in memory to be listened to.

DRIVEN — the real do_POST / do_GET of server.py:
 1. a signed-in person's WAV is kept (POST /assist/realtime/clip) — its length in seconds read from the WAV itself
 2. something that is not a WAV is refused with the reason; nobody signed in is refused
 3. only the last three are kept, newest first in the list
 4. one recording comes back byte for byte (GET /assist/realtime/clips?n=0, base64)
 5. who may listen: owner, installer (admin) or tech — a homeowner is refused
 6. the installer's sign-in reads the Talk Live trace too (Dave 4 Nov 17:12 "Go") — a homeowner still cannot
"""
import base64
import io as _io
import os
import struct
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_rec_"))
os.environ.setdefault("PROOS_PROJECT_PATH", os.path.join(tempfile.mkdtemp(prefix="proos_rec2_"), "project.json"))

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


def _wav(seconds, rate=24000, fill=b"\x01\x00"):
    data = fill * int(seconds * rate)
    return (b"RIFF" + struct.pack("<I", 36 + len(data)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, rate,
            rate * 2, 2, 16) + b"data" + struct.pack("<I", len(data)) + data)


def _call(method, path, user, body=b""):
    h = object.__new__(srv.Handler)
    h.path = path
    h.headers = {"Content-Length": str(len(body))}
    h.rfile = _io.BytesIO(body)
    out = {"status": None, "obj": None}
    h.send_response = lambda c: out.update(status=c)
    h.send_header = lambda k, v: None
    h.end_headers = lambda: None
    h.wfile = _io.BytesIO()
    h._send = lambda code, obj=None, **k: out.update(status=code, obj=obj)
    h._auth = lambda: True
    h._user = user
    getattr(h, "do_" + method)()
    return out


srv.__dict__.pop("_RT_CLIPS", None)
DAVE = {"id": "d1", "name": "Dave", "is_owner": False, "is_admin": False}
INST = {"id": "i1", "name": "Installer", "is_owner": False, "is_admin": True}
OWNER = {"id": "o1", "name": "Owner", "is_owner": True, "is_admin": False}

# 1 · kept, seconds from the WAV itself
r = _call("POST", "/assist/realtime/clip", DAVE, _wav(1.5))
check("1 · a signed-in person's WAV is kept", (r["status"], (r["obj"] or {}).get("ok")), (200, True))
lst = _call("GET", "/assist/realtime/clips", INST)
check("  …its length read from the WAV (1.5 s at 24 kHz), and who sent it",
      [(c["seconds"], c["who"]) for c in (lst["obj"] or {}).get("clips", [])], [(1.5, "Dave")])

# 2 · refused
r = _call("POST", "/assist/realtime/clip", DAVE, b"not a wav at all, just words" * 3)
check("2 · something that is not a WAV is refused, with the reason", (r["status"], (r["obj"] or {}).get("error")),
      (400, "not a WAV recording"))
r = _call("POST", "/assist/realtime/clip", None, _wav(1))
check("  …and nobody signed in is refused (by the route, or by Core's own sign-in gate before it)", r["status"] in (401, 403))

# 3 · last three, newest first
for s in (2.0, 3.0, 4.0):
    _call("POST", "/assist/realtime/clip", DAVE, _wav(s))
lst = _call("GET", "/assist/realtime/clips", OWNER)
check("3 · only the last three are kept, newest first", [c["seconds"] for c in lst["obj"]["clips"]], [4.0, 3.0, 2.0])

# 4 · byte for byte
want = _wav(4.0)
one = _call("GET", "/assist/realtime/clips?n=0", INST)
check("4 · one recording comes back byte for byte", base64.b64decode(one["obj"]["wav_b64"]) == want)
check("  …a recording that is not there says so", _call("GET", "/assist/realtime/clips?n=7", INST)["status"], 404)

# 5 · who may listen
check("5 · a homeowner may not listen", _call("GET", "/assist/realtime/clips", DAVE)["status"], 403)

# 6 · the trace, installer yes, homeowner no
check("6 · the installer's sign-in reads the Talk Live trace", _call("GET", "/assist/realtime/trace", INST)["status"], 200)
check("  …a homeowner still cannot", _call("GET", "/assist/realtime/trace", DAVE)["status"], 403)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)) + ("  " + repr(FAIL) if FAIL else ""))
sys.exit(1 if FAIL else 0)

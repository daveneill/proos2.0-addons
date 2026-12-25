"""THE PLATFORM'S ADDRESS IS ASKED, NEVER TYPED — a box whose platform answers somewhere other than :8123 still sets
itself up and signs people in (register 927, 17 Oct 2026).
Run: python3 tests/platform_address_is_asked_bench.py

SEEN ON THE FIRST G-FLIP (Home Assistant OS 18.3, Core 1.0.976): the platform answers on port 80 and :8123 sends a
307 to it. Core had http://homeassistant:8123 written into onboarding, the installer sign-in and token checks. A read
follows a redirect; a send does not — so first-boot onboarding failed ("auto-onboard - FAILED: HTTP 307") and the box
sat on "Setting Up This Box".

DRIVEN over real local sockets: a stand-in platform, and a stand-in door that 307s every request to it (what the box
did). The Supervisor's record is stood in. Fails on 1.0.976 (no proos.platformbase; the bases are the typed :8123).
"""
import http.server
import json
import os
import socketserver
import sys
import tempfile
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_platformbase_"))

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


SEEN = []


class Platform(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, obj):
        b = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        SEEN.append(("GET", self.path))
        if self.path == "/api/onboarding":
            return self._send(200, [{"step": "user", "done": False}])
        self._send(404, {})

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(n).decode() if n else ""
        SEEN.append(("POST", self.path, body))
        if self.path == "/api/onboarding/users":
            return self._send(200, {"auth_code": "code-1"})
        if self.path == "/auth/login_flow":
            return self._send(200, {"flow_id": "flow-1"})
        self._send(404, {})


def serve(handler):
    s = socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler)
    s.daemon_threads = True
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s


plat = serve(Platform)
PLAT = "http://127.0.0.1:%d" % plat.server_address[1]


class Door(http.server.BaseHTTPRequestHandler):
    """Every request, any method, is sent on with a 307 — what :8123 did on the box."""
    def log_message(self, *a):
        pass

    def _go(self):
        self.send_response(307)
        self.send_header("Location", PLAT + self.path)
        self.send_header("Content-Length", "0")
        self.end_headers()

    do_GET = do_POST = _go


door = serve(Door)
DOOR_PORT = door.server_address[1]

try:
    from proos import platformbase as PB
except Exception as e:  # noqa: BLE001
    PB = None
    print("proos.platformbase cannot be imported: %s" % e)
check("0 · Core has one place that answers where the platform is", PB is not None)

if PB is not None:
    from proos import provision as PV
    from proos import proauth as PA
    from proos import auth as A
    from proos import ha_ws as WS

    calls = []

    def info_says_door():
        calls.append(1)
        return {"ip_address": "127.0.0.1", "port": DOOR_PORT}

    PB.INFO_FN = info_says_door
    PB.forget()
    got = PB.url()
    check("1 · the Supervisor names a door that redirects: the base is where the platform actually answers", got, PLAT)
    check("2 · first-boot onboarding asks there first", PV._onboard_bases()[0][0], PLAT)
    r = PV._http(PV._onboard_bases()[0][0], "/api/onboarding/users", "POST", {"username": "x"})
    check("3 · the owner login SEND reaches the platform (the step that failed with HTTP 307)", r.get("auth_code"), "code-1")
    check("4 · the installer sign-in asks there first", PA._bases()[0][0], PLAT)
    r2 = PA._http(PA._bases()[0][0], "/auth/login_flow", {"client_id": "c"})
    check("5 · the sign-in SEND reaches the platform", r2.get("flow_id"), "flow-1")
    seen_base = []
    real_ws = WS.ws_command
    WS.ws_command = lambda base, token, typ, **k: (seen_base.append(base) or {"id": "u1", "name": "U"})
    try:
        A._CACHE.clear()
        A.verify("token-1")
    finally:
        WS.ws_command = real_ws
    check("6 · a caller's token is checked where the platform answers", seen_base[:1], [PLAT])
    n = len(calls)
    PB.url()
    check("7 · the answer is kept (plumbing) — the Supervisor is not asked on every request", len(calls), n)

    PB.forget()
    PB.INFO_FN = lambda: {"ip_address": "127.0.0.1", "port": plat.server_address[1]}
    check("8 · a platform answering at the named door directly: that door, unchanged", PB.url(), PLAT)

    PB.forget()

    def no_supervisor():
        raise OSError("no supervisor here")
    PB.INFO_FN = no_supervisor
    PB.FALLBACK = "http://127.0.0.1:1"          # nothing listens: nothing answers anywhere
    check("9 · nobody answers and nothing was ever learned: the Supervisor's own name on its documented port, "
          "never cached", PB.url(), "http://127.0.0.1:1")
    check("10 · …and nothing was kept, so the next request asks again", PB._KEPT["url"], None)

    PB.forget()
    PB.INFO_FN = info_says_door
    PB.url()
    PB.INFO_FN = no_supervisor
    PB._KEPT["at"] = 0.0                       # the 60 s are up
    check("11 · the Supervisor goes quiet later: the last place the platform answered stands", PB.url(), PLAT)

plat.shutdown()
door.shutdown()
print("\n%d checks passed" % PASS if not FAIL else "\n%d/%d checks passed" % (PASS, PASS + len(FAIL)))
sys.exit(1 if FAIL else 0)

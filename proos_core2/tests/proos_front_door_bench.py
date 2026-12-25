"""ProOS'S OWN FRONT DOOR — register 808, build 1 of "only serve ProOS".
Run: python3 tests/proos_front_door_bench.py

Dave, 13 Oct 06:15: "if an installer entered the IP address of the core and the 8123 then they will get the homeassistant
login I need it all changed to only serve ProOS"; 06:49 "go". DRIVEN over real connections on this machine: Core's own
front-door methods (lifted from server.py and run) and proos/frontdoor.py, with a stand-in platform listening on a local
port that records exactly what reached it. The platform's paths read in register 805 are the only ones passed; the
platform's own pages are never served; the Supervisor's ingress keeps its road. Seeing it on the box is a MANUAL GATE.
"""
import http.client
import os
import socket
import sys
import textwrap
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)

from proos import frontdoor as F  # noqa: E402
from proos import sysadmin  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


# ── the stand-in platform: records each request, answers like the platform would ──────────────────────
SEEN = []


def platform_conn(c):
    data = b""
    while b"\r\n\r\n" not in data:
        d = c.recv(65536)
        if not d:
            return
        data += d
    head, rest = data.split(b"\r\n\r\n", 1)
    lines = head.decode("latin-1").split("\r\n")
    hdrs = {}
    for ln in lines[1:]:
        k, v = ln.split(": ", 1)
        hdrs[k.lower()] = v
    n = int(hdrs.get("content-length") or 0)
    while len(rest) < n:
        rest += c.recv(65536)
    SEEN.append({"line": lines[0], "headers": hdrs, "body": rest})
    path = lines[0].split(" ")[1]
    if hdrs.get("upgrade", "").lower() == "websocket":
        c.sendall(b"HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n\r\n")
        while True:
            d = c.recv(65536)
            if not d:
                break
            c.sendall(b"echo:" + d)
        return
    if path.startswith("/api/camera_proxy_stream"):
        c.sendall(b"HTTP/1.1 200 OK\r\nContent-Type: multipart/x-mixed-replace\r\nConnection: close\r\n\r\n")
        for i in range(3):
            c.sendall(b"frame%d;" % i)
            time.sleep(0.05)
        c.close()
        return
    body = b'{"platform":"answered","path":"' + path.encode() + b'"}'
    c.sendall(b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: %d\r\nConnection: close\r\n\r\n"
              % len(body) + body)
    c.close()


plat = socket.socket()
plat.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
plat.bind(("127.0.0.1", 0))
plat.listen(16)
PPORT = plat.getsockname()[1]


def platform_loop():
    while True:
        c, _ = plat.accept()
        threading.Thread(target=platform_conn, args=(c,), daemon=True).start()


threading.Thread(target=platform_loop, daemon=True).start()

# The Supervisor's answer about where the platform is (its /core/info shape).
SUPERVISOR = {"ans": {"ip_address": "127.0.0.1", "port": PPORT}}
sysadmin._info = lambda path: SUPERVISOR["ans"] if path == "/core/info" else {}

# ── Core's own front-door methods, lifted from server.py and run ───────────────────────────────────────
src = open(os.path.join(ROOT, "server.py"), encoding="utf-8").read()
a = src.index("    def _front_door(self, method):")
b = src.index("    def do_GET(self):")
methods = textwrap.dedent(src[a:b])
ns = {"os": os, "__file__": os.path.join(ROOT, "server.py")}
CORE_ROUTES = []
klass = "class Door(BaseHTTPRequestHandler):\n" + textwrap.indent(methods, "    ") + """
    def log_message(self, *a):
        pass
    def _send(self, code, payload):
        import json
        body = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        if self._front_door("GET"):
            return
        CORE_ROUTES.append(self.path)
        self._send(404, {"core": "own route"})
    def do_POST(self):
        if self._front_door("POST"):
            return
        CORE_ROUTES.append(self.path)
        self._send(404, {"core": "own route"})
"""
ns.update({"BaseHTTPRequestHandler": BaseHTTPRequestHandler, "CORE_ROUTES": CORE_ROUTES})
exec(klass, ns)
door = ThreadingHTTPServer(("127.0.0.1", 0), ns["Door"])
DPORT = door.server_address[1]
threading.Thread(target=door.serve_forever, daemon=True).start()


def req(method, path, body=None, headers=None):
    c = http.client.HTTPConnection("127.0.0.1", DPORT, timeout=10)
    c.request(method, path, body=body, headers=headers or {})
    r = c.getresponse()
    out = (r.status, r.read())
    c.close()
    return out


# 1 · which paths pass
check("1 · the platform's data paths pass: REST, websocket, sign-in, tokens, images, cameras, files",
      [F.is_platform_path(p) for p in ("/api/states", "/api/websocket", "/auth/login_flow", "/auth/login_flow/abc",
                                       "/auth/token", "/auth/providers", "/auth/external/callback?code=1",
                                       "/api/camera_proxy_stream/camera.x", "/local/x.png", "/api")], [True] * 10)
check("1 · the platform's own pages NEVER pass: its sign-in page, its screens, its settings, the Supervisor's door",
      [F.is_platform_path(p) for p in ("/", "/auth/authorize?client_id=x", "/lovelace/0", "/config/integrations",
                                       "/profile", "/developer-tools", "/onboarding.html", "/frontend_latest/app.js",
                                       "/api/hassio_ingress/tok/", "/auth/login", "/whoami")], [False] * 11)

# 2 · REST through the door
SEEN.clear()
st, body = req("GET", "/api/states?x=1", headers={"Authorization": "Bearer HA_TOKEN"})
s = SEEN[-1]
check("2 · a REST call reaches the platform as sent — same method, path and sign-in — and its answer comes back",
      [st, s["line"], s["headers"].get("authorization"), b'"path":"/api/states?x=1"' in body],
      [200, "GET /api/states?x=1 HTTP/1.1", "Bearer HA_TOKEN", True])
check("2 · one request per connection, and no proxy headers the platform would refuse",
      [s["headers"].get("connection"), "x-forwarded-for" in s["headers"]], ["close", False])

# 3 · sign-in body intact
SEEN.clear()
st, body = req("POST", "/auth/login_flow", body=b'{"client_id":"http://box:8770/","handler":["homeassistant",null]}',
               headers={"Content-Type": "application/json"})
check("3 · a sign-in step reaches the platform with its body intact", [st, SEEN[-1]["body"]],
      [200, b'{"client_id":"http://box:8770/","handler":["homeassistant",null]}'])

# 4 · other methods Pro uses
SEEN.clear()
st, _ = req("DELETE", "/api/config/config_entries/entry/abc", headers={"Authorization": "Bearer T"})
check("4 · Pro's DELETE (removing an integration) passes too", [st, SEEN[-1]["line"]],
      [200, "DELETE /api/config/config_entries/entry/abc HTTP/1.1"])
st, _ = req("DELETE", "/config/anything")
check("4 · …but only on the platform's data paths — anything else is refused here", st, 405)

# 5 · the websocket
SEEN.clear()
w = socket.create_connection(("127.0.0.1", DPORT), timeout=5)
w.sendall(b"GET /api/websocket HTTP/1.1\r\nHost: box:8770\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
          b"Sec-WebSocket-Key: abc\r\nSec-WebSocket-Version: 13\r\n\r\n")
resp = b""
while b"\r\n\r\n" not in resp:
    resp += w.recv(4096)
w.sendall(b"hello-platform")
got = b""
t0 = time.time()
while b"echo:hello-platform" not in got and time.time() - t0 < 3:
    got += w.recv(4096)
w.close()
check("5 · the live connection (websocket) is passed both ways: switched, then messages each way",
      [resp.split(b"\r\n")[0], b"echo:hello-platform" in (resp + got), SEEN[-1]["headers"].get("connection")],
      [b"HTTP/1.1 101 Switching Protocols", True, "Upgrade"])

# 6 · a camera stream
st, body = req("GET", "/api/camera_proxy_stream/camera.front_door?token=x")
check("6 · a camera stream with no length is passed until the platform ends it", [st, body], [200, b"frame0;frame1;frame2;"])

# 7 · the platform's own pages are not served — Core answers instead
SEEN.clear()
CORE_ROUTES.clear()
st, _ = req("GET", "/auth/authorize?client_id=x&redirect_uri=x")
st2, _ = req("GET", "/lovelace/0")
# RE-PINNED, register 949: the platform's sign-in address now leads to ProOS's own page (302 → /) so the apps' "does
# the box answer" check passes; it is still never fetched from the platform (SEEN stays empty) — the rule unchanged.
check("7 · the platform's sign-in page and screens are never fetched from the platform through this door",
      [len(SEEN), st, CORE_ROUTES], [0, 302, ["/lovelace/0"]])

# 8 · ProOS's pages at the door, marked
st, body = req("GET", "/")
st2, body2 = req("GET", "/pro")
check("8 · the door's address opens ProOS: the homeowner Dashboard at /, Pro at /pro",
      # RE-PINNED, register 944: the dashboard is known by its own sign-in heading (id="setup-heading"); its words
      # "Welcome Home" were removed by Dave's ruling — the rule checked (the Dashboard at /, Pro at /pro) is unchanged.
      [st, b"PROOS_BUILD" in body and b'id="setup-heading"' in body, st2, b"PROOS_BUILD" in body2], [200, True, 200, True])
check("8 · each page served here knows it came through the front door (so it reaches Core and the platform here)",
      [body.count(F.MARKER.encode()), body2.count(F.MARKER.encode())], [1, 1])

# 9 · another door's request keeps its own road
SEEN.clear()
CORE_ROUTES.clear()
req("GET", "/", headers={"X-Forwarded-For": "172.30.32.1"})
req("GET", "/api/states", headers={"X-Remote-User-Id": "u1"})
check("9 · a request through the Supervisor's own door (ingress) is never answered by the front door", [len(SEEN), CORE_ROUTES],
      [0, ["/", "/api/states"]])

# 10 · when the platform can't be reached, said
F._ADDR.update(at=0.0, addr=None)
SUPERVISOR["ans"] = {}
st, body = req("GET", "/api/states")
check("10 · the Supervisor gives no address and none was ever given → said, nothing guessed", [st, b"can't be found" in body],
      [502, True])
F._ADDR.update(at=0.0, addr=None)
s2 = socket.socket()
s2.bind(("127.0.0.1", 0))
dead = s2.getsockname()[1]
s2.close()
SUPERVISOR["ans"] = {"ip_address": "127.0.0.1", "port": dead}
st, body = req("GET", "/api/states")
check("10 · the platform doesn't answer → said, with the reason", [st, b"didn't answer" in body], [502, True])

# 11 · the address is the Supervisor's, kept briefly, and the last good one survives a blip
F._ADDR.update(at=0.0, addr=None)
SUPERVISOR["ans"] = {"ip_address": "172.30.32.1", "port": 8123}
a1 = F.platform_address(sysadmin._info, now=1000.0)
SUPERVISOR["ans"] = {}
a2 = F.platform_address(sysadmin._info, now=1000.0 + F.ADDR_KEPT_S + 1)
check("11 · the platform's address comes from the Supervisor; a blip keeps the last answer it gave", [a1, a2],
      [("172.30.32.1", 8123), ("172.30.32.1", 8123)])

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

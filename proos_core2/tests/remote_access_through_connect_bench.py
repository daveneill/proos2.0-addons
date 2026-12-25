"""REMOTE ACCESS THROUGH PROOS CONNECT — homes, people, roles, the subscription, and the box's one line
(register 969v, 21 Oct 2026). Run: python3 tests/remote_access_through_connect_bench.py

Dave, 12:13: homeowner and installer logins that work differently, subscriptions planned ahead. 12:16: "yes and go
ahead and build as I would like to test remote access into the apps today".

DRIVEN — the real Connect relay (LIVE/connect/relay/relay.py) over real HTTP, its sshd key check, and the real
proos.connecttunnel with a fake process starter.
"""
import json
import os
import sys
import tempfile
import threading
import urllib.error
import urllib.parse
import urllib.request
import socket
import http.cookiejar

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
RELAY_DIR = os.path.join(HERE, "..", "..", "connect", "relay")
sys.path.insert(0, RELAY_DIR)
_DATA = tempfile.mkdtemp(prefix="proos_ra_")
os.environ["PROOS_DATA_DIR"] = os.path.join(_DATA, "box")
os.environ["PROOS_CONNECT_DIR"] = os.path.join(_DATA, "connect")
os.environ["PROOS_CONNECT_HOMES"] = os.path.join(_DATA, "pub", "homes.caddy")

import relay                                                        # noqa: E402
from proos import connecttunnel as ct                               # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


relay.HOST_KEY_PATH = os.path.join(_DATA, "hostkey.pub")
with open(relay.HOST_KEY_PATH, "w") as fh:
    fh.write("ssh-ed25519 AAAAhostkey root@srv\n")
srv = relay.ThreadingHTTPServer(("127.0.0.1", 0), relay.H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
B = "http://127.0.0.1:%d" % srv.server_address[1]


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def client():
    jar = http.cookiejar.CookieJar()
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar), NoRedirect)
    return op, jar


def call(op, method, path, data=None, headers=None, js=None):
    body = json.dumps(js).encode() if js is not None else (urllib.parse.urlencode(data, doseq=True).encode() if data else None)
    req = urllib.request.Request(B + path, data=body, method=method, headers=headers or {})
    try:
        r = op.open(req)
        return r.status, dict(r.headers), r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read().decode()


def secure_cookies(jar):            # the relay's cookies are Secure; this bench talks plain HTTP to it
    for c in jar:
        c.secure = False


SECRET = "s" * 40
BOX = {"X-ProOS-Box": "px-gflip0001", "Authorization": "Bearer " + SECRET}
anon, _ = client()
call(anon, "POST", "/v1/enroll", js={"box_id": "px-gflip0001", "secret": SECRET, "name": "Office", "core": "1.0.1051",
                                     "ssh_key": "ssh-ed25519 AAAAboxkey proos-box"})
admin, ajar = client()
call(admin, "POST", "/admin/setpw", {"pw": "adminpass123"})
secure_cookies(ajar)

# 1 · a box that is not approved has no line, and its key is not let in
st = call(anon, "GET", "/v1/status", headers=BOX)
check("a pending box gets no remote-access line", json.loads(st[2]).get("tunnel"), None)
os.environ["PYTHONPATH"] = RELAY_DIR
keys = lambda: [l for l in os.popen("cd %s && PROOS_CONNECT_DIR=%s python3 -c \"import sys;sys.argv=['k','tunnel'];"
                                    "exec(open('tunnel-keys.py').read().replace('/opt/proos-connect','%s'))\""
                                    % (RELAY_DIR, os.environ["PROOS_CONNECT_DIR"], RELAY_DIR)).read().splitlines() if l]
check("  ...and sshd is given no key for it", keys(), [])

# 2 · approved: its own port, Connect's host key, and one restricted key
call(admin, "POST", "/admin/box", {"id": "px-gflip0001", "do": "approve"})
t = json.loads(call(anon, "GET", "/v1/status", headers=BOX)[2]).get("tunnel") or {}
check("approved: the box is told its own listening port and Connect's host key",
      (t.get("listen"), t.get("host_key"), t.get("user")), (20001, "ssh-ed25519 AAAAhostkey", "tunnel"))
check("  ...sshd lets in exactly that key, port forwarding to that port only, no shell",
      keys(), ['restrict,port-forwarding,permitlisten="20001" ssh-ed25519 AAAAboxkey px-gflip0001'])

# 3 · people and roles
# Re-pinned 23 Oct (register 970rr, Dave's ruling 1): a NEW person on Connect is an email, so the people here are
# emails; every assertion is unchanged.
call(admin, "POST", "/admin/home", {"id": "px-gflip0001", "home_name": "Neill Office", "plan": "trial",
                                    "remote": "on", "installer_access": "off"})
call(admin, "POST", "/admin/person", {"u": "Dave@Example.com", "name": "Dave", "pw": "homeowner99", "role": "homeowner",
                                      "homes": ["px-gflip0001"]})
call(admin, "POST", "/admin/person", {"u": "tech1@example.com", "name": "Tech", "pw": "installer99", "role": "installer",
                                      "homes": ["px-gflip0001"]})
call(admin, "POST", "/admin/person", {"u": "stranger@example.com", "name": "S", "pw": "stranger999", "role": "homeowner"})
check("a person with a short password is refused", "at least 10" in call(admin, "POST", "/admin/person",
      {"u": "x@example.com", "pw": "short", "role": "homeowner"})[2])

code, h, _ = call(anon, "GET", "/connect/gate", headers={"X-Forwarded-Uri": "/pro"})
check("no Connect sign-in: the home is never reached — the door asks for one",
      (code, h.get("Location")), (303, "/connect/login?next=/pro"))


def login(u, pw):
    op, jar = client()
    code, h, body = call(op, "POST", "/connect/login", {"u": u, "pw": pw})
    secure_cookies(jar)
    return op, code, h.get("Location"), body


op_h, code, loc, _ = login("dave@example.com", "homeowner99")
check("the homeowner signs in (username case does not matter) and lands on the dashboard", (code, loc), (303, "/"))
op_i, code, loc, _ = login("tech1@example.com", "installer99")
check("the installer signs in and lands on Pro", (code, loc), (303, "/pro"))
_, code, loc, body = login("dave@example.com", "wrong-password")
check("a wrong password is refused", "not right" in body)

check("the home's box not connected: the homeowner is told so, nothing is passed",
      call(op_h, "GET", "/connect/gate")[0], 503)
lsn = socket.socket()
lsn.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
lsn.bind(("127.0.0.1", 20001))
lsn.listen(8)
code, h, _ = call(op_h, "GET", "/connect/gate")
check("connected: the homeowner is passed to that box's line", (code, h.get("X-Upstream-Port")), (200, "20001"))
check("the installer WITHOUT the homeowner's permission is refused, and told why",
      (call(op_i, "GET", "/connect/gate")[0], "not allowed installer access" in call(op_i, "GET", "/connect/gate")[2]),
      (403, True))
call(admin, "POST", "/admin/home", {"id": "px-gflip0001", "home_name": "Neill Office", "plan": "trial",
                                    "remote": "on", "installer_access": "always"})
check("  ...WITH it, the installer is passed", call(op_i, "GET", "/connect/gate")[0], 200)
op_s, _c, loc, _ = login("stranger@example.com", "stranger999")
check("a login linked to no home reaches no home", (loc, call(op_s, "GET", "/connect/gate")[1].get("Location")),
      ("/connect/homes", "/connect/homes"))

# 4 · the subscription and the switch close the line for everyone but Protech
call(admin, "POST", "/admin/home", {"id": "px-gflip0001", "home_name": "Neill Office", "plan": "suspended",
                                    "remote": "on", "installer_access": "always"})
check("suspended: the homeowner is refused with the reason", ("suspended" in call(op_h, "GET", "/connect/gate")[2]))
check("  ...the box is told to close its line, and sshd drops its key",
      (json.loads(call(anon, "GET", "/v1/status", headers=BOX)[2]).get("tunnel"), keys()), (None, []))
call(admin, "POST", "/admin/home", {"id": "px-gflip0001", "home_name": "Neill Office", "plan": "active",
                                    "remote": "off", "installer_access": "always"})
check("remote access switched off for the home: refused, and the line closes",
      (call(op_h, "GET", "/connect/gate")[0], json.loads(call(anon, "GET", "/v1/status", headers=BOX)[2]).get("tunnel")),
      (403, None))
call(admin, "POST", "/admin/home", {"id": "px-gflip0001", "home_name": "Neill Office", "plan": "active",
                                    "remote": "on", "installer_access": "always"})
call(admin, "POST", "/admin/box", {"id": "px-gflip0001", "do": "revoke"})
check("the box revoked: no line, no key", (json.loads(call(anon, "GET", "/v1/status", headers=BOX)[2]).get("tunnel"),
                                          keys()), (None, []))
call(admin, "POST", "/admin/box", {"id": "px-gflip0001", "do": "approve"})
call(admin, "POST", "/admin/person/remove", {"u": "tech1@example.com"})
check("a person removed is signed out everywhere at once", call(op_i, "GET", "/connect/gate")[0], 303)
lsn.close()

# 5 · the box's side: one line, to Core's own front door, pinned, following Connect's answer
os.makedirs(os.environ["PROOS_DATA_DIR"], exist_ok=True)
open(ct.KEY_PATH, "w").write("k")
STARTED = []


class FakeProc:
    def __init__(self, cmd, **k):
        self.cmd, self.returncode, self.alive = cmd, None, True
        STARTED.append(self)

    def poll(self):
        return None if self.alive else (self.returncode or 255)

    def terminate(self):
        self.alive = False

    def wait(self, timeout=None):
        return 0

    def kill(self):
        self.alive = False


T = {"host": "connect.example", "ssh_port": 22, "user": "tunnel", "listen": 20001, "host_key": "ssh-ed25519 AAAAhk"}
r = ct.keep(T, popen=FakeProc)
cmd = STARTED[-1].cmd
check("approved: Core opens ONE line, listening on its own port, to Core's own front door (8770)",
      (r["line"], cmd[cmd.index("-R") + 1], cmd[-1]), ("opening", "20001:127.0.0.1:8770", "tunnel@connect.example"))
check("  ...Connect's host key pinned, a different server refused (StrictHostKeyChecking=yes)",
      (open(ct.KNOWN_PATH).read(), "StrictHostKeyChecking=yes" in cmd), ("connect.example ssh-ed25519 AAAAhk\n", True))
check("  ...no shell, no other forwarding (-N -T)", ("-N" in cmd, "-T" in cmd), (True, True))
check("a second pass on an open line starts nothing", (ct.keep(T, popen=FakeProc)["line"], len(STARTED)), ("open", 1))
STARTED[-1].alive = False
check("the line drops: the next pass re-opens it", (ct.keep(T, popen=FakeProc)["line"], len(STARTED)), ("opening", 2))
check("Connect unreachable for a moment: the line it last gave is kept", ct.wanted("unreachable", None), T)
check("Connect says revoked: no line wanted", ct.wanted("revoked", T), None)
ct.keep(None, popen=FakeProc)
check("  ...and the open line is closed", (STARTED[-1].alive, ct.reading()["line"]), (False, "off"))
check("no host key from Connect: no line is opened unpinned",
      (ct.keep(dict(T, host_key=None), popen=FakeProc)["line"], len(STARTED)), ("waiting", 2))

# 6 · each home's app address (969x) — for the ProOS app, protected by the box's own sign-in
call(admin, "POST", "/admin/box", {"id": "px-gflip0001", "do": "approve"})
relay.CADDYFILE = os.path.join(_DATA, "Caddyfile")
open(relay.CADDYFILE, "w").write("# test\n")
relay.CADDY_ADMIN = "http://127.0.0.1:9/none"          # nothing listens: the reload fails, said, never raised
st = relay.load()
site = relay.homes_caddy(st)
check("an allowed home gets its own app address: this server's name on its own port, to that box's line only",
      ("proos-connect-syd.australiaeast.cloudapp.azure.com:21001 {" in site, "reverse_proxy 127.0.0.1:20001" in site,
       json.loads(call(anon, "GET", "/v1/status", headers=BOX)[2])["tunnel"]["app_url"]),
      (True, True, "https://proos-connect-syd.australiaeast.cloudapp.azure.com:21001"))
check("  ...the box's own sign-in through it is limited per caller (the box sees every caller as Connect)",
      "forward_auth @signin 127.0.0.1:8080" in site and [relay.signin_allowed("9.9.9.9") for _ in range(13)][-2:] == [True, False])
# RE-PINNED with cause (Connect account work, Oct 2026): the box guard counts only credential submissions, in ITS OWN count
# (GUARD_TRIES), no longer sharing the account sign-in's — so it is driven to its own limit here. Re-made 4 Nov 2026.
_codes = [call(anon, "GET", "/connect/signin-guard", headers={"X-Forwarded-For": "8.8.8.8"})[0] for _ in range(relay.GUARD_TRIES)]
code, _h, body = call(anon, "GET", "/connect/signin-guard", headers={"X-Forwarded-For": "8.8.8.8"})
check("  ...past the limit the sign-in is refused with the reason (all %d before it allowed)" % relay.GUARD_TRIES,
      (set(_codes), code, "wait ten minutes" in body), ({200}, 429, True))
for plan in ("suspended",):
    call(admin, "POST", "/admin/home", {"id": "px-gflip0001", "plan": plan, "remote": "on", "installer_access": "always"})
check("suspended: the home's app address is taken down", "21001" in relay.homes_caddy(relay.load()), False)
check("  ...and the sites file Connect wrote says so", "21001" in open(os.environ["PROOS_CONNECT_HOMES"]).read(), False)
check("publishing never raises when Caddy cannot be reached — it says what failed",
      relay.publish_homes().startswith(("failed", "unchanged")))

# 7 · the app learns its away address from its own box (969x)
import io                                                           # noqa: E402
import server as core                                               # noqa: E402


def core_get(path, user=True):
    h = object.__new__(core.Handler)
    h.path, h.command = path, "GET"
    h.headers = {"Content-Length": "0"}
    h.rfile = io.BytesIO(b"")
    resp = {}
    h._send = lambda code, obj=None, **k: resp.update(code=code, obj=obj)
    h._auth = lambda: True
    h._front_door = lambda m: False
    h._user = {"id": "u", "name": "Home"} if user else None
    h.do_GET()
    return resp


ct._state.update({"proc": FakeProc(["x"]), "want": dict(T, app_url="https://connect.example:21001")})
r = core_get("/connect/address")
check("Core tells a signed-in person of this home its app address on Connect while the line is open",
      (r.get("code"), (r.get("obj") or {}).get("away")), (200, "https://connect.example:21001"))
check("  ...and nobody else", core_get("/connect/address", user=False).get("code"), 401)
ct._state["proc"].alive = False
check("the line down: no away address is offered", (core_get("/connect/address").get("obj") or {}).get("away"), None)

srv.shutdown()
print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

"""A2 PHASE 1 — Core serves the apps itself, byte-identical to deploy/.
Run: python3 tests/app_routes_bench.py

23 Aug 2026, register 267; Dave's go on the A1/A2 ingress plan
(docs/ProOS_A1_A2_Ingress_Plan_2026-08-23.md). Today the two apps are
files hand-copied into HA's www/ — every update is a manual copy, and
that ritual is the thing Phase 1 starts retiring: the apps ride INSIDE
the add-on image and Core serves them at /app/pro and /app/dashboard.
Purely additive — www/ stays primary, the port stays open, nothing about
today's use changes until Phase 2/3, each on Dave's own go.

ONE SOURCE PER FACT: deploy/ remains the only place the apps are
edited. core/apps/ is the SHIP COPY, and check 1 pins the served bytes
BYTE-IDENTICAL to deploy/ — a stale copy fails the gate before it can
ship.

DRIVEN — the real do_GET and the real _auth:
 1. GET /app/pro serves 200 text/html, byte-identical to deploy/pro.html
 2. GET /app/dashboard the same, against deploy/dashboard.html
 3. only those two names serve — anything else under /app/ is 404
 4. the app pages are PUBLIC exactly as /local/*.html is today (the
    login lives INSIDE the app): real _auth, REQUIRE on, no token ->
    app/pro passes, a data route still 401s
"""
import io as _io
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_ar_"))
os.environ.setdefault("PROOS_PROJECT_PATH", os.path.join(
    tempfile.mkdtemp(prefix="proos_ar2_"), "project.json"))

import server as srv                                             # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r"
              % (want, (got if not isinstance(got, bytes) else
                        ("<%d bytes>" % len(got)))))


def _get(path, headers=None):
    h = object.__new__(srv.Handler)
    h.path = path
    h.headers = headers or {}
    out = {"status": None, "headers": {}, "body": b""}
    h.send_response = lambda c: out.update(status=c)
    h.send_header = lambda k, v: out["headers"].update({k.lower(): v})
    h.end_headers = lambda: None
    h.wfile = _io.BytesIO()
    h._send = lambda code, obj=None, **k: out.update(status=code, obj=obj)
    h._auth = lambda: True
    h._user = None
    h.do_GET()
    out["body"] = h.wfile.getvalue()
    return out


# ── 1-2 · served byte-identical to deploy/ ─────────────────────────────────
for app in ("pro", "dashboard"):
    want = open(os.path.join(HERE, "..", "..", "deploy", app + ".html"),
                "rb").read()
    r = _get("/app/" + app)
    check("GET /app/%s serves 200 text/html" % app,
          (r["status"], (r["headers"].get("content-type") or "")
           .startswith("text/html")), (200, True))
    check("  ...byte-identical to deploy/%s.html — a stale ship copy "
          "fails the gate" % app, r["body"] == want)

# ── 3 · only the two names serve ───────────────────────────────────────────
r = _get("/app/server")
check("anything else under /app/ is 404, never a file read",
      r["status"], 404)
r = _get("/app/../server.py")
check("  ...a dotted path included", r["status"], 404)
# The whitelist is the guard, not the directory listing: plant a canary
# file INSIDE apps/ and it must still refuse — a widened whitelist that
# serves "whatever exists there" dies here.
_canary = os.path.join(HERE, "..", "apps", "_canary.html")
try:
    with open(_canary, "w", encoding="utf-8") as _fh:
        _fh.write("<p>never served</p>")
    r = _get("/app/_canary")
    check("  ...even a file that EXISTS in apps/ is refused off-whitelist",
          r["status"], 404)
finally:
    try:
        os.remove(_canary)
    except OSError:
        pass

# ── 3b · Phase 2 (reg 268): the ingress root redirects, RELATIVELY ─────────
# The sidebar entry opens "/". Only admins see it, so it goes to Pro —
# and the Location MUST be relative ("app/pro"): an absolute "/app/pro"
# would escape the ingress session's tokened prefix and land on HA's 401.
# RE-PINNED, register 808 (Dave 13 Oct 06:49, "go" on ProOS's own front door): the root now has TWO callers. The
# sidebar panel's request arrives through the Supervisor, which adds X-Forwarded-For (read in its 2026.09.3 source;
# it no longer adds X-Ingress-Path) — that one still redirects, relatively. A person's browser at Core's own address
# (no proxy headers) now gets ProOS's front door: the homeowner Dashboard.
r = _get("/", {"X-Forwarded-For": "192.168.8.20, 172.30.32.1"})
check("the ingress root redirects to Pro", r["status"], 302)
check("  ...with a RELATIVE Location — absolute would escape the ingress "
      "prefix", r["headers"].get("location"), "app/pro")
r = _get("/")
check("REGISTER 808: a person at Core's own address gets the front door — the Dashboard, marked as served by it",
      (r["status"], b"window.PROOS_FRONT_DOOR=1" in r["body"], b"PROOS_BUILD" in r["body"]), (200, True, True))

# ── 4 · public the way /local is — REAL _auth, REQUIRE on, no token ────────
class _Auth:
    REQUIRE = True
    PUBLIC_PATHS = set()

    @staticmethod
    def bearer(headers):
        return None

    @staticmethod
    def verify(tok):
        return None


_saved = srv.auth
srv.auth = _Auth
try:
    sent = {}
    h = object.__new__(srv.Handler)
    h.path = "/app/pro"
    h.headers = {}
    h._send = lambda code, obj=None, **k: sent.update(code=code)
    check("the app page is PUBLIC — real _auth, auth required, no token",
          h._auth() is True and sent == {})
    # Phase 2: the bare ROOT is public too — it only redirects. First
    # mutation pass claimed a kill here that a re-run disproved (the
    # earlier verdict came from unrelated state): this drive is what
    # makes the allowance actually falsifiable.
    h.path = "/"
    check("  ...and so is the bare root (it only redirects)",
          h._auth() is True and sent == {})
    h.path = "/project"
    check("  ...while a data route still refuses without a token",
          h._auth() is False and sent.get("code") == 401)
finally:
    srv.auth = _saved

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

"""Dave's security rulings of 5 Oct 2026, driven through the real code.
Run: python3 tests/security_rulings_bench.py

BEHAVIOUR (real Handler.do_GET / do_POST with a stubbed identity; real ToolRunner):
 1. a homeowner is refused every device address (/reachability) and the service
    journal (/assist/audit); an installer is not
 2. /health/incidents gives a homeowner home cards only, whatever ?audience= says
 3. /health without a sign-in answers the ping only — no door, stream, vitals or builds
 4. /devices/confirm refuses a device that is not waiting for a confirmation
 5. with the auth module missing, routes are REFUSED (fail closed), the bare health
    ping still answers
 6. the must-change-password flag is cleared ONLY when the default password is refused,
    never when the check itself fails
 7. Core proves the yes: unlock/disarm/homeowner recovery with confirmed=true but no
    question-then-yes in the conversation is refused; with it, the act goes through
 8. an unattended (engine) Assist turn may read, run device_recover and reload an
    integration — and nothing bigger
"""
import io
import importlib.util
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_sec_"))
_spec = importlib.util.spec_from_file_location("proserver_sec", os.path.join(HERE, "..", "server.py"))
srv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(srv)
from proos import assist as A  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


from proos import users as _real_users  # noqa: E402


class FakeUsers:
    # RE-PINNED, register 721: Core asks the ONE tier answer (users.tier / tier_of), so the stand-in carries the
    # real rule, with only "is this id a tech" faked.
    PRO_TIERS = _real_users.PRO_TIERS
    tier = staticmethod(_real_users.tier)

    def is_tech(self, uid):
        return False

    def tier_of(self, u):
        u = u or {}
        return _real_users.tier(bool(u.get("is_owner")), bool(u.get("is_admin")), self.is_tech(u.get("id")))


srv.users = FakeUsers()
HOME = {"id": "home", "name": "Homeowner"}
INST = {"id": "inst", "name": "Installer", "is_admin": True}


def drive(method, path, user, body=None, auth_ok=True):
    h = object.__new__(srv.Handler)
    raw = json.dumps(body).encode() if body is not None else b""
    h.path = path
    h.command = method
    h.headers = {"Content-Length": str(len(raw))}
    h.rfile = io.BytesIO(raw)
    resp = {}
    h._send = lambda code, obj=None, **k: resp.update(code=code, obj=obj)
    if auth_ok:
        h._auth = lambda: True
    h._user = user
    getattr(h, "do_" + method)()
    return resp


# 1
check("1 · homeowner refused /reachability", drive("GET", "/reachability", HOME).get("code"), 403)
check("1 · homeowner refused /assist/audit", drive("GET", "/assist/audit", HOME).get("code"), 403)
check("1 · installer is not refused /assist/audit", drive("GET", "/assist/audit", INST).get("code") != 403)


# 2
class FakeHM:
    AUD_HOME, AUD_INSTALLER = "home", "installer"

    def incidents(self):
        return [{"id": "a", "audience": "home"}, {"id": "b", "audience": "installer"}]

    def for_audience(self, incs, aud):
        return [i for i in incs if i.get("audience") == aud]


_hm0 = srv._healthmon_mod
srv._healthmon_mod = FakeHM()
r = drive("GET", "/health/incidents?audience=installer", HOME)
check("2 · homeowner gets home cards only, whatever ?audience= says", [i["id"] for i in r["obj"]["incidents"]], ["a"])
r = drive("GET", "/health/incidents", INST)
check("2 · installer gets every card", [i["id"] for i in r["obj"]["incidents"]], ["a", "b"])
srv._healthmon_mod = _hm0

# 3
if srv.auth is not None:
    _req0 = srv.auth.REQUIRE
    srv.auth.REQUIRE = True
    _c0 = srv._client

    class _C:
        home_id = "test-home"
    srv._client = _C()
    r = drive("GET", "/health", None)
    srv._client = _c0
    check("3 · /health unsigned is the ping only", sorted(r["obj"].keys()),
          ["home_id", "ok", "state_version", "version"])
    srv.auth.REQUIRE = _req0


# 4
class FakeWatcher:
    def report(self):
        return {"items": [{"entity": "media_player.tv", "unconfirmed": {"state": "off"}},
                          {"entity": "light.lamp"}]}


_w0 = srv._watcher
srv._watcher = FakeWatcher()
r = drive("POST", "/devices/confirm", HOME, {"entity": "light.lamp", "answer": "test"})
check("4 · a device not waiting for a confirmation is refused", r.get("code"), 409)
srv._watcher = _w0

# 5
_a0 = srv.auth
srv.auth = None
h = object.__new__(srv.Handler)
h.path = "/project"
got = {}
h._send = lambda code, obj=None, **k: got.update(code=code)
check("5 · auth missing: a route is refused", (h._auth(), got.get("code")), (False, 503))
h.path = "/health"
check("5 · auth missing: the bare health ping still answers", h._auth(), True)
srv.auth = _a0


# 6
class FakeProauth:
    class AuthError(Exception):
        def __init__(self, r, kind="bad_credentials"):
            super().__init__(r)
            self.kind = kind

    def __init__(self, mode):
        self.mode = mode

    def login(self, u, p):
        if self.mode == "refused":
            raise self.AuthError("wrong", "bad_credentials")
        if self.mode == "unreachable":
            raise self.AuthError("down", "unreachable")
        raise RuntimeError("socket closed")


class FakeProv:
    INSTALLER_USERNAME, INSTALLER_DEFAULT_PW = "installer", "proos-install"

    def __init__(self):
        self.cleared = []

    def clear_installer_must_change(self, uid):
        self.cleared.append(uid)


_p0, _pa0 = srv.provision, srv.proauth
for mode, want_code, want_cleared in (("refused", 200, ["inst"]), ("unreachable", 503, []), ("crash", 503, [])):
    fp = FakeProv()
    srv.provision, srv.proauth = fp, FakeProauth(mode)
    r = drive("POST", "/users/change-password", INST, {})
    check("6 · default %s → %s, flag cleared=%s" % (mode, want_code, bool(want_cleared)),
          (r.get("code"), fp.cleared), (want_code, want_cleared))
srv.provision, srv.proauth = _p0, _pa0

# 7
check("7 · question then yes is proven", A._consent_proven(
    [{"role": "assistant", "content": "Want me to unlock the front door?"}], "yes please"), True)
check("7 · a yes with no question before it is not", A._consent_proven(
    [{"role": "assistant", "content": "The front door is locked."}], "yes"), False)
check("7 · 'yes, no wait' is not a yes", A._consent_proven(
    [{"role": "assistant", "content": "Unlock it?"}], "yes no wait"), False)
check("7 · no conversation, no consent", A._consent_proven([], "yes"), False)


class FakeClient:
    def __init__(self):
        self.calls = []

    def _req(self, m, path, body=None):
        self.calls.append(path)
        return {}


fc = FakeClient()
run = A.ToolRunner(fc, None, None, dict(HOME))
run.consent_ok = False
out = run.t_lock_control({"entity_id": "lock.front", "action": "unlock", "confirmed": True})
check("7 · unlock with the flag but no proven yes is refused, nothing sent",
      (bool(out.get("needs_confirmation")), fc.calls), (True, []))
run.consent_ok = True
out = run.t_lock_control({"entity_id": "lock.front", "action": "unlock", "confirmed": True})
check("7 · with the proven yes the unlock goes through", fc.calls, ["/api/services/lock/unlock"])
run.consent_ok = False
out = run.t_security_arm({"entity_id": "alarm_control_panel.home", "mode": "disarm", "confirmed": True})
check("7 · disarm without a proven yes is refused", bool(out.get("needs_confirmation")), True)

# 8
eng = A.ToolRunner(FakeClient(), None, None, {"id": "proos-engine", "is_owner": True, "tech": True, "engine": True})
eng._mcp_list = lambda: []
check("8 · engine may not turn a room off", "unattended repair" in str(eng.run("room_off", {"area_id": "x"}).get("error")))
check("8 · engine may not delete a scene", "unattended repair" in str(eng.run("scene_delete", {}).get("error")))
check("8 · engine may not change a room's members", "unattended repair" in str(eng.run("room_member", {}).get("error")))
check("8 · engine may reach device_recover", "unattended repair" not in str(eng.run("device_recover", {}).get("error")))
check("8 · engine may reload an integration", A._engine_refusal(
    "ha_call_service", {"domain": "homeassistant", "service": "reload_config_entry"}), None)
check("8 · engine may not call any other service",
      A._engine_refusal("ha_call_service", {"service": "button.press"}) is not None)

print("\n%d checks passed, %d failed%s" % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

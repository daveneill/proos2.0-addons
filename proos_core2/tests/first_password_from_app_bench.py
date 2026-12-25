"""THE FIRST SIGN-IN'S PASSWORD, FROM THE APP OR THE BROWSER — register 901 (16 Oct 2026).
Run: python3 tests/first_password_from_app_bench.py

Seen on Dave's box after the factory reset: signed in through the app, "Set Your Password" said "Please sign out and log in
again, then set your password" — the page changed the password with the starter password kept from its OWN sign-in form,
and the app signs in natively, so the page never had it. Core set the starter password, so Core replaces it.

DRIVEN: proauth.first_password with the platform stood in (its login flow, token, who-am-I and the self-service
change_password), and the page's handler read for the road it takes without the kept password.
  1  the starter login is the caller → the platform's own change_password runs on THAT user's session, starter → new
  2  a starter that no longer signs in, a login that isn't the caller, or a short password → refused, nothing changed
  3  nothing is kept: the new password is passed to the platform and nowhere else
  4  the page, holding no starter password (the app's road), asks Core instead of telling the person to sign out
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_firstpw_"))

from proos import proauth as PA  # noqa: E402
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


class Platform:
    def __init__(self, password="proos-install", user_id="u_inst"):
        self.password, self.user_id, self.changes = password, user_id, []

    def http(self, base, path, payload=None, token=None, form=False, timeout=15):
        if path == "/auth/login_flow":
            return {"flow_id": "f1"}
        if path.startswith("/auth/login_flow/"):
            ok = payload.get("username") == "installer" and payload.get("password") == self.password
            return {"type": "create_entry", "result": "code1"} if ok else {"type": "form", "errors": {"base": "invalid_auth"}}
        if path == "/auth/token":
            return {"access_token": "acc_" + self.user_id}
        raise AssertionError(path)

    def ws(self, base, token, kind, **kw):
        assert kind == "config/auth_provider/homeassistant/change_password", kind
        assert token == "acc_" + self.user_id
        if kw.get("current_password") != self.password:
            raise RuntimeError("invalid_current_password")
        self.changes.append((token, kw.get("current_password"), kw.get("new_password")))
        self.password = kw.get("new_password")
        return None


def use(pf):
    PA._bases = lambda: [("http://homeassistant:8123", None)]
    PA._http = pf.http
    PA._resolve = lambda base, access: {"id": access.replace("acc_", ""), "tier": "installer", "name": "Installer"}
    ha_ws.ws_command = pf.ws


# 1
pf = Platform(); use(pf)
r = PA.first_password("u_inst", "installer", "proos-install", "Brand-New-Pass")
check("1 · the starter login is the caller: the platform's own change_password runs on that user's session",
      (r, pf.changes), ({"ok": True}, [("acc_u_inst", "proos-install", "Brand-New-Pass")]))
check("1 · …and the starter password no longer signs in", pf.password, "Brand-New-Pass")

# 2
def refused(fn):
    try:
        fn()
        return None
    except PA.AuthError as e:
        return e.kind


pf = Platform(password="already-changed"); use(pf)
check("2 · a starter that no longer signs this login in is refused", refused(lambda: PA.first_password("u_inst", "installer", "proos-install", "Brand-New-Pass")), "bad_credentials")
check("2 · …and nothing changed", pf.changes, [])
pf = Platform(user_id="u_other"); use(pf)
check("2 · the starter login is someone else's: refused", refused(lambda: PA.first_password("u_inst", "installer", "proos-install", "Brand-New-Pass")), "not_you")
check("2 · …nothing changed", pf.changes, [])
check("2 · a password under 6 characters is refused before anything is asked", refused(lambda: PA.first_password("u_inst", "installer", "proos-install", "abc")), "bad_input")

# 3
src = open(os.path.join(HERE, "..", "proos", "proauth.py"), encoding="utf-8").read()
body = src[src.index("def first_password("):src.index("# REGISTER 902")]
check("3 · (spelling) nothing kept: first_password writes no file and no cache", ("open(" in body, "_save_token_cache" in body), (False, False))

# 4 · the page's road (spelling — the page's handler)
P = open(os.path.join(HERE, "..", "apps", "pro.html"), encoding="utf-8").read()
h = P[P.index("async function doChangePassword"):P.index("function openFactoryConfirm")]
check("4 · (spelling) the page with no kept starter password asks Core's /users/first-password — never 'sign out and log in again'",
      ("/users/first-password" in h, "textContent='Please sign out and log in again" in h), (True, False))
srv = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
arm = srv[srv.index('if parts == ["users", "first-password"]:'):srv.index('if parts == ["users", "change-password"]:')]
check("4 · (spelling) Core's route: only while this login must change, and the starter must be refused before the flag clears",
      ("installer_must_change(u.get(\"id\"))" in arm, arm.index("proauth.login(") < arm.index("clear_installer_must_change")), (True, True))

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

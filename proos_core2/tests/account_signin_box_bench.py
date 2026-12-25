"""THE BOX SIDE OF THE ONE PROOS ACCOUNT — the platform's command-line sign-in, Core's check, the box's own copy (970rr).
Run: python3 tests/account_signin_box_bench.py

Dave, 23 Oct 17:25/17:29: one account on Connect, like Control4; the box keeps its own one-way copy so a home signs in
with the internet down; existing (installer) logins untouched.

DRIVEN (the real proos.accountsignin; the program it writes is RUN as the platform runs it — a process with `username`
and `password` in its environment — against a real HTTP server answering with the real check; Connect is faked):
 1. the program, run: a ProOS account Connect says yes to → exit 0, `name = …`, `group = system-users` (never the
    platform's admin default), `local_only = false`; a no → exit 1 and nothing printed; a wrong key → exit 1
 2. Connect yes → a salted one-way copy is kept (never the password); Connect UNREACHABLE → the copy lets the same
    person in (by: box-copy); a wrong password against the copy → no; nobody with no copy → no
 3. Connect says NO to the password the copy holds (changed, unlinked) → the copy is dropped, so internet-down cannot
    use the stale one; a typo never drops it;
    Connect answering with an error (this box revoked) is a no, never "unreachable"
 4. tries per username are limited
 5. the platform's configuration: the ProOS sign-in added with the platform's own local sign-in FIRST; added once;
    a homeassistant: section Core did not write is never edited (conflict); undo puts back exactly what was there
 6. upkeep: ProOS-account users on the box are switched on/off to match Connect's list; the box's own logins never
    touched; a person no longer listed loses the copy
 7. Core routes /signin/check without a login but only with the box's sign-in key, and tells the caller yes/no only
 8. the dashboard's sign-in sends an email to the ProOS sign-in and keeps box logins on the local one
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import threading
import urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
_D = tempfile.mkdtemp(prefix="proos_acsb_")
os.environ["PROOS_DATA_DIR"] = os.path.join(_D, "data")
os.makedirs(os.environ["PROOS_DATA_DIR"])
CFG = os.path.join(_D, "config")
os.makedirs(CFG)

from proos import accountsignin as A  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  %s  wanted %r got %r" % (name, want, got))


ACCOUNTS = {"dave@example.com": ("right-password", "Dave", "homeowner")}
CONNECT = {"mode": "up"}


def fake_verify(u, pw):
    if CONNECT["mode"] == "down":
        raise urllib.error.URLError("no route")
    if CONNECT["mode"] == "revoked":
        raise urllib.error.HTTPError("x", 403, "unknown box", {}, None)
    row = ACCOUNTS.get(u)
    if row and row[0] == pw:
        return {"ok": True, "name": row[1], "role": row[2]}
    return {"ok": False}


class Core(BaseHTTPRequestHandler):                    # the route, as server.py answers it (pinned in 7)
    def log_message(self, *a):
        pass

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        b = json.loads(self.rfile.read(n) or b"{}")
        if not A.key_ok(self.headers.get(A.HEADER) or ""):
            out, code = {"ok": False}, 403
        else:
            r = A.check(b.get("u"), b.get("pw"), verify=fake_verify)
            out, code = ({"ok": True, "name": r.get("name")} if r.get("ok") else {"ok": False}), 200
        raw = json.dumps(out).encode()
        self.send_response(code)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)


srv = ThreadingHTTPServer(("127.0.0.1", 0), Core)
threading.Thread(target=srv.serve_forever, daemon=True).start()
A.CORE_PORT = srv.server_address[1]
A.write_program(config_dir=CFG, host="127.0.0.1")
PROG = os.path.join(CFG, A.PROGRAM_DIR, A.PROGRAM_NAME)


def run(u, pw):
    p = subprocess.run([sys.executable, PROG], env={"username": u, "password": pw, "PATH": os.environ.get("PATH", "")},
                       capture_output=True, text=True, timeout=30)
    return p.returncode, [ln.strip() for ln in p.stdout.splitlines() if ln.strip()]


def reset():
    A._tries.clear()


# 1
reset()
check("1 · run as the platform runs it: a yes → exit 0 with the name, ordinary-user group, not home-only",
      run(" dave@example.com ", "right-password"), (0, ["name = Dave", "group = system-users", "local_only = false"]))
check("  …a no → exit 1, nothing printed", run("dave@example.com", "wrong"), (1, []))
good_key = open(os.path.join(CFG, A.PROGRAM_DIR, A.KEY_NAME)).read()
open(os.path.join(CFG, A.PROGRAM_DIR, A.KEY_NAME), "w").write("not-the-key")
check("  …a wrong sign-in key → exit 1", run("dave@example.com", "right-password")[0], 1)
open(os.path.join(CFG, A.PROGRAM_DIR, A.KEY_NAME), "w").write(good_key)
check("  …the key file is readable by its owner only", oct(os.stat(os.path.join(CFG, A.PROGRAM_DIR, A.KEY_NAME)).st_mode & 0o777),
      "0o600")

# 2
reset()
copies = json.load(open(os.path.join(os.environ["PROOS_DATA_DIR"], "account_copies.json")))
check("2 · Connect yes → a salted one-way copy is kept, never the password",
      (sorted(copies), "right-password" in json.dumps(copies), len(copies["dave@example.com"]["salt"])),
      (["dave@example.com"], False, 32))
CONNECT["mode"] = "down"
r = A.check("dave@example.com", "right-password", verify=fake_verify)
check("  …Connect unreachable: the copy lets the same person in", (r.get("ok"), r.get("by"), r.get("name")),
      (True, "box-copy", "Dave"))
check("  …run as the platform runs it, internet down: still exit 0", run("dave@example.com", "right-password")[0], 0)
check("  …a wrong password against the copy → no", A.check("dave@example.com", "nope", verify=fake_verify).get("ok"), False)
check("  …someone with no copy on this box → no", A.check("sam@example.com", "x", verify=fake_verify).get("ok"), False)
CONNECT["mode"] = "up"
reset()
A.check("dave@example.com", "typo-password", verify=fake_verify)
check("  …a mistyped password (Connect says no) never costs the copy", "dave@example.com" in A._copies(), True)

# 3
reset()
CONNECT["mode"] = "up"
ACCOUNTS["dave@example.com"] = ("changed-password", "Dave", "homeowner")
A.check("dave@example.com", "right-password", verify=fake_verify)
CONNECT["mode"] = "down"
check("3 · Connect said no (password changed) → the copy is dropped; internet-down cannot use the stale one",
      A.check("dave@example.com", "right-password", verify=fake_verify).get("ok"), False)
CONNECT["mode"] = "up"
A.check("dave@example.com", "changed-password", verify=fake_verify)
CONNECT["mode"] = "revoked"
check("  …Connect answering with an error (box revoked) is a no, never treated as unreachable",
      A.check("dave@example.com", "changed-password", verify=fake_verify).get("ok"), False)
CONNECT["mode"] = "up"

# 4
reset()
oks = [A.check("x@example.com", "y", verify=fake_verify).get("why") for _ in range(A.TRIES + 1)]
check("4 · tries per username are limited", (oks[A.TRIES - 1], oks[-1]), ("Connect said no", "too many tries"))

# 5
yaml = os.path.join(CFG, "configuration.yaml")
FRESH = "default_config:\n\nautomation: !include automations.yaml\n"
open(yaml, "w").write(FRESH)
first = A.ensure_config(CFG)
text = open(yaml).read()
check("5 · the ProOS sign-in is added, the platform's own local sign-in listed FIRST",
      (first, text.index("type: homeassistant") < text.index("type: command_line"), "meta: true" in text,
       A.PROGRAM_PATH_IN_PLATFORM in text, text.startswith(FRESH)), ("added", True, True, True, True))
check("  …added once", (A.ensure_config(CFG), open(yaml).read().count("auth_providers")), ("present", 1))
check("  …undo puts back exactly what was there", (A.undo_config(CFG), open(yaml).read()), ("restored", FRESH))
open(yaml, "w").write("homeassistant:\n  name: Theirs\n")
check("  …a homeassistant: section Core did not write is never edited",
      (A.ensure_config(CFG), open(yaml).read()), ("conflict", "homeassistant:\n  name: Theirs\n"))

# 6
USERS = [{"id": "u1", "username": "dave@example.com", "is_active": False, "credentials": [{"type": "command_line"}]},
         {"id": "u2", "username": "sam@example.com", "is_active": True, "credentials": [{"type": "command_line"}]},
         {"id": "u3", "username": "installer", "is_active": True, "credentials": [{"type": "homeassistant"}]}]
CALLS = []


def ws(t, **kw):
    if t == "config/auth/list":
        return USERS
    CALLS.append((t, kw))
    return {}


A._keep_copy("sam@example.com", "pw-sam-1234", "Sam", "guest")
got = A.upkeep([{"u": "dave@example.com", "name": "Dave", "role": "homeowner"}], ws)
check("6 · upkeep: a listed account is switched on, an unlisted one off",
      sorted((kw["user_id"], kw["is_active"]) for _, kw in CALLS), [("u1", True), ("u2", False)])
check("  …the box's own logins are never touched", any(kw["user_id"] == "u3" for _, kw in CALLS), False)
check("  …a person no longer listed loses the copy", "sam@example.com" in A._copies(), False)

# 7 · server.py (read: the route's gate and answer)
S = open(os.path.join(os.path.dirname(HERE), "server.py"), encoding="utf-8").read()
i = S.find('if _p == "signin/check":')
seg = S[i:i + 1200]
check("7 · Core routes /signin/check open (POST only) and in the open list",
      ('if path == "signin/check" and self.command == "POST":' in S and '"signin/check")' in S), True)
check("  …but refuses without the box's sign-in key, and answers yes/no and a name only",
      (i > 0, "key_ok(" in seg and "403" in seg, '{"ok": True, "name": _sr.get("name")}' in seg and '"why"' not in
       seg.split("return self._send(200")[1][:120]), (True, True, True))
Z = open(os.path.join(os.path.dirname(HERE), "zipfiles.txt"), encoding="utf-8").read().split()
check("  …and the module ships in the Core zip", "proos/accountsignin.py" in Z, True)

# 8 · the dashboard's sign-in (read: the rule an email follows)
DSH = open(os.path.join(os.path.dirname(HERE), "apps", "dashboard.html"), encoding="utf-8").read()
check("8 · the dashboard: a login with an @ is a ProOS account → the box's ProOS sign-in; box logins keep the local one",
      ("const _proosAccount=String(user||'').indexOf('@')>0;" in DSH,
       "handler:[_proosAccount?'command_line':'homeassistant',null]" in DSH,
       "window.PROOS_FRONT_DOOR && !_proosAccount" in DSH,
       '<div class="setup-field-label">Email or Username</div>' in DSH), (True, True, True, True))

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

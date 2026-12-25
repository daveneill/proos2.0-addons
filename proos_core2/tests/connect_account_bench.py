"""ONE PROOS ACCOUNT ON CONNECT, LIKE CONTROL4 — the account, the app's sign-in and the box's question (register 970rr).
Run: python3 tests/connect_account_bench.py

Dave, 23 Oct 17:25: one account on Connect, like Control4. 17:29 rulings: the username is the email; the installer sets
a first password and the homeowner changes it in the app; the box keeps its own copy for internet-down; existing logins
stay until the new way is seen working.

DRIVEN — the real Connect relay (LIVE/connect/relay/relay.py) over real HTTP:
 1. a NEW person on the admin page must be an email; an existing login ("home") can still be updated
 2. a password set by the installer is marked temporary; the app is told to ask for a new one
 3. the app's sign-in: right email + password → name, role and the homes it opens (with their app addresses);
    a wrong password and an unknown email get the SAME answer; installer/protech accounts open no home in the app
 4. a home whose remote access is off, or suspended, is not offered
 5. the person changes the temporary password; the old one stops working; the flag clears
 6. the box's question: only an approved box, only about ITSELF — a person linked to another home is refused here
 7. the box's people list: this home's accounts only, never a password
 8. sign-in attempts are limited per address
 9. "Forgot Password?" marks the person on the admin page (same answer for any email); a new first password answers it
"""
import json
import os
import sys
import tempfile
import threading
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
_D = tempfile.mkdtemp(prefix="proos_acct_")
os.environ["PROOS_CONNECT_DIR"] = os.path.join(_D, "connect")
os.environ["PROOS_CONNECT_HOMES"] = os.path.join(_D, "pub", "homes.caddy")

import importlib.util                                               # noqa: E402

_spec = importlib.util.spec_from_file_location("relay", os.path.join(HERE, "..", "..", "connect", "relay", "relay.py"))
relay = importlib.util.module_from_spec(_spec)                      # the real Connect relay, run here
_spec.loader.exec_module(relay)

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


relay.publish_homes = lambda st=None: "skipped"
srv = relay.ThreadingHTTPServer(("127.0.0.1", 0), relay.H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
B = "http://127.0.0.1:%d" % srv.server_address[1]
_real_sleep = relay.time.sleep
relay.time.sleep = lambda s: None                                  # the deliberate pause on a wrong password


def post(path, body, headers=None, form=False):
    data = urllib.parse.urlencode(body, doseq=True).encode() if form else json.dumps(body).encode()
    ct = "application/x-www-form-urlencoded" if form else "application/json"
    req = urllib.request.Request(B + path, data=data, method="POST", headers=dict({"Content-Type": ct}, **(headers or {})))
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            raw = r.read()
            return r.status, (json.loads(raw) if not form else raw.decode())
    except urllib.error.HTTPError as e:
        raw = e.read()
        try:
            return e.code, json.loads(raw)
        except Exception:  # noqa: BLE001
            return e.code, raw.decode()


def box(bid, secret, name, remote=True, plan="trial", port=20001):
    st = relay.load()
    st["boxes"][bid] = {"secret_hash": relay._h(secret), "status": "approved", "name": name, "remote": remote,
                        "plan": plan, "ssh_key": "ssh-ed25519 AAAA", "port": port}
    relay.save(st)
    return {"X-ProOS-Box": bid, "Authorization": "Bearer " + secret}


H1 = box("px-beta", "b" * 40, "Home Beta", port=20001)
H2 = box("px-home", "h" * 40, "Home", port=20002)
box("px-off", "o" * 40, "Remote Off", remote=False, port=20003)
st = relay.load()
st["admin"] = relay._pw_hash("admin-password-1")
st["people"]["home"] = {"name": "Old Login", "role": "homeowner", "homes": ["px-beta"], "pw": relay._pw_hash("old-login-pw")}
relay.save(st)
relay._sessions["adm"] = relay.time.time() + 600
ADM = {"Cookie": "pc=adm"}

# 1
code, page = post("/admin/person", {"u": "Bec", "name": "Bec", "pw": "first-password-1", "role": "homeowner",
                                    "homes": ["px-beta"]}, ADM, form=True)
check("1 · a new person on the admin page must be an email", ("their email address" in page, "bec" in relay.load()["people"]),
      (True, False))
post("/admin/person", {"u": "Dave@Example.com.au", "name": "Dave", "pw": "first-password-1", "role": "homeowner",
                       "homes": ["px-beta", "px-home", "px-off"]}, ADM, form=True)
post("/admin/person", {"u": "tech@example.com", "name": "Tech", "pw": "first-password-1", "role": "installer",
                       "homes": ["px-beta"]}, ADM, form=True)
post("/admin/person", {"u": "home", "name": "Old Login", "role": "family", "homes": ["px-beta"]}, ADM, form=True)
people = relay.load()["people"]
check("  …an email is accepted (kept lower-case); an existing login can still be updated",
      ("dave@example.com.au" in people, people["home"]["role"]), (True, "family"))

# 2
check("2 · a password the installer set is marked temporary", people["dave@example.com.au"].get("pw_temp"), True)

# 3
relay._login_tries.clear()
code, got = post("/connect/signin", {"u": " Dave@example.com.au ", "pw": "first-password-1"})
check("3 · the app's sign-in: name, role, and the homes it opens with their app addresses — and asked to change",
      (code, got.get("name"), got.get("role"), sorted(h["name"] for h in got.get("homes") or []), got.get("change_password")),
      (200, "Dave", "homeowner", ["Home", "Home Beta"], True))
check("  …each home carries its app address", all(h["url"] == relay.app_url(relay.load()["boxes"][h["id"]])
                                                 for h in got.get("homes") or []))
w1 = post("/connect/signin", {"u": "dave@example.com.au", "pw": "wrong-password"})
w2 = post("/connect/signin", {"u": "nobody@example.com", "pw": "wrong-password"})
check("  …a wrong password and an unknown email get the same answer", (w1, w2[0]), ((401, w2[1]), 401))
check("  …an installer account opens no home in the app (installers use the box's own login, like Composer)",
      post("/connect/signin", {"u": "tech@example.com", "pw": "first-password-1"})[1].get("homes"), [])

# 4
check("4 · a home whose remote access is off is not offered", "Remote Off" in json.dumps(got.get("homes")), False)

# 5
relay._login_tries.clear()
code, _ = post("/connect/password", {"u": "dave@example.com.au", "pw": "first-password-1", "new": "daves-own-password"})
check("5 · the person changes the first password", code, 200)
check("  …the old one stops working, the new one works, the flag clears",
      (post("/connect/signin", {"u": "dave@example.com.au", "pw": "first-password-1"})[0],
       post("/connect/signin", {"u": "dave@example.com.au", "pw": "daves-own-password"})[1].get("change_password")),
      (401, False))
check("  …a short new password is refused",
      post("/connect/password", {"u": "dave@example.com.au", "pw": "daves-own-password", "new": "short"})[0], 400)

# 6
check("6 · the box's question: right password, linked here → the name and role",
      post("/v1/verify", {"u": "dave@example.com.au", "pw": "daves-own-password"}, H1)[1],
      {"ok": True, "name": "Dave", "role": "homeowner"})
check("  …wrong password → no", post("/v1/verify", {"u": "dave@example.com.au", "pw": "nope"}, H1)[1], {"ok": False})
post("/admin/person", {"u": "sam@example.com", "name": "Sam", "pw": "first-password-1", "role": "guest",
                       "homes": ["px-home"]}, ADM, form=True)
check("  …a person linked to ANOTHER home is refused at this one",
      (post("/v1/verify", {"u": "sam@example.com", "pw": "first-password-1"}, H1)[1],
       post("/v1/verify", {"u": "sam@example.com", "pw": "first-password-1"}, H2)[1].get("role")), ({"ok": False}, "guest"))
check("  …an installer account is not let in on Connect's word",
      post("/v1/verify", {"u": "tech@example.com", "pw": "first-password-1"}, H1)[1], {"ok": False})
check("  …only an approved box may ask",
      post("/v1/verify", {"u": "dave@example.com.au", "pw": "daves-own-password"},
           {"X-ProOS-Box": "px-beta", "Authorization": "Bearer " + "x" * 40})[0], 403)

# 7
got7 = post("/v1/people", {}, H1)[1].get("people") or []
check("7 · the box's people list: this home's accounts only", [p["u"] for p in got7], ["dave@example.com.au", "home"])
check("  …never a password", "pw" in json.dumps(got7), False)

# 9 · "Forgot Password?" (Dave, 18:44) — the ask reaches the installer's page; answered by saving a new first password
relay._login_tries.clear()
k1 = post("/connect/forgot", {"u": "Dave@example.com.au"})
k2 = post("/connect/forgot", {"u": "nobody@example.com"})
check("9 · Forgot Password: the same answer whether the email exists or not", (k1, k2[0]), ((200, k2[1]), 200))
check("  …the person is marked on the admin page", "ASKED FOR A NEW PASSWORD" in relay.H._people_html(None, relay.load()),
      True)
post("/admin/person", {"u": "dave@example.com.au", "name": "Dave", "pw": "a-new-first-pw", "role": "homeowner",
                       "homes": ["px-beta"]}, ADM, form=True)
pd = relay.load()["people"]["dave@example.com.au"]
check("  …a new first password saved for them answers it, and they are asked to choose their own again",
      ("reset_asked" in pd, pd.get("pw_temp")), (False, True))

# 8
relay._login_tries.clear()
codes = [post("/connect/signin", {"u": "x@example.com", "pw": "y"})[0] for _ in range(relay.LOGIN_TRIES + 1)]
check("8 · sign-in attempts are limited per address", (codes[relay.LOGIN_TRIES - 1], codes[-1]), (401, 429))

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

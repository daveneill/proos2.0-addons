"""THE SAME BOX COMES BACK BY ITSELF — register 983 (and one list 10.26).
Run: python3 tests/connect_reflash_takes_its_place_bench.py

Dave, 25 Oct 2026: after reflashing the G-Flip the old home stayed on Connect for ever and his account had to be moved by
hand — "this process would all be automatic". Like Control4 / Savant / Sonos, a box is now known by its hardware.
DRIVEN — the real Connect relay over real HTTP, and Core's own fingerprint:
 1. Core's fingerprint: one-way, the same for the same box, none for a box with only a random id
 2. a reflashed box (new id, same hardware) from the SAME address takes the old home's place at once: approved, the
    same app address (port), subscription, remote and installer settings; every person linked to the old home now
    linked to it; the old entry gone — nobody touched anything
 3. the same hardware from ANOTHER address waits: "Replaces <home>"; the one Approve carries it all over
 4. a box with no matching hardware is a new box: it waits for Approve, nothing is taken
 5. a fingerprint, once kept, is never changed by a later enrol (no box can re-label itself onto another's hardware)
 6. 10.26: a revoked home can be removed (its people's ticks go with it); an approved one cannot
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
sys.path.insert(0, os.path.dirname(HERE))
_D = tempfile.mkdtemp(prefix="proos_reflash_")
os.environ["PROOS_CONNECT_DIR"] = os.path.join(_D, "connect")
os.environ["PROOS_CONNECT_HOMES"] = os.path.join(_D, "pub", "homes.caddy")
os.environ["PROOS_DATA_DIR"] = os.path.join(_D, "data")

import importlib.util                                               # noqa: E402

_spec = importlib.util.spec_from_file_location("relay", os.path.join(HERE, "..", "..", "connect", "relay", "relay.py"))
relay = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(relay)
from proos import connectvoice as cv                                # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  %s\n      wanted %r\n      got    %r" % (name, want, got))


relay.publish_homes = lambda st=None: "skipped"
srv = relay.ThreadingHTTPServer(("127.0.0.1", 0), relay.H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
B = "http://127.0.0.1:%d" % srv.server_address[1]


def post(path, body, headers=None, form=False):
    data = urllib.parse.urlencode(body, doseq=True).encode() if form else json.dumps(body).encode()
    ct = "application/x-www-form-urlencoded" if form else "application/json"
    req = urllib.request.Request(B + path, data=data, method="POST", headers=dict({"Content-Type": ct}, **(headers or {})))
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            raw = r.read()
            return r.status, (json.loads(raw) if not form else raw.decode())
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()


def enrol(bid, secret, hw, frm, name="home"):
    body = {"box_id": bid, "secret": secret, "home_id": "home", "name": name, "core": "1.0.1110"}
    if hw:
        body["hw"] = hw
    return post("/v1/enroll", body, {"X-Forwarded-For": frm})


# ── 1 · Core's fingerprint ───────────────────────────────────────────────────
G = cv.hw_fingerprint("mac:c8ffbf0dc900")
check("1 · Core's fingerprint is one-way (no MAC in it), 64 hex", (len(G), "c8ffbf0dc900" in G, all(c in "0123456789abcdef" for c in G)),
      (64, False, True))
check("  …the same box gives the same fingerprint", cv.hw_fingerprint("mac:c8ffbf0dc900"), G)
check("  …another box another one", cv.hw_fingerprint("mac:c8ffbf0dc902") != G, True)
check("  …a box with only a random id sends none", cv.hw_fingerprint("rnd:1234abcd"), "")

# ── the house before the reflash: Home Beta, approved, Dave linked ───────────
st = relay.load()
st["admin"] = relay._pw_hash("admin-password-1")
st["people"]["dave@example.com"] = {"name": "Dave", "role": "homeowner", "homes": ["px-oldbox1", "px-otherbx"]}
st["boxes"]["px-otherbx"] = {"secret_hash": relay._h("o" * 40), "status": "approved", "name": "Home", "port": 20002}
relay.save(st)
enrol("px-oldbox1", "a" * 40, G, "167.179.131.107", "Home Beta")
st = relay.load()
st["boxes"]["px-oldbox1"].update({"status": "approved", "port": 20001, "plan": "monthly", "remote": True,
                              "installer_access": "always", "replies": 83})
relay.save(st)
relay._sessions["adm"] = relay.time.time() + 600
ADM = {"Cookie": "pc=adm"}

# ── 2 · reflashed, back from the same house ──────────────────────────────────
code, got = enrol("px-newbox1", "n" * 40, G, "167.179.131.107", "Home Beta")
st = relay.load()
nb = st["boxes"].get("px-newbox1") or {}
check("2 · the reflashed box is approved by itself", (code, got.get("status")), (200, "approved"))
check("  …with the old home's app address, subscription, remote and installer settings",
      (nb.get("port"), nb.get("plan"), nb.get("remote"), nb.get("installer_access")), (20001, "monthly", True, "always"))
check("  …Dave is linked to it — the other home untouched", st["people"]["dave@example.com"]["homes"], ["px-newbox1", "px-otherbx"])
check("  …the old entry is gone", "px-oldbox1" in st["boxes"], False)
req = urllib.request.Request(B + "/admin", headers=ADM)
page = urllib.request.urlopen(req, timeout=5).read().decode()
check("  …the admin page says what happened", "Took the place of Home Beta by itself" in page, True)

# ── 3 · reflashed again, this time at the office ─────────────────────────────
code, got = enrol("px-office1", "f" * 40, G, "203.0.113.9", "Home Beta")
st = relay.load()
check("3 · the same hardware from another address waits", (got.get("status"), st["boxes"]["px-office1"].get("replaces")),
      ("pending", "px-newbox1"))
page = urllib.request.urlopen(urllib.request.Request(B + "/admin", headers=ADM), timeout=5).read().decode()
check("  …the admin page says it replaces Home Beta", "Replaces Home Beta (the same box)" in page, True)
post("/admin/box", {"id": "px-office1", "do": "approve"}, ADM, form=True)
st = relay.load()
check("  …one Approve carries it all over and the old entry goes",
      (st["boxes"]["px-office1"].get("status"), st["boxes"]["px-office1"].get("port"), "px-newbox1" in st["boxes"],
       st["people"]["dave@example.com"]["homes"]), ("approved", 20001, False, ["px-office1", "px-otherbx"]))

# ── 4 · a genuinely new box ──────────────────────────────────────────────────
code, got = enrol("px-client1", "c" * 40, cv.hw_fingerprint("mac:00163e000001"), "167.179.131.107", "Client")
st = relay.load()
check("4 · a box with no matching hardware waits for Approve, nothing taken",
      (got.get("status"), st["boxes"]["px-client1"].get("replaces"), st["boxes"]["px-office1"].get("status")),
      ("pending", None, "approved"))
code, got = enrol("px-nohw001", "z" * 40, "", "167.179.131.107", "No Hardware Id")
check("  …and one with no fingerprint at all is a new box", got.get("status"), "pending")

# ── 5 · a kept fingerprint never changes ─────────────────────────────────────
enrol("px-client1", "c" * 40, G, "167.179.131.107", "Client")
st = relay.load()
check("5 · a later enrol cannot re-label a box onto another's hardware",
      (st["boxes"]["px-client1"]["hw"] == G, st["boxes"]["px-client1"].get("status"), "px-office1" in st["boxes"]),
      (False, "pending", True))

# ── 6 · 10.26: removing a scrapped box ───────────────────────────────────────
post("/admin/box", {"id": "px-otherbx", "do": "remove"}, ADM, form=True)
check("6 · an approved home cannot be removed", "px-otherbx" in relay.load()["boxes"], True)
post("/admin/box", {"id": "px-otherbx", "do": "revoke"}, ADM, form=True)
page = urllib.request.urlopen(urllib.request.Request(B + "/admin", headers=ADM), timeout=5).read().decode()
check("  …a revoked one shows Remove", 'value=remove><button class=grey>Remove</button>' in page, True)
post("/admin/box", {"id": "px-otherbx", "do": "remove"}, ADM, form=True)
st = relay.load()
check("  …and goes, its people's ticks with it", ("px-otherbx" in st["boxes"], st["people"]["dave@example.com"]["homes"]),
      (False, ["px-office1"]))

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

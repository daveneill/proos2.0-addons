"""THE FOUR TIERS — Developer · Tech · Installer · Homeowner. Register 721.
Run: python3 tests/four_tiers_bench.py

Dave, 8 Oct 2026: "We also need to standardise the tiers as developer / tech / installer as Homeowner is the
owner as that's what clashes as you have been classing developer as owner" … "Just four tiers".

WHAT WAS WRONG (read in the code): the Developer (Protech's servicing account, which the platform marks with its
own is_owner flag) was reported as "owner" by Core's sign-in answer, by Assist, and shown as "Owner" in Pro and
on the dashboard; the homeowner was "user" in one place, "homeowner" in another, plus a fifth "Read-only" role;
and three functions in Core answered "which tier" in two different orders.

DRIVEN: users.tier / tier_of (the one answer); Core's real /whoami handler with each kind of person; Assist's
tier and its pro gate; the sign-in refusing a Homeowner. READ: no second copy of the ladder left in Core, no
"owner"/"user" tier words, no Read-only role; Pro, the dashboard and the app speak the four words.
"""
import importlib.util
import io
import json
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
LIVE = os.path.join(ROOT, "..")
sys.path.insert(0, ROOT)
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_tiers_"))

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


def read(*p):
    with open(os.path.join(*p), encoding="utf-8") as fh:
        return fh.read()


from proos import users  # noqa: E402

# ── 1 · the one answer ─────────────────────────────────────────────────────
check("the four tiers, in the product's words", users.TIERS, ("developer", "tech", "installer", "homeowner"))
check("Developer, Tech and Installer are the professionals", users.PRO_TIERS, ("developer", "tech", "installer"))
check("the platform's own owner flag is the Developer", users.tier(True, True, False), "developer")
check("  …even if the tech flag is also set", users.tier(True, True, True), "developer")
check("an admin with ProOS's tech flag is a Tech", users.tier(False, True, True), "tech")
check("an admin is an Installer", users.tier(False, True, False), "installer")
check("everyone else is a Homeowner", users.tier(False, False, False), "homeowner")
check("a tech flag without platform admin is not a Tech (Core only ever makes a Tech an admin)", users.tier(False, False, True), "homeowner")
check("tier_of reads a platform record (config/auth/list shape: admin)", users.tier_of({"id": "x", "admin": True, "tech": False}), "installer")
check("tier_of reads a request user (is_owner)", users.tier_of({"id": "y", "is_owner": True}), "developer")
check("the Users list carries each person's tier", users._normalise({"id": "z", "group_ids": ["system-users"]})["tier"], "homeowner")
check("no Read-only role any more", "readonly" in users._ROLE_GROUP, False)
try:
    users.set_role(lambda *a, **k: None, "u", "readonly")
    check("asking for Read-only is refused", False)
except ValueError:
    check("asking for Read-only is refused", True)

# ── 2 · Core's sign-in answer, driven ──────────────────────────────────────
_spec = importlib.util.spec_from_file_location("proserver_tiers", os.path.join(ROOT, "server.py"))
srv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(srv)
TECHS = {"t1"}
srv.users.is_tech = lambda uid: uid in TECHS


def whoami(user):
    h = object.__new__(srv.Handler)
    h.path, h.command = "/whoami", "GET"
    h.headers = {"Content-Length": "0"}
    h.rfile = io.BytesIO(b"")
    out = {}
    h._send = lambda code, obj=None, **k: out.update(code=code, obj=obj)
    h._auth = lambda: True
    h._user = user
    h.do_GET()
    return (out.get("obj") or {}).get("tier")


check("/whoami: the Developer account says developer, never owner", whoami({"id": "d1", "is_owner": True, "is_admin": True}), "developer")
check("/whoami: a Tech says tech", whoami({"id": "t1", "is_admin": True}), "tech")
check("/whoami: an Installer says installer", whoami({"id": "i1", "is_admin": True}), "installer")
check("/whoami: a Homeowner says homeowner, never user", whoami({"id": "h1"}), "homeowner")
check("the room doors open to a Developer as to a Tech", srv._project_caller({"id": "d1", "is_owner": True}), "tech")
check("  …to an Installer as an installer, and not at all to a Homeowner",
      (srv._project_caller({"id": "i1", "is_admin": True}), srv._project_caller({"id": "h1"})), ("installer", None))

# ── 3 · Assist ─────────────────────────────────────────────────────────────
from proos import assist as A  # noqa: E402

check("Assist names the Developer as developer", A._tier({"id": "d1", "is_owner": True}), "developer")
check("Assist's pro gate holds for all three professionals and no one else",
      [A._is_pro(u) for u in ({"is_owner": True}, {"is_admin": True, "tech": True}, {"is_admin": True}, {})],
      [True, True, True, False])

# ── 4 · one copy of the ladder in Core ─────────────────────────────────────
core_src = read(ROOT, "server.py") + read(ROOT, "proos", "proauth.py") + read(ROOT, "proos", "assist.py")
check("no tier is spelled \"owner\" anywhere in Core", re.findall(r'tier\s*=\s*"owner"|return "owner"', core_src), [])
check("no tier is spelled \"user\" anywhere in Core", re.findall(r'tier\s*=\s*"user"|\["tier"\]\s*==\s*"user"', core_src), [])
check("the sign-in refuses a Homeowner by the tier word", '"tier"] == "homeowner"' in read(ROOT, "proos", "proauth.py"))

# ── 5 · the pages and the app speak the four words ─────────────────────────
pro = read(LIVE, "core", "apps", "pro.html")
dash = read(LIVE, "core", "apps", "dashboard.html")
app = read(LIVE, "appshell", "src", "ProOSFace.swift")
check("Pro calls the Developer account _me.developer (no _me.owner left in code)",
      ("_me.developer" in pro, len(re.findall(r"_me\.owner\b", pro))), (True, 0))
check("Pro's badges: Developer · Tech · Installer · Homeowner — no Owner, Pro, User or Read-only",
      all(w in pro for w in ("label:'Developer'", "label:'Tech'", "label:'Installer'", "label:'Homeowner'"))
      and not re.search(r"label:'(Owner|Pro|User|Read-only)'", pro))
check("Pro's role choices are the tiers, no Read-only", "['readonly','Read-only']" not in pro and "value=\"readonly\"" not in pro)
check("the dashboard's badge says Developer and Homeowner, never Owner or User",
      "label:'Developer'" in dash and "label:'Homeowner'" in dash and not re.search(r"label:'(Owner|User)'", dash))
# RE-PINNED, register 722 (Dave, 8 Oct 2026: two apps, "one ProOS and one ProOS Pro"): the face is the APP's now, not
# the tier's; the tier decides only who ProOS Pro lets in — the same four words, and an older Core's "owner" still counts.
check("the app knows the professionals by the four tiers' words",
      '["developer", "tech", "installer", "owner"].contains(tier ?? "")' in app)
check("  …and still understands an older Core's \"owner\", so no order of updates locks a Developer out of ProOS Pro",
      '"owner"]' in app)
check("  …and an unreadable answer is a Homeowner (the safe direction)", '?? "homeowner"' in app)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

"""
Route-gate bench — run: python3 tests/gates_bench.py

THE FIVE CRITICALS (access audit, 3 Aug 2026): several privileged write
routes had NO user check while the tier gate lived only in Pro's UI.
The endpoint is the truth. This bench pins the gates at SOURCE level so
an ungated critical write can never ship again silently.

RULES PINNED
------------
1. users create / password / role / rename / delete: gated (403 without
   an authenticated admin/tech/owner).
2. caller_id NEVER comes from the request body — the mint-yourself-tech
   hole. The string "caller_id\"" as a body read must not exist.
3. /reset, /backups/<slug>/restore, /backups/<slug>/delete and the
   backup DOWNLOAD are gated.
4. /consent requires an authenticated user (the household's control —
   homeowner included, anonymous never).
"""
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
SRC = open(os.path.join(os.path.dirname(__file__), "..", "server.py"),
           encoding="utf-8").read()

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


def block(anchor, span=1400, containing=None):
    """Source window following a route anchor. With `containing`, picks the
    occurrence whose window holds that marker (e.g. the POST twin of a GET
    route that shares the same parts== test)."""
    i = -1
    while True:
        i = SRC.find(anchor, i + 1)
        if i < 0:
            return ""
        w = SRC[i:i + span]
        if containing is None or containing in w:
            return w


GATE = re.compile(r"403")
AUTHED = re.compile(r'getattr\(self, "_user", None\)')

# 1 · users writes gated
for anchor, name in [
    ('if parts == ["users"]:', "create user"),   # containing check below
    ('parts[0] == "users" and parts[2] == "password"', "set password"),
    ('parts[0] == "users" and parts[2] == "role"', "set role"),
    ('parts[0] == "users" and parts[2] == "rename"', "rename user"),
    ('parts[0] == "users" and parts[2] == "delete"', "delete user"),
]:
    b = block(anchor, containing=("create_user" if name == "create user"
                                  else None))
    check(f"{name}: route exists", bool(b))
    check(f"{name}: gated (403 path present)",
          bool(GATE.search(b) and AUTHED.search(b)))

# 2 · the mint-yourself-tech hole: caller_id must never be read from a body
check("caller_id NEVER read from the request body",
      ('get("caller_id")' in SRC), False)
check("caller identity comes from the verified user only",
      SRC.count('caller_id=u.get("id")') >= 2)

# 3 · reset + backups gated
for anchor, name in [
    ('if parts == ["reset"]:', "home reset"),
    ('parts[0] == "backups" and parts[2] == "restore"', "backup restore"),
    ('parts[0] == "backups" and parts[2] == "delete"', "backup delete"),
    ('parts[0] == "backups" and parts[2] == "download"', "backup download"),
]:
    b = block(anchor)
    check(f"{name}: route exists", bool(b))
    check(f"{name}: gated", bool(GATE.search(b) and AUTHED.search(b)))

# 4 · consent requires an authenticated user (never a tech-only gate:
#     consent is the HOUSEHOLD's control)
b = block('if parts == ["consent"]:\n', 1000)
# the POST consent block is the one containing set_grant
if "set_grant" not in b:
    b = block('consent.set_grant', 1000)
    b = SRC[max(0, SRC.find('consent.set_grant') - 800):SRC.find('consent.set_grant') + 200]
check("consent write: requires an authenticated user",
      bool(GATE.search(b) and AUTHED.search(b)))
# PIN REWRITTEN 16 Aug 2026 (Core 1.0.436), not weakened. The old assertion
# was `"is_tech" not in block`, meaning "never TECH-gate consent — the
# homeowner keeps control". The G-19 fix now REFUSES admin/tech (unless
# owner) precisely SO the homeowner keeps control — which necessarily
# mentions is_tech in the refusal, tripping the old string pin against its
# own intent. The intent is unchanged and enforced both ways: the refusal
# exists (checked here) and the full behaviour — installer refused, tech
# refused, homeowner allowed, owner allowed, refusal touches nothing — is
# DRIVEN by consent_tier_bench.py, the product's first route bench.
check("consent write: the HOMEOWNER keeps control — admin/tech are refused",
      'consent belongs to the homeowner' in b)

# 5 · the default-deny floor (Core 1.0.313): every POST needs a user;
#     fleet-config writes need installer tier; only the two bootstrap
#     paths stay open. Household writes must NOT be in the installer list
#     (the dashboard's homeowner flows depend on it).
# (register 309: the box's verified relay to /push sits between the route
# split and the floor, so the window grew; every rule below is unchanged.)
floor = block("def do_POST(self):", 1800)
check("floor: every write requires an authenticated user",
      '"authentication required"' in floor and "_POST_OPEN" in floor)
check("floor: installer class enforced", "_POST_INSTALLER" in floor)
open_m = re.search(r"_POST_OPEN = \(([^)]*)\)", SRC)
# RE-PINNED 13 Sep 2026 (register 438): a third bootstrap path, auth/claim, for the QR's code.
# RE-PINNED 16 Oct 2026 (register 902, Dave: "only support username and password"): the QR and its open claim
# door are gone — back to the two. Nothing else is open (a tighter floor, not a looser one).
check("floor: only the two bootstrap paths are open",
      bool(open_m) and sorted(re.findall(r'"([^"]+)"', open_m.group(1)))
      == ["auth/login", "dashboard/ack"])
inst_m = re.search(r"_POST_INSTALLER = \(([\s\S]*?)\)\n", SRC)
inst = re.findall(r'"([^"]+)"', inst_m.group(1)) if inst_m else []
for p in ("dashboard/publish", "sync", "homekit/", "unifi/", "credentials/",
          "push/config", "net/witnesses", "music/admin-token"):
    check(f"floor: {p} is installer-tier", p in inst)
for p in ("music/favorite", "music/providers", "scenes/photo", "room_order",
          "navcaps", "assist/", "areas/", "journal/note"):
    check(f"floor: {p} stays household (dashboard homeowner flow)",
          any(p.startswith(i) or i.startswith(p) for i in inst), False)

# 5a-bis · the clip-export carve-out (Core, 7 Aug 2026). Tapping a camera
#   event on the DASHBOARD exports the clip via POST unifi/protect/video/export.
#   The default-deny floor (1.0.313) added "unifi/" as installer-tier for the
#   config writes — and swept the homeowner's clip export in with it, so every
#   event tap 403'd "installer access required" and the player fell back to the
#   live camera. A clip export is the homeowner watching their OWN footage
#   (they already see the live feed + thumbnails) — HOUSEHOLD, not commissioning.
#   Pinned: an exact-path allowlist exempts ONLY the export, and the gate
#   consults it — while every other unifi/ write stays installer.
hh_m = re.search(r"_POST_HOUSEHOLD = \(([\s\S]*?)\)\n", SRC)
hh = re.findall(r'"([^"]+)"', hh_m.group(1)) if hh_m else []
# RE-PINNED 7 Oct 2026 (registers 699/700, Dave: "Everything needs to support Unifi API not reverse
# engineered"): the clip export used the private Protect API and is deleted, so its carve-out is gone. The
# homeowner's camera write that remains is TALK, and it lives at protect/talk — outside every installer
# prefix, so no carve-out is needed. Pinned both ways.
check("the clip-export carve-out is gone with the export (official API only)",
      "unifi/protect/video/export" not in hh and "video/export" not in SRC.split("_POST_HOUSEHOLD", 1)[1][:200])
check("household talk (protect/talk) is not installer-tier",
      not "protect/talk/x/start".startswith(tuple(inst)))
check("carve-out is an EXACT path, not a broad prefix (config writes stay gated)",
      all(x.count("/") >= 2 for x in hh))
check("the floor consults the household exemption before the installer 403",
      bool(re.search(r"startswith\(self\._POST_INSTALLER\)\s+and\s+_p\s+not\s+in\s+self\._POST_HOUSEHOLD",
                     SRC)))
# and the export must NOT accidentally widen: config/setup/disconnect stay installer
for still_gated in ("unifi/protect/config", "unifi/protect/disconnect",
                    "unifi/setup", "unifi/protect/arm-profiles/enable"):
    check(f"still installer-tier: {still_gated}",
          still_gated.startswith(tuple(inst)) and still_gated not in hh)

# 5b · GET privacy pass (Core 1.0.316): the sensitive reads name a tier
for anchor, contain, name in [
    ('if parts == ["users"]:', "list_users", "GET /users roster"),
    ('if parts == ["devices", "powerlog"]:', None, "GET powerlog"),
    ('if parts == ["project", "prepare"]:', None, "GET project/prepare"),
    ('if parts == ["watchers", "history"]:', None, "GET watchers/history"),
    ('if parts == ["backups"]:', None, "GET backups list"),
    ('if parts == ["credentials"]:', None, "GET credentials"),
    ('if len(parts) == 2 and parts[0] == "credentials":', "_creds.status",
     "GET credentials/<svc>"),
]:
    b = block(anchor, containing=contain)
    check(f"{name}: gated", bool(b) and bool(GATE.search(b) and AUTHED.search(b)))
b = block('parts[0] == "unifi" and (len(parts) < 2', 800)
check("GET unifi proxy (cameras): requires a user, stays household",
      '"authentication required"' in b and "is_tech" not in b)

# 6 · journal attribution comes from the verified user
jb = block('if parts == ["journal", "note"]:', 1200)
check("journal/note: 'by' stamped from the verified user",
      '_d["by"] = _u.get("name")' in jb)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

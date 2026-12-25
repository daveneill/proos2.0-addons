"""Consent belongs to the HOMEOWNER. The people it governs cannot flip it.
Run: python3 tests/consent_tier_bench.py

G-19 / G-30 — RAISED 3 AUG, RE-VERIFIED 16 AUG, FIXED HERE (Core 1.0.436,
first build of the approved rescue's Stage 0).

Three sources agreed and the code disagreed with all of them:
- the 3 Aug access audit (C5): consent is the homeowner's control over
  whether their installer can reach their home;
- the MCP add-on's own tool description: "the HOMEOWNER controls this";
- Dave's product law: acting on a house needs consent, and consent is the
  homeowner's to give.

What shipped instead: POST /consent (server.py) required only *any*
authenticated user — so the installer whose access the switch governs could
flip it back on themselves, and so could any household account.

THE RULE NOW PINNED: an installer (is_admin) or tech who is not the owner is
REFUSED. A homeowner (no admin/tech flags) may flip it. The owner may act on
the homeowner's behalf. A refusal never touches the stored grants.

This is also the product's FIRST behavioural route bench (audit finding G-7:
"no test asserts a tier-gated route refuses a lower tier"). It drives the
real Handler.do_POST with a fake user and captures the real response.
"""
import io
import importlib.util
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
_spec = importlib.util.spec_from_file_location(
    "proserver", os.path.join(os.path.dirname(__file__), "..", "server.py"))
srv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(srv)

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


class FakeUsers:
    def __init__(self, tech_ids=()):
        self._t = set(tech_ids)

    def is_tech(self, uid):
        return uid in self._t


class FakeConsent:
    def __init__(self):
        self.calls = []

    def set_grant(self, ws, installer=None, tech=None):
        self.calls.append((installer, tech))
        return {"state": {"installer_access": installer, "tech_access": tech}}


def post_consent(user, tech_ids=()):
    """Drive the REAL do_POST for /consent with a stubbed identity layer."""
    srv.users = FakeUsers(tech_ids)
    fake = FakeConsent()
    srv.consent = fake
    h = object.__new__(srv.Handler)
    body = b'{"installer_access": false}'
    h.path = "/consent"
    h.headers = {"Content-Length": str(len(body))}
    h.rfile = io.BytesIO(body)
    resp = {}
    h._send = lambda code, obj=None, **k: resp.update(code=code, obj=obj)
    h._auth = lambda: True          # identity is set directly below
    h._user = user
    h.do_POST()
    return resp, fake


# 1 · THE DEFECT: the installer may not flip the switch that governs them
r, c = post_consent({"id": "inst", "name": "Installer", "is_admin": True})
check("an INSTALLER (admin, not owner) is REFUSED", r.get("code"), 403)
check("  …and the stored grants were never touched", c.calls, [])

# 2 · a tech may not either
r, c = post_consent({"id": "tech1", "name": "Tech"}, tech_ids=("tech1",))
check("a TECH (not owner) is REFUSED", r.get("code"), 403)
check("  …and the stored grants were never touched", c.calls, [])

# 3 · the homeowner is exactly who this control belongs to
r, c = post_consent({"id": "home", "name": "Homeowner"})
check("a HOMEOWNER (no admin/tech flags) may set consent", r.get("code"), 200)
check("  …and the grant was actually applied", c.calls,
      [(False, None)])

# 4 · the owner may act on the homeowner's behalf (G-19 fix text)
r, c = post_consent({"id": "own", "name": "Owner", "is_owner": True,
                     "is_admin": True})
check("the OWNER may act on the homeowner's behalf", r.get("code"), 200)

# 5 · nobody anonymous, ever
r, c = post_consent(None)
check("an anonymous caller is refused", r.get("code"), 403)
check("  …with nothing applied", c.calls, [])

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

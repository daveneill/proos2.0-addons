"""The route→tier table, machine-checked.
Run: python3 tests/route_tier_bench.py

STAGE 0's REMAINDER, closed at last (19 Aug 2026, register 237). The
rescue plan has carried this since 16 August: *"the route→tier table
(~38 household-tier writes) — table to be drafted for Dave's ruling."*
It was drafted by reading every dispatch arm in server.py.

WHAT THE MEASUREMENT FOUND — 212 arms, 106 GET and 106 POST:

  · The documentation's "38" was RIGHT. 37 POST arms carry no tier check,
    plus one deliberate exemption (a homeowner exporting their own camera
    clip), and most of those 38 are correct — playing music, applying a
    scene, launching an app in a room ARE household powers. The product
    intends them.
  · The GET side had no equivalent of the POST floor at all: every GET
    arm defends itself, and most did not.

WHAT WAS ACTUALLY WRONG, and is fixed here:

 1. THE MASTER LOG was readable by any authenticated caller. Dave's tier
    ruling puts it in front of Developer, tech and installer — it is
    every room's journal plus the whole service audit trail.
 2. push/config returned the notification service's key id, team id and
    topic to anyone signed in. No app calls it.
 3. network/gear — the switches and gateway of the house, the
    installer's survey — likewise. Only Pro calls it.
 4. journal/note could FORGE A HEALTH INCIDENT: `type=command_failed`
    reached healthmon, so a household token could manufacture faults for
    devices that are perfectly well. A note stays open to everyone;
    raising an incident is professional.
 5. POST /push could send a notification to any device token.
 6. THE SLASH WAS A HOLE: the installer floor lists prefixes, and
    "unifi/" does not match a bare POST to /unifi, nor "push/config" a
    bare POST to /push. Omitting the sub-path slipped the whole floor.
 7. ORDERING: unifi/status and unifi/curation matched BEFORE the /unifi
    arm carrying the authentication check, so that guard could never fire
    for them.

NOT CHANGED, and reported for Dave's ruling instead: the homeowner app
itself calls music/providers/* and health/fix, so gating them would
break the product as designed. The fault in music/providers is not the
permission — it is that the write borrows the INSTALLER'S admin
identity, which is a different repair.
"""
import ast
import os
import re
import sys

HERE = os.path.dirname(__file__)
SRC = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
TREE = ast.parse(SRC)

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


def arm(marker, size=2500):
    """The dispatch arm that begins at this route match."""
    i = SRC.find(marker)
    return SRC[i:i + size] if i >= 0 else ""


PRO_GATE = "installer access required"


def gated(marker):
    a = arm(marker)
    return bool(a) and PRO_GATE in a and "is_owner" in a


# ── 1-3 · the installer-class READS ───────────────────────────────────────
for label, marker in (
        ("the Master Log", '["journal", "master"]'),
        ("the notification service's identifiers", '["push", "config"]'),
        ("the network gear survey", '["network", "gear"]')):
    check("%s is the professional's, not any signed-in caller's" % label,
          gated(marker), True)

# ── 4 · a household caller may not forge a health incident ───────────────
note = arm('["journal", "note"]', 4000)
check("a note is still open to everyone", bool(note), True)
check("  …but raising a HEALTH INCIDENT from one is professional",
      "_pro_note" in note and 'etype == "command_failed" and not _pro_note' in note,
      True)
check("  …and the refusal is honest about what it did do",
      '"incident": False' in note and "recorded as a note" in note, True)

# ── 5 · the notification sender ──────────────────────────────────────────
check("sending to any device token is not a household power",
      PRO_GATE in arm('if parts == ["push"]:', 900), True)

# ── 6 · THE SLASH. The installer floor is a prefix list, and a caller who
# omits the sub-path must not slip underneath it.
FLOOR = None
for node in ast.walk(TREE):
    if isinstance(node, ast.Assign):
        for t in node.targets:
            if isinstance(t, ast.Name) and t.id == "_POST_INSTALLER":
                FLOOR = [e.value for e in node.value.elts]
check("the installer floor was found", bool(FLOOR), True)
for probe in ("unifi", "unifi/setup", "push", "push/config",
              "credentials/x", "homekit/brand", "backups/new"):
    check("the floor covers a POST to /%s" % probe,
          any(probe.startswith(p) for p in (FLOOR or [])), True)
# …and it must NOT have swallowed the household writes on the way past.
for household in ("music/play", "scenes/photo", "room_order", "navcaps",
                  "assist/chat", "presence", "me/location"):
    check("  …and still lets a household write through: /%s" % household,
          any(household.startswith(p) for p in (FLOOR or [])), False)

# ── 7 · ORDERING. A guard that runs after the arm it protects is not a
# guard. These two matched first; the check now sits with them.
i_guard = SRC.find('if parts in (["unifi", "status"], ["unifi", "curation"]):')
i_status = SRC.find('if parts == ["unifi", "status"]:')
check("the unifi status/curation guard exists", i_guard > 0, True)
check("  …and runs BEFORE the arm that serves them",
      0 < i_guard < i_status, True)
check("  …and it is an authentication check",
      "authentication required" in SRC[i_guard:i_status], True)

# ── the floor itself still stands where it was ──────────────────────────
# The floor, read as it is actually written: anything not in the open set
# needs a user, and anything under an installer prefix (minus the explicit
# household exemptions) needs elevation.
# (register 309: the line grew "and self._box_push is None" — the box's own
# verified relay to /push passes the floor; the rule below is unchanged.)
_floor = SRC[SRC.find("if _p not in self._POST_OPEN"):][:900]
check("the POST floor still rejects an unauthenticated writer",
      ('_u is None' in _floor and 'authentication required' in _floor), True)
check("  …and still elevates the installer-prefixed writes",
      ('_p.startswith(self._POST_INSTALLER)' in _floor
       and '_p not in self._POST_HOUSEHOLD' in _floor
       and PRO_GATE in _floor), True)
check("  …with the household exemption still exact-path, not a prefix",
      '_p not in self._POST_HOUSEHOLD' in _floor, True)
check("the two bootstrap paths are still open, so a fresh box can start",
      "auth/login" in SRC and "dashboard/ack" in SRC, True)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

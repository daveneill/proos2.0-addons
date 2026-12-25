"""SHIPPED SECURITY DEFAULTS — a PIN, and it says so in its name.
Run: python3 tests/shipped_defaults_pin_bench.py

Dave's rulings, 16 Aug 2026 (Stage 0 of the approved rescue, both explicit):

  require_auth    → ships ON. "A mis-setup fails loudly instead of silently
                    serving the house's data." Before this, any device on a
                    customer's LAN could READ Core's API on a fresh install
                    (G-10, raised 14 Aug).
  consent_enforce → ships ON. "A control that lies is worse than no
                    control." Before this, the homeowner's consent switches
                    were recorded but enforced nothing — the UI could say
                    "installer access revoked" while the installer's token
                    kept working (a placebo, found 16 Aug).

This is a configuration pin, not a behaviour test — shipped defaults can
only be checked by reading the shipped file, and per the bench-honesty rule
(register 101) a source check must say so in its own name. The BEHAVIOUR
behind each flag is proven elsewhere: token rejection in auth.py's REQUIRE
path, and consent enforcement's never-touch-the-owner guarantee in
consent.apply() (owner/system/non-admin skipped before any change).

Safety preconditions pinned here too, so the flips can never strand a box:
auth/login must stay reachable without a token even when armed, and the
default consent grant must leave the installer ACTIVE (a fresh box must not
lock out the person commissioning it).
"""
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


CFG = open(os.path.join(os.path.dirname(__file__), "..", "config.yaml"),
           encoding="utf-8").read()


def opt(name):
    m = re.search(r"^  %s:\s*(\S+)" % name, CFG, re.M)
    return m.group(1) if m else None


# 1 · Dave's two rulings, pinned on the shipped file
check("require_auth ships ON (Dave's ruling, 16 Aug)", opt("require_auth"),
      "true")
check("consent_enforce ships ON (Dave's ruling, 16 Aug)",
      opt("consent_enforce"), "true")

# 2 · the safety preconditions that make the flips safe
from proos import auth                                        # noqa: E402
check("auth/login stays reachable without a token when armed",
      "auth/login" in auth.PUBLIC_PATHS)
check("the bare health ping stays public (add-on watchdog)",
      "health" in auth.PUBLIC_PATHS)

from proos import consent                                     # noqa: E402
check("default consent leaves the INSTALLER active on a fresh box "
      "(nobody is locked out at commissioning)",
      consent._DEFAULT.get("installer_access"), True)
check("default consent leaves TECH off until granted",
      consent._DEFAULT.get("tech_access"), False)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

"""EVERY LOGIN IS A USERNAME AND PASSWORD — the sign-in QR is gone (register 902, 16 Oct 2026).
Run: python3 tests/sign_in_is_username_and_password_bench.py

Dave, 16 Oct 14:22, on the new-user card after the factory reset: "dont think we need QR code anymore as that was a long
time ago and our plans are to only support username and password". The QR (register 438) carried a code that Core
minted from the homeowner's login and a Dashboard handed back on an open door (/auth/claim). Replaced by: the installer
hands over the username and password, shown once on the new-user card — the sign-in every app and page already has.

This bench replaces signin_code_bench.py (which drove the code door). DRIVEN where there is code to drive; the rest reads
the shipped files for what must be ABSENT, said as such:
  1  Core: no code door — /auth/qr and /auth/claim are not routes, and claim is no longer an open (no-token) path
  2  Core: proauth holds no login in memory any more (mint_code / claim_code / the code table are gone)
  3  Pro: the new-user card shows the username and password once and a Done — no QR button, no QR library
  4  Pro: no QR button on any login's row
  5  the Dashboard: no ?c= handover — a code in the address does nothing; the person signs in
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_nqr_"))

from proos import proauth  # noqa: E402
from proos import auth as A  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


SRV = open(os.path.join(ROOT, "server.py"), encoding="utf-8").read()
PRO = open(os.path.join(ROOT, "apps", "pro.html"), encoding="utf-8").read()
DASH = open(os.path.join(ROOT, "apps", "dashboard.html"), encoding="utf-8").read()

# 1 · driven where it can be: the open-path set Core's guard actually uses
check("1 · claim is no longer reachable without a token (the guard's own open set)", "auth/claim" in A.PUBLIC_PATHS, False)
check("1 · …the sign-in door stays open (you have no token yet)", "auth/login" in A.PUBLIC_PATHS, True)
check("1 · (absent) Core has no /auth/qr or /auth/claim route",
      ('parts == ["auth", "qr"]' in SRV, 'parts == ["auth", "claim"]' in SRV), (False, False))
check("1 · (absent) the POST floor no longer lists auth/claim as open", '"auth/claim"' in SRV.split("_POST_OPEN = ", 1)[1][:120], False)

# 2 · driven: the module holds no login
check("2 · proauth has no code table and no mint/claim", [hasattr(proauth, n) for n in ("mint_code", "claim_code", "code_status", "_CODES")],
      [False, False, False, False])

# 3 · Pro's new-user card
a = PRO.index("function _usrCredsReveal(")
card = PRO[a:PRO.index("\n}\n", a)]
check("3 · the new-user card shows the username and password once, then Done",
      ("Username <code>" in card, "Password <code>" in card, ">Done</button>" in card), (True, True, True))
check("3 · (absent) no QR button and no QR library in Pro",
      ("Sign-in QR" in PRO, "hoShowQR" in PRO, "var qrcode=function" in PRO, "/auth/qr" in PRO), (False, False, False, False))

# 4 · no QR on any row
check("4 · (absent) no QR action on a login's row", ("usrQR" in PRO, ">QR</button>" in PRO), (False, False))

# 5 · the Dashboard
check("5 · (absent) the Dashboard takes no ?c= code and calls no claim door",
      ("_claimCode" in DASH, "_getSignin" in DASH, "'/auth/claim'" in DASH), (False, False, False))

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

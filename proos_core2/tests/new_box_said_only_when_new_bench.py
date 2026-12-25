""""A NEW BOX" IS SAID ONLY WHEN IT IS ONE — the browser and the app read one answer (register 903, 16 Oct 2026).
Run: python3 tests/new_box_said_only_when_new_bench.py

Dave, 16 Oct 14:11, after the factory reset: the browser's Pro sign-in and the app's sign-in were different screens — the
page ALWAYS said "A new box ships with a default installer login", on any box; the app never said it. Now Core answers one
public yes/no (GET /setup/state → {"new_box"}: the box still has its starter installer login), and both screens say "a
new box" only on a yes.

DRIVEN: provision.starter_login_pending over its real state file. Read: Core's route is public and serves only the flag;
Pro's sign-in says the plain sentence and asks Core; the app's sign-in source (the kit) asks the same route.
"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_newbox_"))

from proos import provision as PV  # noqa: E402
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


st = os.path.join(os.environ["PROOS_DATA_DIR"], "installer_state.json")
PV.INSTALLER_STATE = st
check("1 · no installer state at all: not a new box (nothing claimed)", PV.starter_login_pending(), False)
json.dump({"user_id": "u1", "must_change": True}, open(st, "w"))
check("1 · the starter login still stands: a new box", PV.starter_login_pending(), True)
PV.clear_installer_must_change("u1")
check("1 · once the installer set their own password: not new any more", PV.starter_login_pending(), False)

SRV = open(os.path.join(ROOT, "server.py"), encoding="utf-8").read()
arm = SRV[SRV.index('if parts == ["setup", "state"]:'):SRV.index('if parts == ["health"]:')]
check("2 · Core's /setup/state is public (no token on a sign-in screen)", "setup/state" in A.PUBLIC_PATHS, True)
check("2 · (spelling) …and it serves only the flag", ('{"new_box": bool(provision and provision.starter_login_pending())}' in arm, "password" in arm.lower()), (True, False))

PRO = open(os.path.join(ROOT, "apps", "pro.html"), encoding="utf-8").read()
check("3 · (spelling) Pro's sign-in no longer says 'a new box' on every box; it says the plain sentence and asks Core",
      ("A new box ships with a default installer login" in PRO, "Sign in with your installer login." in PRO, "/setup/state" in PRO),
      (False, True, True))

KIT = os.path.join(ROOT, "..", "appshell", "src", "ProOSOnboardingView.swift")
if os.path.exists(KIT):
    K = open(KIT, encoding="utf-8").read()
    check("4 · (spelling) the app's sign-in asks the same route and says the same words", ("/setup/state" in K, "This is a new box" in K), (True, True))
else:
    print("NOTE  the app kit is not in this tree — the app's half is checked by the kit's own verifier")

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

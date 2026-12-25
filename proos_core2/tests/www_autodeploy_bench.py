"""A2 PHASE 3 (redefined) — Core installs the www/ apps ITSELF, on every
start. Run: python3 tests/www_autodeploy_bench.py

23 Aug 2026, register 273; Dave's ruling on the DESIGN PASS (reg 272,
plan doc's closing section): "If this is the way that supports the final
product then yes." The docs said it, he ruled it: user apps live on HA's
own origin (`www/`), and Core — which already ships the app files in its
image and already holds homeassistant_config:rw — converges `www/` to
its shipped copies on boot. The hand-copy ritual dies; one add-on update
carries everything; port 8770 stays as the authenticated API port.

ONE MECHANISM, REPOINTED: provision.deploy_dashboards() already existed,
aimed at /app/www-dist (not in the image since the apps moved to
/app/apps) with overwrite=False — so on a live box it did NOTHING, and
on a fresh box it would have installed nothing. The fix is not a second
copier beside it; it is the same function aimed at the real source with
the ruled law: INSTALL WHEN DIFFERENT, LEAVE ALONE WHEN IDENTICAL,
TOUCH NOTHING ELSE, NEVER BLOCK BOOT.

DRIVEN — the real deploy_dashboards, real temp filesystems:
 1. FRESH BOX: www/ absent -> created, both apps installed
    byte-identical to the shipped copies, report carries each app's
    PROOS_BUILD (versioned)
 2. STALE COPY: an old www/pro.html is REPLACED byte-identical — the
    ritual this build retires
 3. CURRENT COPY: identical bytes -> NO write (mtime_ns untouched),
    nothing reported installed
 4. ONLY THE TWO NAMES: a stranger file in the source dir never ships
 5. www/ NEIGHBOURS SURVIVE: scene photos and other residents untouched
 6. BEST-EFFORT: one shipped file missing -> the error is recorded, the
    OTHER app still installs, nothing raises
 7. JOURNALED, ONLY WHEN CHANGED: a change emits ONE site/app_deploy
    event naming the builds; an already-current run emits NOTHING
    (driven via a recorder standing in for the journal)
RULES PINNED (source, comments stripped — spelling tests, named so):
 8. the write is atomic: os.replace in the function, and the LIVE
    destination path is never opened for write directly (rule 9 / 268)
 9. the boot wiring calls the real function (server.py source)
"""
import os
import re
import sys
import inspect
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_wa_"))

from proos import provision as pv                                # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


PRO = b"<html><script>var PROOS_BUILD='2026088801';</script>pro</html>"
DASH = b"<html><script>var PROOS_BUILD='2026088802';</script>dash</html>"


def fresh(src_files=None):
    """A temp image dir + temp HA config dir, wired into the module."""
    src = tempfile.mkdtemp(prefix="proos_src_")
    cfg = tempfile.mkdtemp(prefix="proos_cfg_")
    for name, data in (src_files if src_files is not None else
                       {"pro.html": PRO, "dashboard.html": DASH}).items():
        with open(os.path.join(src, name), "wb") as f:
            f.write(data)
    pv.WWW_SRC = src
    pv.HA_CONFIG = cfg
    return src, cfg


class _Rec:
    def __init__(self):
        self.events = []

    def emit(self, room, etype, data=None):
        self.events.append((room, etype, dict(data or {})))


_rec = _Rec()
_saved_journal = getattr(pv, "_journal", None)
pv._journal = _rec

# ── 1 · fresh box ──────────────────────────────────────────────────────────
src, cfg = fresh()
r = pv.deploy_dashboards()
www = os.path.join(cfg, "www")
check("FRESH BOX: www/ is created and both apps land",
      sorted(os.listdir(www)), ["dashboard.html", "pro.html"])
check("  ...byte-identical to the shipped copies",
      (open(os.path.join(www, "pro.html"), "rb").read(),
       open(os.path.join(www, "dashboard.html"), "rb").read()), (PRO, DASH))
check("  ...and the report is VERSIONED — each install names its build",
      sorted(r.get("installed") or []),
      ["dashboard.html@2026088802", "pro.html@2026088801"])

# ── 2 · the stale hand-copy is replaced ────────────────────────────────────
src, cfg = fresh()
www = os.path.join(cfg, "www")
os.makedirs(www)
with open(os.path.join(www, "pro.html"), "wb") as f:
    f.write(b"<html>OLD HAND-COPIED BUILD</html>")
r = pv.deploy_dashboards()
check("STALE COPY: the old www/pro.html is replaced byte-identical",
      open(os.path.join(www, "pro.html"), "rb").read(), PRO)
check("  ...and reported installed",
      "pro.html@2026088801" in (r.get("installed") or []))

# ── 3 · identical bytes are left alone ─────────────────────────────────────
before = {n: os.stat(os.path.join(www, n)).st_mtime_ns
          for n in ("pro.html", "dashboard.html")}
_rec.events[:] = []
r = pv.deploy_dashboards()
after = {n: os.stat(os.path.join(www, n)).st_mtime_ns
         for n in ("pro.html", "dashboard.html")}
check("CURRENT COPY: identical bytes -> no write at all (mtime untouched)",
      after, before)
check("  ...nothing reported installed, both reported current",
      (r.get("installed"), sorted(r.get("current") or [])),
      ([], ["dashboard.html", "pro.html"]))
check("  ...and NOTHING journaled on a no-change boot", _rec.events, [])

# ── 4 · only the two names ship ────────────────────────────────────────────
src, cfg = fresh({"pro.html": PRO, "dashboard.html": DASH,
                  "stranger.html": b"<p>never ships</p>"})
pv.deploy_dashboards()
check("ONLY THE TWO NAMES: a stranger in the source dir never ships",
      sorted(os.listdir(os.path.join(cfg, "www"))),
      ["dashboard.html", "pro.html"])

# ── 5 · the rest of www/ survives ──────────────────────────────────────────
src, cfg = fresh()
www = os.path.join(cfg, "www")
os.makedirs(os.path.join(www, "proos_scenes"))
with open(os.path.join(www, "proos_scenes", "office.png"), "wb") as f:
    f.write(b"PNG")
with open(os.path.join(www, "somebody_elses.html"), "wb") as f:
    f.write(b"<p>not ours</p>")
pv.deploy_dashboards()
check("NEIGHBOURS SURVIVE: scene photos untouched",
      open(os.path.join(www, "proos_scenes", "office.png"), "rb").read(),
      b"PNG")
check("  ...and a non-ProOS file in www/ untouched",
      open(os.path.join(www, "somebody_elses.html"), "rb").read(),
      b"<p>not ours</p>")

# ── 6 · best-effort per file, never raises ─────────────────────────────────
src, cfg = fresh({"pro.html": PRO})          # dashboard.html missing
r = pv.deploy_dashboards()
check("BEST-EFFORT: the missing file is an ERROR, not an exception",
      any("dashboard.html" in e for e in (r.get("errors") or [])))
check("  ...and the other app still installs",
      open(os.path.join(cfg, "www", "pro.html"), "rb").read(), PRO)

# ── 7 · journaled, only when changed ───────────────────────────────────────
src, cfg = fresh()
_rec.events[:] = []
pv.deploy_dashboards()
check("JOURNALED: a change emits ONE site/app_deploy event",
      [(e[0], e[1]) for e in _rec.events], [("site", "app_deploy")])
check("  ...naming the builds it installed",
      sorted(_rec.events[0][2].get("installed") or []) if _rec.events else [],
      ["dashboard.html@2026088802", "pro.html@2026088801"])

# ── 8-9 · source pins (spelling tests, named so) ───────────────────────────
SRC = inspect.getsource(pv.deploy_dashboards)
BARE = re.sub(r"#[^\n]*", "", SRC)
check("PIN: the write is atomic — os.replace in the function",
      "os.replace(" in BARE)
check("PIN: the live destination is never opened for write directly "
      "(rule 9)", re.search(r"open\(\s*dst\s*,\s*['\"]w", BARE) is None)
SERVER = re.sub(r"#[^\n]*", "",
                open(os.path.join(HERE, "..", "server.py"),
                     encoding="utf-8", errors="replace").read())
check("PIN: boot wires the real function (server.py)",
      "provision.deploy_dashboards()" in SERVER)

pv._journal = _saved_journal
print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

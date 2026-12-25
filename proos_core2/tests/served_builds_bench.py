"""The box proves what it serves — Dave's ruling, 5 Oct 2026 (one version number per
install, shown in Pro, read from the box). BEHAVIOUR, driven on temp folders:
 1. provision.served_builds() reads the PROOS_BUILD stamped in www/pro.html and
    www/dashboard.html, beside the copies shipped inside Core
 2. identical served and shipped builds are "current"; a different served build is not
 3. a missing www file is NOT current, says why, and does not raise
 4. a changed file on disk is re-read (the cache keys on mtime and size)
(That Pro prints it is a manual gate: seen on the box, Systems page footer.)
Run: python3 tests/served_builds_bench.py
"""
import os
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_served_")
from proos import provision as P  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


def page(build):
    return ("<html><script>const PROOS_BUILD='%s';</script></html>" % build).encode()


cfg = tempfile.mkdtemp(prefix="proos_cfg_")
src = tempfile.mkdtemp(prefix="proos_src_")
os.makedirs(os.path.join(cfg, "www"))
P.HA_CONFIG, P.WWW_SRC = cfg, src
for n, b in (("pro.html", "2026100501"), ("dashboard.html", "2026100303")):
    open(os.path.join(src, n), "wb").write(page(b))
open(os.path.join(cfg, "www", "pro.html"), "wb").write(page("2026100501"))
open(os.path.join(cfg, "www", "dashboard.html"), "wb").write(page("2026092605"))

r = P.served_builds()
check("1 · served Pro build read from www/", r["pro"]["served"], "2026100501")
check("1 · shipped dashboard build read from Core's copy", r["dashboard"]["shipped"], "2026100303")
check("2 · identical builds are current", r["pro"]["current"], True)
check("2 · a different served build is not current", (r["dashboard"]["served"], r["dashboard"]["current"]), ("2026092605", False))

os.remove(os.path.join(cfg, "www", "pro.html"))
r = P.served_builds()
check("3 · a missing www file is not current", (r["pro"]["served"], r["pro"]["current"]), (None, False))
check("3 · …and says why", "can't read" in r["pro"].get("served_why", ""))

time.sleep(0.01)
open(os.path.join(cfg, "www", "dashboard.html"), "wb").write(page("2026100303-x"))
os.utime(os.path.join(cfg, "www", "dashboard.html"), (time.time() + 5, time.time() + 5))
check("4 · a changed file is re-read", P.served_builds()["dashboard"]["served"], "2026100303-x")

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

"""PLATFORM AND OS UPDATES CONTROLLED BY ProOS — register 813, build 2 of "only serve ProOS".
Run: python3 tests/platform_updates_bench.py

Dave, 13 Oct 07:48 "go". READ in the Supervisor's 2026.09.3 source (807, 813): /core/update takes {version, backup},
/os/update takes {version}; the platform's update needs the Supervisor current, so the Supervisor is reported, never
held. DRIVEN: the real platformupdates module with the system manager stood in, in its own answer shapes; and Core's own
after-update readings lifted from server.py and run. A real update on the box is a MANUAL GATE (Dave presses Update).
"""
import json
import os
import socket
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_upd_")

from proos import platformupdates as U  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


BOX = {"/core/info": {"version": "2026.9.4", "version_latest": "2026.10.1"},
       "/os/info": {"version": "18.3", "version_latest": "18.4"},
       "/supervisor/info": {"version": "2026.09.3", "version_latest": "2026.09.3", "auto_update": True}}
info = lambda p: BOX.get(p, {})
SENT = []


def req(method, path, body):
    SENT.append((method, path, body))
    return {"result": "ok"}


BENCH_APPROVED = os.path.join(os.environ["PROOS_DATA_DIR"], "approved_versions.bench.json")


def reset(approved):
    with open(BENCH_APPROVED, "w") as fh:
        json.dump(approved, fh)
    U.APPROVED_PATH = BENCH_APPROVED
    if os.path.exists(U.RECORD_PATH):
        os.remove(U.RECORD_PATH)
    SENT.clear()


REAL_APPROVED = U.APPROVED_PATH
shipped = U.approved()
# RE-PINNED register 1987 (Dave 14 Dec "yes": approve platform 2026.12.2 for the KNX suggestions). Was {"platform": "2026.9.4", "os": "18.3"}.
check("0 · the approved versions ship inside Core and name what Dave's box is approved for",
      shipped, {"platform": "2026.12.2", "os": "18.3"})

# 1 · comparing versions the way the platform numbers them
check("1 · versions compare by number, not by text", [U.compare("2026.10.1", "2026.9.4"), U.compare("18.3", "18.3"),
                                                       U.compare("18.3", "18.10"), U.compare(None, "1")], [1, 0, -1, None])

# 2 · the status the installer sees
reset({"platform": "2026.10.1", "os": "18.3"})
st = {r["kind"]: r for r in U.status(info)["rows"]}
check("2 · behind the approved version → offered, with the version named",
      [st["platform"]["state"], st["platform"]["approved"]], ["update_available", "2026.10.1"])
check("2 · on the approved version → nothing offered, even though a newer one exists",
      [st["os"]["state"], st["os"]["latest"]], ["approved", "18.4"])
check("2 · the System Manager is reported as keeping itself current — never held (the platform needs it current)",
      st["supervisor"]["state"], "self_updating")
reset({"platform": "2026.8.1"})
st = {r["kind"]: r for r in U.status(info)["rows"]}
check("2 · a box newer than approved is said, and never moved back", [st["platform"]["state"], "not moved back" in st["platform"]["words"]],
      ["newer_than_approved", True])
check("2 · nothing approved for a part → nothing offered", st["os"]["state"], "not_approved")

# 3 · applying
reset({"platform": "2026.10.1", "os": "18.4"})
r = U.apply("platform", info, req, now=1000.0)
check("3 · Update on the platform asks the system manager for EXACTLY the approved version, with its backup first",
      [r["ok"], SENT[-1]], [True, ("POST", "/core/update", {"version": "2026.10.1", "backup": True, "background": True})])
r2 = U.apply("os", info, req, now=1001.0)
check("3 · a second update while one runs is refused, saying which", [r2["ok"], "already running" in r2["words"], len(SENT)],
      [False, True, 1])
reset({"platform": "2026.9.4", "os": "18.4"})
check("3 · already on the approved version → refused, nothing sent", [U.apply("platform", info, req)["ok"], SENT], [False, []])
reset({"platform": "2026.8.1"})
check("3 · would move the box backwards → refused, nothing sent", [U.apply("platform", info, req)["ok"], SENT], [False, []])
check("3 · anything but the platform and the OS → refused (the System Manager is never ProOS's to move)",
      U.apply("supervisor", info, req)["ok"], False)
reset({"os": "18.4"})
r = U.apply("os", info, req, now=1000.0)
check("3 · the operating system goes to its exact approved version", [r["ok"], SENT[-1]], [True, ("POST", "/os/update", {"version": "18.4"})])


def refuse(method, path, body):
    raise RuntimeError("Not supported on this system")


reset({"platform": "2026.10.1"})
r = U.apply("platform", info, refuse, now=1000.0)
check("3 · the system manager refuses → its own words, recorded, nothing left pending",
      [r["ok"], "Not supported" in r["words"], U.status(info)["pending"]], [False, True, None])


def slow(method, path, body):
    raise socket.timeout("timed out")


reset({"os": "18.4"})
r = U.apply("os", info, slow, now=1000.0)
check("3 · the request outlasts its wait (an OS update) → started, left for the minute check to record",
      [r["ok"], U.status(info)["pending"]["to"]], [True, "18.4"])

# 4 · after the update
logs = []
reset({"platform": "2026.10.1"})
U.apply("platform", info, req, now=1000.0)
check("4 · still on the old version → nothing recorded yet", U.check(info, lambda: [("x", True, "")], logs.append, now=1100.0), None)
BOX["/core/info"]["version"] = "2026.10.1"
check("4 · on the new version but the platform still starting → wait", U.check(info, lambda: None, logs.append, now=1200.0), None)
last = U.check(info, lambda: [("platform", True, "answers"), ("front_door", True, "door ok"), ("integrations", True, "all")],
               logs.append, now=1300.0)
check("4 · reached and every reading good → recorded as done, with each reading, and logged",
      [last["ok"], [c["check"] for c in last["checks"]], len(logs), U.status(info)["pending"]],
      [True, ["platform", "front_door", "integrations"], 1, None])
BOX["/core/info"]["version"] = "2026.9.4"
reset({"platform": "2026.10.1"})
U.apply("platform", info, req, now=1000.0)
BOX["/core/info"]["version"] = "2026.10.1"
last = U.check(info, lambda: [("platform", True, "answers"), ("integrations", False, "Not loaded yet: Sonos")], logs.append, now=1300.0)
check("4 · reached but a reading failed → recorded as NOT good, the failed reading named", [last["ok"], "check failed" in last["words"]],
      [False, True])
BOX["/core/info"]["version"] = "2026.9.4"
reset({"platform": "2026.10.1"})
U.apply("platform", info, req, now=1000.0)
last = U.check(info, lambda: [], logs.append, now=1000.0 + U.FINISH_WITHIN_S + 1)
check("4 · never reached within the time → recorded as not completed, with what the box reports",
      [last["ok"], "did not reach 2026.10.1" in last["words"], "2026.9.4" in last["words"]], [False, True, True])

# 5 · Core's own readings after an update, lifted from server.py and run
src = open(os.path.join(ROOT, "server.py"), encoding="utf-8").read()
a = src.index("def _update_checks():")
b = src.index("def _platform_update_once():")
from proos import sysadmin, frontdoor  # noqa: E402
listener = socket.socket()
listener.bind(("127.0.0.1", 0))
listener.listen(4)
sysadmin._info = lambda p: {"ip_address": "127.0.0.1", "port": listener.getsockname()[1]} if p == "/core/info" else {}
frontdoor._ADDR.update(at=0.0, addr=None)


class Client:
    entries = None

    def config_entries(self):
        if self.entries is None:
            raise OSError("starting")
        return self.entries


ns = {"socket": socket, "_client": Client()}
exec(src[a:b], ns)
check("5 · while the platform is still starting, Core waits rather than judging", ns["_update_checks"](), None)
ns["_client"].entries = [{"domain": "sonos", "title": "Sonos", "state": "loaded"},
                         {"domain": "unifi", "title": "UniFi Network", "state": "setup_error"}]
got = {n: (ok, w) for n, ok, w in ns["_update_checks"]()}
check("5 · the readings: the platform answers, the front door reaches it, and a stuck integration is named",
      [got["platform"][0], got["front_door"][0], got["integrations"][0], "UniFi Network" in got["integrations"][1]],
      [True, True, False, True])

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

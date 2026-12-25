"""
No outside system may hold Core — run: python3 tests/integration_never_blocks_bench.py

13 Sep 2026 (register 437). Dave changed his test network; the platform
came back and every companion app found it, and ProOS froze — Core kept
calling the UniFi controller at an address that no longer existed, 15 s a
call, login and fetch serialised behind a lock (41 s and 86 s per request
read off the page), and Pro's health pings queued behind them until the
overlay said "ProOS is restarting". Dave: "if it fails on just a network
setting change then it's useless."

What this holds, with the wire replaced by a stub: the first call to a dead
controller pays ONE short timeout; the second call, from any caller, returns
at once with an honest sentence naming the system, the reason and when it
will be tried again; a success clears the hold; the hold expires on its own;
both UniFi transports wear the same Backoff; no controller call in either
module carries the old 15/20 s timeout; the module ships in the zip.
"""
import os
import sys
import time
import urllib.error
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
# RE-PINNED 13 Sep 2026 (register 439): the controller's address and login are
# the platform's entries now, not Core's credential store — so the platform's
# store is faked here, and the stub credential store holds only a key.
import json                                                          # noqa: E402
import tempfile                                                      # noqa: E402
_TD = tempfile.mkdtemp()
os.environ["PROOS_PLATFORM_ENTRIES"] = os.path.join(_TD, "core.config_entries")
with open(os.environ["PROOS_PLATFORM_ENTRIES"], "w", encoding="utf-8") as _fh:
    json.dump({"data": {"entries": [
        {"entry_id": "E1", "domain": "unifi", "data": {"host": "192.168.1.1", "username": "u", "password": "p", "verify_ssl": False}},
        {"entry_id": "P1", "domain": "unifiprotect", "data": {"host": "192.168.1.1", "port": 443, "username": "u", "password": "p", "verify_ssl": False}},
    ]}}, _fh)
from proos import reach, unifinet, unifi                            # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


# ── the Backoff itself ─────────────────────────────────────────────────────
b = reach.Backoff("Test controller", hold=60)
b.check(now=1000.0)
check("a fresh backoff lets the call through", True)
b.failed("cannot reach controller at 192.168.1.1: timed out", now=1000.0)
try:
    b.check(now=1001.0)
    check("after a failure the next caller is refused instantly", False)
except reach.Unreachable as e:
    check("after a failure the next caller is refused instantly", True)
    check("…with the system named, the reason, and when it tries again",
          "Test controller" in str(e) and "192.168.1.1" in str(e) and "trying again in 59s" in str(e))
st = b.status(now=1001.0)
check("status says unreachable, why, retry_in", st["reachable"] is False and st["retry_in"] == 59
      and "192.168.1.1" in st["why"])
b.check(now=1061.0)
check("the hold expires on its own", True)
b.failed("x", now=2000.0)
b.ok()
b.check(now=2001.0)
check("a success clears the hold", True)
check("the wire timeout is short (a LAN controller answers in ms)", reach.TIMEOUT <= 5)

# ── the transports wear it: stub the wire ──────────────────────────────────
calls = {"n": 0, "slept": 0.0}


def _dead(req, timeout=None, context=None):
    calls["n"] += 1
    time.sleep(0.05)                    # pretend the wire took its whole timeout
    calls["slept"] += 0.05
    raise urllib.error.URLError("timed out")


class _Creds:
    def meta(self, service):
        return {}            # register 439: no host, no login lives here

    def get(self, service):
        return "key"


_real = urllib.request.urlopen
urllib.request.urlopen = _dead
try:
    net = unifinet.UniFiNet(_Creds()) if hasattr(unifinet, "UniFiNet") else None
    if net is None:
        cls = next(v for k, v in vars(unifinet).items() if isinstance(v, type) and hasattr(v, "_get"))
        net = cls(_Creds())
    unifinet._REACH.ok()
    t0 = time.time()
    try:
        net._get("/proxy/network/api/s/default/stat/sta")
    except unifinet.NetError as e:
        first = str(getattr(e, "message", e))
    n1 = calls["n"]
    t1 = time.time()
    try:
        net._get("/proxy/network/api/s/default/stat/sta")
        second = "no error"
    except unifinet.NetError as e:
        second = str(getattr(e, "message", e))
    t2 = time.time()
    # REGISTER 691 (Dave, 6 Oct 2026: "Just do what the platform does"): ProOS no longer
    # signs in to the controller at all, so it never touches the wire — the strongest form
    # of "never blocks". (Before 691: the first call paid the wire once, the rest refused.)
    check("UniFi Network: ProOS never touches the controller's wire (691)", n1 == 0)
    check("UniFi Network: the second call touches the wire NOT AT ALL", calls["n"] == n1)
    check("UniFi Network: …and returns at once", (t2 - t1) < 0.02)
    check("UniFi Network: the answer says ProOS does not sign in — the platform does",
          "does not sign in" in second)
    check("UniFi Network: no failed sign-in is recorded against the controller",
          unifinet._REACH.status()["reachable"] is not False)

    calls["n"] = 0
    cls = next(v for k, v in vars(unifi).items() if isinstance(v, type) and hasattr(v, "_req"))
    pro = cls(_Creds())
    unifi._REACH.ok()
    try:
        pro._req("GET", "/proxy/protect/integration", "/v1/cameras")
    except Exception as e:                                          # noqa: BLE001
        first_p = str(getattr(e, "message", e))
    n1 = calls["n"]
    t1 = time.time()
    try:
        pro._req("GET", "/proxy/protect/integration", "/v1/cameras")
        second_p = "no error"
    except Exception as e:                                          # noqa: BLE001
        second_p = str(getattr(e, "message", e))
    t2 = time.time()
    check("UniFi Protect: the first call pays the wire once", n1 >= 1)
    check("UniFi Protect: the second call touches the wire NOT AT ALL", calls["n"] == n1)
    check("UniFi Protect: …and returns at once", (t2 - t1) < 0.02)
    check("UniFi Protect: the answer names the console and the retry",
          "UniFi Protect console unreachable" in second_p and "trying again" in second_p)
finally:
    urllib.request.urlopen = _real
    unifinet._REACH.ok()
    unifi._REACH.ok()

# ── the source: no long timeout on a controller call, both wear one Backoff ─
HERE = os.path.dirname(__file__)
for mod in ("unifinet.py", "unifi.py"):
    src = open(os.path.join(HERE, "..", "proos", mod), encoding="utf-8").read()
    check("%s: no controller call carries the old 15/20 s timeout" % mod,
          "timeout=15" not in src and "timeout: int = 20" not in src)
    check("%s: wears reach.Backoff" % mod, "_reach.Backoff(" in src and "_REACH.check()" in src)
    # RE-PINNED 6 Oct 2026 (register 695, Dave: "yes" to deleting the dead sign-in code):
    # each module had two transports, the sign-in and the call. The sign-in is gone, so
    # the pin is now "every wire call in the file" — one per urlopen, never fewer.
    _wires = src.count("urlopen(")
    check("%s: every transport failure is remembered" % mod, _wires >= 1 and src.count("_REACH.failed(") >= _wires)
    check("%s: every success clears it" % mod, src.count("_REACH.ok()") >= _wires)
zl = open(os.path.join(HERE, "..", "zipfiles.txt"), encoding="utf-8").read()
check("reach.py ships in the zip", "proos/reach.py\n" in zl)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

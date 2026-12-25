"""THE ANDROID APP'S STOP REPORT REACHES CONNECT — register 987.
Run: python3 tests/android_app_stop_report_reaches_connect_bench.py

Dave, 25 Oct 2026, photo of the UniFi Connect Display: "ProOS has stopped", several times — and the display gives no
way to read why (no developer link on it). The app now keeps its own stop report and sends it to Connect on the next
start. DRIVEN — the real Connect relay over real HTTP:
 1. a report with a trace is kept, with the address it came from, and only the named fields
 2. a report with no trace, or not JSON, is refused and nothing is kept
 3. a report over the size limit is refused
"""
import json
import os
import sys
import tempfile
import threading
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
_D = tempfile.mkdtemp(prefix="proos_appcrash_")
os.environ["PROOS_CONNECT_DIR"] = os.path.join(_D, "connect")
os.environ["PROOS_CONNECT_HOMES"] = os.path.join(_D, "pub", "homes.caddy")
import importlib.util                                               # noqa: E402

_spec = importlib.util.spec_from_file_location("relay", os.path.join(HERE, "..", "..", "connect", "relay", "relay.py"))
relay = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(relay)

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  %s\n      wanted %r\n      got    %r" % (name, want, got))


srv = relay.ThreadingHTTPServer(("127.0.0.1", 0), relay.H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
B = "http://127.0.0.1:%d/connect/appcrash" % srv.server_address[1]
KEPT = os.path.join(relay.STATE_DIR, "appcrash")


def post(raw):
    req = urllib.request.Request(B, data=raw, method="POST", headers={"Content-Type": "application/json",
                                                                       "X-Forwarded-For": "203.0.113.7"})
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, None


def kept():
    return sorted(os.listdir(KEPT)) if os.path.isdir(KEPT) else []


code, got = post(json.dumps({"app": "ProOS", "version": "2026.10", "device": "UniFi UC-Display", "android": "28",
                             "trace": "java.lang.SecurityException: camera", "secret": "never kept"}).encode())
check("1 · a stop report is kept", (code, got and got.get("ok"), len(kept())), (200, True, 1))
d = json.load(open(os.path.join(KEPT, kept()[0]))) if kept() else {}
check("  …with the trace, the device and the address it came from", (d.get("trace"), d.get("device"), d.get("from")),
      ("java.lang.SecurityException: camera", "UniFi UC-Display", "203.0.113.7"))
check("  …and only the named fields", "secret" in d, False)
check("2 · no trace is refused", (post(b'{"app":"ProOS"}')[0], len(kept())), (400, 1))
check("  …not JSON is refused", (post(b"not json")[0], len(kept())), (400, 1))
check("3 · over the size limit is refused", (post(b"x" * (relay.APPCRASH_MAX + 1))[0], len(kept())), (413, 1))
print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

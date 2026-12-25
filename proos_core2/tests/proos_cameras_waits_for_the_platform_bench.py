"""PROOS CAMERAS WAITS FOR THE PLATFORM — register 1632 (2 Dec 2026). Run: python3 tests/proos_cameras_waits_for_the_platform_bench.py

Dave 2 Dec 2026 16:08, Diagnostics showing "ProOS Cameras Didn't Start": "its happened nearly daily I click start and it fixes
but just untill the next day". READ ON HIS BOX (1631): the box started 14:26:18; ProOS Cameras started 14:26:31 — it is set to
start BEFORE the platform — asked the platform for its entity list once, was answered "502 Bad Gateway", and exited; nothing
started it again (watchdog off). 16:16: "Go".
 1. the first read is asked again until the platform answers — it never gives up and never raises
 2. it says it is waiting once, not every try; and says when the platform answered
 3. both of the add-on's first reads go through it
 4. the add-on is started after the platform, not before; it still starts with the box; this is version 0.3.10
 5. Core turns the box's own watchdog on for it where it is installed with cameras chosen — once, never when it is not
    installed, never touching its options — and does so at start-up
"""
import importlib.util, os, re, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); CORE = os.path.dirname(HERE); LIVE = os.path.dirname(CORE)
ADDON = os.path.join(LIVE, "addons", "proos_cameras")
sys.path.insert(0, os.path.join(ADDON, "app")); sys.path.insert(0, CORE)
os.environ["PROOS_DATA"] = tempfile.mkdtemp()
PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want: PASS += 1; print("PASS  " + name)
    else: FAIL.append(name); print("FAIL  " + name + "  wanted %r got %r" % (want, got))


spec = importlib.util.spec_from_file_location("cameras", os.path.join(ADDON, "app", "cameras.py"))
C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
tries, slept, said = {"n": 0}, [], []


def ask():
    tries["n"] += 1
    if tries["n"] <= 4:
        raise ConnectionError("WS upgrade failed: HTTP/1.1 502 Bad Gateway")
    return [{"entity_id": "camera.driveway"}]

got = C.wait_for_platform(ask, sleep=slept.append, say=said.append)
check("1 · asked again until the platform answers", (got, tries["n"]), ([{"entity_id": "camera.driveway"}], 5))
check("1 · …waiting %d seconds between tries" % C.PLATFORM_WAIT_S, slept, [C.PLATFORM_WAIT_S] * 4)
check("2 · says it is waiting once, then that the platform answered", (len(said), "waiting" in said[0].lower(), "answered" in said[-1].lower()), (2, True, True))
check("2 · …in plain words, naming no machinery", any(w in " ".join(said) for w in ("Home Assistant", "WS ", "502")), False)
n = {"n": 0}


def never():
    n["n"] += 1
    if n["n"] > 500:
        raise KeyboardInterrupt
    raise OSError("down")

try:
    C.wait_for_platform(never, sleep=lambda s: None, say=lambda m: None); check("1 · it never gives up", False)
except KeyboardInterrupt:
    check("1 · it never gives up (500 refusals and still asking)", True)
check("1 · an answer of nothing at all is still an answer", C.wait_for_platform(lambda: None, sleep=slept.append, say=said.append), None)
src = open(os.path.join(ADDON, "app", "cameras.py"), encoding="utf-8").read()
m = src[src.find("def main():"):]
check("3 · the entity list is read through it", bool(re.search(r'ents = wait_for_platform\(lambda: ws_command\(BASE, _token\(\), "config/entity_registry/list"\)\) or \[\]', m)), True)
check("3 · …and the device list", bool(re.search(r'devs = wait_for_platform\(lambda: ws_command\(BASE, _token\(\), "config/device_registry/list"\)\) or \[\]', m)), True)
check("3 · no first read is left bare", bool(re.search(r'^\s+(ents|devs) = ws_command\(', m, re.M)), False)
cfg = open(os.path.join(ADDON, "config.yaml"), encoding="utf-8").read()
check("4 · started after the platform", (bool(re.search(r"^startup: application$", cfg, re.M)), bool(re.search(r"^startup: services$", cfg, re.M))), (True, False))
check("4 · still starts with the box", bool(re.search(r"^boot: auto$", cfg, re.M)), True)
check("4 · version 0.3.10", bool(re.search(r'^version: "0\.3\.10"$', cfg, re.M)), True)
from proos import proscams as PC
calls = []


def sv_for(info):
    def sv(method, path, payload=None, timeout=None):
        calls.append((method, path, payload))
        if path == "/addons/self/info": return {"slug": "b333b432_proos_core"}
        if method == "GET" and path.endswith("/info"): return info
        return {}
    return sv

calls.clear(); r = PC.keep_running(sv_for({"version": "0.3.10", "watchdog": False, "options": {"cameras": ["camera.driveway"], "secure_video": ["camera.driveway"]}}))
check("5 · installed with cameras, watchdog off: turned on", (r, [c for c in calls if c[0] == "POST"]), (True, [("POST", "/addons/b333b432_proos_cameras/options", {"watchdog": True})]))
calls.clear(); r = PC.keep_running(sv_for({"version": "0.3.10", "watchdog": True, "options": {"cameras": ["camera.driveway"]}}))
check("5 · already on: nothing sent", (r, [c for c in calls if c[0] == "POST"]), (False, []))
calls.clear(); r = PC.keep_running(sv_for({}))
check("5 · not installed: nothing sent", (r, [c for c in calls if c[0] == "POST"]), (False, []))
calls.clear(); r = PC.keep_running(sv_for({"version": "0.3.10", "watchdog": False, "options": {"cameras": []}}))
check("5 · installed but no cameras chosen (it is meant to be stopped): nothing sent", (r, [c for c in calls if c[0] == "POST"]), (False, []))


def boom(*a, **k): raise RuntimeError("supervisor down")
check("5 · the box not answering never raises", PC.keep_running(boom), False)
S = open(os.path.join(CORE, "server.py"), encoding="utf-8").read()
check("5 · Core does it at start-up", "keep_running(_sv)" in S, True)
print("\n%d checks passed, %d failed" % (PASS, len(FAIL))); sys.exit(1 if FAIL else 0)

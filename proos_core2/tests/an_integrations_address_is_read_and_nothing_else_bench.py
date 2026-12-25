"""AN INTEGRATION'S ADDRESS IS READ — AND NOTHING ELSE OF IT — register 1618 (30 Nov 2026).
Run: python3 tests/an_integrations_address_is_read_and_nothing_else_bench.py

Dave 30 Nov 2026 16:26: "in all the integrations a lot even get setup with an IP address but if you go into the device settings
there is no where you can check it and update if required". The platform does not hand out what an integration was set up with;
Core reads the platform's own store. That store also holds logins, tokens and keys — so this reader gives back ONE thing per
integration, its address, and is held to that here.
 1. an address is found under the names integrations use for it (host, ip_address, url …)
 2. from a URL only the host (and port) is given — never a login in it, never its path or query
 3. what is not an address is not given as one: a MAC, a sentence, a number, a bare word
 4. nothing else of an entry is ever in the answer — no password, token, key or username, whatever they are called
 5. the route is the installer's only, and answers from the platform's own store
"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); CORE = os.path.dirname(HERE); sys.path.insert(0, CORE)
PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want: PASS += 1; print("PASS  " + name)
    else: FAIL.append(name); print("FAIL  " + name + "  wanted %r got %r" % (want, got))

from proos import entryaddress as EA

SECRET = "hunter2-SECRET"
store = {"data": {"entries": [
    {"entry_id": "e1", "domain": "wattbox", "data": {"host": "192.168.8.28", "port": 23, "username": "wattbox", "password": SECRET}},
    {"entry_id": "e2", "domain": "shelly", "data": {"host": "192.168.8.41", "password": SECRET}},
    {"entry_id": "e3", "domain": "unifi", "data": {"url": "https://admin:" + SECRET + "@192.168.8.1:8443/proxy/network?token=" + SECRET, "api_key": SECRET}},
    {"entry_id": "e4", "domain": "lifx", "data": {"ip_address": "192.168.8.52"}},
    {"entry_id": "e5", "domain": "esphome", "data": {"host": "keypad.local", "noise_psk": SECRET}},
    {"entry_id": "e6", "domain": "bluetooth", "data": {"address": "AA:BB:CC:DD:EE:FF"}},
    {"entry_id": "e7", "domain": "met", "data": {"name": "Home", "latitude": -37.8}},
    {"entry_id": "e8", "domain": "thing", "data": {"host": "the big one upstairs", "token": SECRET}},
    {"entry_id": "e9", "domain": "thing2", "data": {"host": "router"}},
    {"entry_id": "e10", "domain": "thing3", "data": {"host": "192.168.8.70:8080", "access_token": SECRET}},
    {"entry_id": "e11", "domain": "thing4", "data": {"host": 12345}},
    {"entry_id": "e12", "domain": "rachio", "data": {"api_key": SECRET}},
]}}
R = EA.report(store)
check("1 · host", R.get("e1"), {"address": "192.168.8.28", "domain": "wattbox"})
check("1 · ip_address", R.get("e4", {}).get("address"), "192.168.8.52")
check("1 · a name on the network (keypad.local)", R.get("e5", {}).get("address"), "keypad.local")
check("1 · an address typed with its port keeps it", R.get("e10", {}).get("address"), "192.168.8.70:8080")
check("2 · from a URL only the host and port — no login, no path, no query", R.get("e3", {}).get("address"), "192.168.8.1:8443")
check("3 · a MAC, a place, a sentence, a bare word, a number, a key: no address given", [k for k in ("e6", "e7", "e8", "e9", "e11", "e12") if k in R], [])
blob = json.dumps(R)
check("4 · nothing secret is anywhere in the answer", SECRET in blob, False)
check("4 · every entry in the answer carries exactly: address, domain", sorted({k for v in R.values() for k in v}), ["address", "domain"])
check("4 · a store that is not what was expected gives nothing, and does not fall over", (EA.report({}), EA.report(None), EA.report({"data": {"entries": "x"}})), ({}, {}, {}))
srv = open(os.path.join(CORE, "server.py"), encoding="utf-8").read()
i = srv.find('if parts == ["integrations", "addresses"]:'); seg = srv[i:i + 1200]
check("5 · the route exists", i > 0)
check("5 · …the installer's only (403 otherwise)", 'return self._send(403, {"error": "installer access required"})' in seg and "users.is_tech(" in seg)
check("5 · …read from the platform's own store through the reader", "open(_HA_STORAGE_ENTRIES)" in seg and "_ea.report(" in seg)
check("5 · the reader rides in the zip", "proos/entryaddress.py" in open(os.path.join(CORE, "zipfiles.txt"), encoding="utf-8").read().split())
print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

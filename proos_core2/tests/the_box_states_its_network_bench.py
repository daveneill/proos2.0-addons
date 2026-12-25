"""The box states its network — plan item 12 (T4), register 658.
Run: python3 tests/the_box_states_its_network_bench.py

boxnet.summarise turns the Supervisor's own /network/info and /host/info into what Pro
shows. BEHAVIOUR, driven:
 1. the primary interface comes first, with its address (no prefix length), gateway, DNS
 2. "auto" is said in the trade's word: DHCP; "static" → Static
 3. a field the box did not give is None — never a guess
 4. both answer shapes the Supervisor client returns (wrapped in data, or bare) read the same
 5. outside systems are passed through as Core's own reach records
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import boxnet  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


NI = {"interfaces": [
    {"interface": "wlan0", "type": "wireless", "primary": False, "connected": False, "ipv4": {"method": "disabled"}},
    {"interface": "end0", "type": "ethernet", "primary": True, "connected": True,
     "ipv4": {"method": "auto", "address": ["192.168.8.240/24"], "gateway": "192.168.8.1",
              "nameservers": ["192.168.8.1"]}}], "host_internet": True}
out = boxnet.summarise(NI, {"hostname": "box"}, [{"name": "UniFi Network controller", "reachable": True}])
p = out["interfaces"][0]
check("1 · the primary interface first", p["name"], "end0")
check("1 · its address without the prefix length", p["addresses"], ["192.168.8.240"])
check("1 · its gateway and DNS", (p["gateway"], p["dns"]), ("192.168.8.1", ["192.168.8.1"]))
check("2 · auto is said as DHCP", p["addressing"], "DHCP")
NI2 = {"interfaces": [{"interface": "end0", "primary": True, "ipv4": {"method": "static", "address": ["10.0.0.5/24"]}}]}
q = boxnet.summarise(NI2)["interfaces"][0]
check("2 · static is said as Static", q["addressing"], "Static")
check("3 · a gateway the box did not give is None", q["gateway"], None)
check("3 · …and no hostname given is None", boxnet.summarise(NI2)["hostname"], None)
check("4 · the wrapped answer reads the same", boxnet.summarise({"data": NI}, {"data": {"hostname": "box"}}, out["systems"]), out)
check("5 · outside systems pass through", out["systems"], [{"name": "UniFi Network controller", "reachable": True}])
print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

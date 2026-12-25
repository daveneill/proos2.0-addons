"""
UniFi VLAN-isolation detector bench — run: python3 tests/unifinet_vlan_bench.py

Cure #2 (audit 2026-08-05, Apple TV session wedge): the `link_unstable` incident
only ever *said* "mDNS/multicast on separated VLANs is the usual culprit". This
turns that into EVIDENCE from the certified UniFi Network integration: if the
flapping device is on a different network/VLAN than the home's main LAN, mDNS/
Bonjour won't cross without reflection.

OPTIONAL BY CONSTRUCTION (Dave, 5 Aug): `vlan_isolation` is a pure function over
the UniFi client list. It returns None whenever it can't be sure, so nothing in
the system depends on UniFi — when the integration isn't configured the caller
gets None and the incident keeps its generic advice.

Field names verified against the live box's UniFi Network diagnostics:
network / network_id / gw_vlan / is_wired / ip / mac.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos.unifinet import vlan_isolation                          # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


# A home: the box + TV wired on "Default" (VLAN 1); an Apple TV on "IoT" (VLAN 20).
CLIENTS = [
    {"mac": "aa:aa:aa:aa:aa:01", "ip": "192.168.1.240", "is_wired": True,
     "network": "Default", "network_id": "netDEF", "gw_vlan": 1},
    {"mac": "aa:aa:aa:aa:aa:02", "ip": "192.168.1.50", "is_wired": True,
     "network": "Default", "network_id": "netDEF", "gw_vlan": 1},
    {"mac": "f0:b3:ec:42:2b:97", "ip": "192.168.20.110", "is_wired": False,
     "network": "IoT", "network_id": "netIOT", "gw_vlan": 20},
]

# 1. the segregated Apple TV is detected, with concrete network + VLAN evidence
iso = vlan_isolation(CLIENTS, ip="192.168.20.110")
check("segregated Apple TV is flagged isolated", iso is not None)
check("reports the device's network + VLAN",
      iso and iso.get("network") == "IoT" and iso.get("vlan") == 20)
check("reports the home's main network + VLAN",
      iso and iso.get("main_network") == "Default" and iso.get("main_vlan") == 1)

# 2. match by MAC works too
check("matches by MAC when IP is unknown",
      vlan_isolation(CLIENTS, mac="F0:B3:EC:42:2B:97") is not None)

# 3. a device on the MAIN LAN is not the cause -> None (never a false alarm)
check("a device on the main LAN is not flagged",
      vlan_isolation(CLIENTS, ip="192.168.1.50") is None)

# 4. OPTIONAL / dependency-free: unknowable cases return None, never raise
check("no clients (UniFi not configured) -> None",
      vlan_isolation([], ip="192.168.20.110") is None)
check("target not in the client list -> None",
      vlan_isolation(CLIENTS, ip="10.0.0.9") is None)
check("no ip and no mac -> None", vlan_isolation(CLIENTS) is None)
check("single-network home -> None (nothing to compare)",
      vlan_isolation([{"mac": "x", "ip": "192.168.1.9", "is_wired": True,
                       "network": "Default", "network_id": "netDEF",
                       "gw_vlan": 1}], ip="192.168.1.9") is None)

# ── wiring: healthmon consults it OPTIONALLY (Dave's rule: no dependency) ──
_HM = open(os.path.join(os.path.dirname(__file__), "..", "proos",
                        "healthmon.py"), encoding="utf-8").read()
check("healthmon NET_CLIENT defaults None (dependency-free)",
      "NET_CLIENT = None" in _HM)
check("link_unstable is gated on the UniFi client being configured",
      "NET_CLIENT is not None and NET_CLIENT.configured()" in _HM)
check("it reads the commissioned reachability witness for the IP",
      "reachability_sensor" in _HM and "_ip_from_sensor" in _HM)
check("it calls vlan_isolation for the evidence", "vlan_isolation(" in _HM)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

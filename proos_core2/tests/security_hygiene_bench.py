"""SECURITY HYGIENE — no secret in the source; the platform's own words and
defaults.
Run: python3 tests/security_hygiene_bench.py

13 Sep 2026, register 449 (Build G of the mirror programme). The audit's
Part 4 rows 8–9: a fixed default owner secret in the source ("NOT
fleet-safe", its own comment), the console's TLS verification assumed off
when Core provisioned the entry, and per-brand tables where the platform
holds the fact. Dave's rulings, 13 Sep: the DEFAULT INSTALLER PASSWORD
STAYS — boxes ship with it and the forced change on first login is the
mechanism; the owner secret, when the option is blank, is minted per box
and kept; the backup key is left as it is until he rules.

RULES DRIVEN (the real modules, the platform faked):
 1. owner_secret(): the option wins; with it blank a secret is minted ONCE
    and kept in Core's own store (beside hardware_id, not in the reset wipe
    list); the derived Developer password is stable across calls; no
    string in the source
 2. the default installer password is unchanged — proos-install (or the
    option), forced change on first login (the flag is still set)
 3. provisioning a console entry does not decide verify_ssl: the flow's
    own default is sent, or nothing
 4. integration names are the platform's manifests, kept in process; with
    none in hand the domain id itself — no table, no invented words
"""
from __future__ import annotations

import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
TD = tempfile.mkdtemp()
os.environ["PROOS_DATA_DIR"] = TD
os.environ.pop("PROOS_OWNER_SECRET", None)

PASS = 0
FAIL = []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  %s  wanted %r got %r" % (name, want, got))


def bare(src):
    return "\n".join(l for l in src.splitlines() if not l.lstrip().startswith("#"))


def read(*p):
    return open(os.path.join(ROOT, *p), encoding="utf-8").read()


# 1 · the owner secret
from proos import provision as P  # noqa: E402

s1 = P.owner_secret()
s2 = P.owner_secret()
check("with the option blank a secret is minted once and kept", (len(s1) >= 32, s1 == s2, os.path.exists(P.OWNER_SECRET_PATH)), (True, True, True))
check("  …kept beside hardware_id in Core's own store, not a .json the reset globs",
      (os.path.dirname(P.OWNER_SECRET_PATH) == os.path.dirname(P.HWID_PATH), P.OWNER_SECRET_PATH.endswith(".json")), (True, False))
p1, p2 = P.owner_password(), P.owner_password()
check("  …the derived Developer password is stable", (p1 == p2, p1.startswith("Px-")), (True, True))
os.environ["PROOS_OWNER_SECRET"] = "fleet-secret"
check("  …the option wins when set", P.owner_secret(), "fleet-secret")
check("  …and the derived password follows it", P.owner_password() != p1)
os.environ.pop("PROOS_OWNER_SECRET", None)
check("  …back to the kept secret, the same password as before", P.owner_password(), p1)
PV = bare(read("proos", "provision.py"))
check("no default owner secret in the source", ("proos-dev-bench-only" in PV, "OWNER_SECRET =" in PV), (False, False))
SRV = bare(read("server.py"))
wipe = SRV[SRV.index("net_witnesses.json"):SRV.index("terminal_audit.log")]
check("  …the reset's wipe list does not name it", "owner_secret" in wipe, False)

# 2 · the installer login — unchanged by ruling
check("the default installer password stays: proos-install unless the option says otherwise",
      P.INSTALLER_DEFAULT_PW, os.environ.get("PROOS_INSTALLER_PW") or "proos-install")
check("  …created with the forced change flag", "_set_installer_must_change(res.get(\"user_id\"), True)" in PV)

# 3 · verify_ssl is the flow's own default
from proos.unifi import UnifiLayer  # noqa: E402

layer = object.__new__(UnifiLayer)
step = {"data_schema": [{"name": "host"}, {"name": "port"}, {"name": "api_key"}, {"name": "verify_ssl", "default": True}]}
pl = layer._payload_for(step, "k", "", "", host="10.0.0.1")
check("provisioning sends the flow's own verify_ssl default, whatever it is", pl.get("verify_ssl"), True)
step2 = {"data_schema": [{"name": "host"}, {"name": "verify_ssl"}]}
pl2 = layer._payload_for(step2, "k", "", "", host="10.0.0.1")
check("  …and nothing at all when the flow states none — never a value Core decided", "verify_ssl" in pl2, False)
UN = bare(read("proos", "unifi.py"))
check("  …no forced verify_ssl False in the source", 'payload["verify_ssl"] = False' in UN, False)

# 4 · integration names from the platform
from proos import watcher as W  # noqa: E402

WT = bare(read("proos", "watcher.py"))
check("no per-brand integration-name table in the watcher", "_INTEG_NAME =" in WT and "_INTEG_NAME = {" in WT, False)
W._INTEG_NAMES.clear()
check("with no name in hand the domain id itself is shown — never invented words",
      (W._integ_name("apple_tv"), W._integ_name("")), ("apple_tv", ""))


class Cl:
    def integration_names(self):
        return {"apple_tv": "Apple TV", "unifiprotect": "UniFi Protect"}


from proos import netmap  # noqa: E402
_o1, _o2 = netmap.load_registries, netmap.load_areas
netmap.load_registries = lambda sd, c=None: ([], [], [])
netmap.load_areas = lambda sd, c=None: {}
try:
    W.discover_watches("/nowhere", client=Cl())
finally:
    netmap.load_registries, netmap.load_areas = _o1, _o2
check("discovery reads the platform's manifests and keeps them in process",
      (W._integ_name("apple_tv"), W._integ_name("unifiprotect")), ("Apple TV", "UniFi Protect"))
LH = bare(read("proos", "live_ha.py"))
check("  …through manifest/list on the WebSocket", '"manifest/list"' in LH and "def integration_names" in LH)

print("\n%d checks passed, %d failed%s" % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

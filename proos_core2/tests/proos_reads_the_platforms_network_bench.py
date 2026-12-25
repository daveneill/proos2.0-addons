"""PROOS READS THE PLATFORM'S NETWORK, IT DOES NOT SIGN IN — register 691 (Dave, 6 Oct 2026:
"Just do what the platform does why rebuild it"; the UniFi console locked everyone out with
"You've reached the login attempt limit" while ProOS kept signing in on its own).
Run: python3 tests/proos_reads_the_platforms_network_bench.py

BEHAVIOUR, driven through the real server code:
 1. the network gear is the platform's own UniFi device trackers (MAC unique id): home =
    online, not_home = offline, anything else = unknown; network clients are not gear
 2. no UniFi Network integration → no gear, and "no integration" is answered from the
    platform's own entries
 3. ProOS never signs in to the controller (Network) or the Protect console (private API)
 4. switch-port readings are not provided, and say nothing (no instruction to follow)
"""
import importlib.util
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_platnet_")
_spec = importlib.util.spec_from_file_location("proserver_platnet", os.path.join(HERE, "..", "server.py"))
srv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(srv)
from proos import unifinet, unifi  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


class FakeHA:
    def __init__(self, reg, states, entries):
        self._r, self._s, self._e = reg, states, entries

    def entity_registry(self):
        return self._r

    def config_entries(self, domain=None):
        return self._e

    def all_states(self):
        return self._s


REG = [
    {"entity_id": "device_tracker.av_rack_usw_48", "platform": "unifi", "unique_id": "24:5a:4c:59:35:cb"},
    {"entity_id": "device_tracker.hallway", "platform": "unifi", "unique_id": "24:5a:4c:63:f3:0f"},
    {"entity_id": "device_tracker.mudroom", "platform": "unifi", "unique_id": "24:5a:4c:64:17:ad"},
    {"entity_id": "device_tracker.office_tv", "platform": "unifi", "unique_id": "default-7c:2c:67:77:86:20"},
    {"entity_id": "sensor.av_rack_usw_48_3", "platform": "unifi", "unique_id": "device_state-24:5a:4c:59:35:cb"},
]
STATES = [
    {"entity_id": "device_tracker.av_rack_usw_48", "state": "home", "attributes": {"friendly_name": "AV Rack USW 48"}},
    {"entity_id": "device_tracker.hallway", "state": "not_home", "attributes": {"friendly_name": "Hallway"}},
    {"entity_id": "device_tracker.mudroom", "state": "unavailable", "attributes": {"friendly_name": "Mudroom"}},
    {"entity_id": "device_tracker.office_tv", "state": "home", "attributes": {"friendly_name": "Office TV"}},
]
srv._all_states = lambda c: c.all_states()
srv._client = FakeHA(REG, STATES, [{"domain": "unifi", "state": "loaded"}])

g = srv._controller_gear()
check("1 · the platform's gear: three switches and access points, by MAC", sorted(g), sorted(["24:5a:4c:59:35:cb", "24:5a:4c:63:f3:0f", "24:5a:4c:64:17:ad"]))
check("1 · home = online", g["24:5a:4c:59:35:cb"]["online"], True)
check("1 · not_home = offline", g["24:5a:4c:63:f3:0f"]["online"], False)
check("1 · unavailable = unknown, never a claim", g["24:5a:4c:64:17:ad"]["online"], None)
check("1 · a network client is not gear", "7c:2c:67:77:86:20" in g, False)
check("1 · the name is the platform's", g["24:5a:4c:59:35:cb"]["name"], "AV Rack USW 48")
# REGISTER 899 (seen on the box 16 Oct: "Network gear offline — Bedroom - TV Bedroom - TV"): the UniFi integration names
# its tracker after the device, so the platform's friendly name is the name twice. The gear is named ONCE.
class FakeHA2(FakeHA):
    def device_registry(self):
        return [{"id": "dev_bed", "name": "Bedroom - TV", "name_by_user": None}, {"id": "dev_us", "name": "US 24 PoE 250W", "name_by_user": "Garage Switch"}]


_reg2 = [{"entity_id": "device_tracker.bedroom_tv", "platform": "unifi", "unique_id": "68:d7:9a:49:0a:0a", "device_id": "dev_bed", "original_name": "Bedroom - TV"},
         {"entity_id": "device_tracker.us_24", "platform": "unifi", "unique_id": "24:5a:4c:00:00:01", "device_id": "dev_us", "original_name": "US 24 PoE 250W"},
         {"entity_id": "device_tracker.renamed", "platform": "unifi", "unique_id": "24:5a:4c:00:00:02", "device_id": "dev_bed", "name": "Rack Switch"}]
_st2 = [{"entity_id": "device_tracker.bedroom_tv", "state": "not_home", "attributes": {"friendly_name": "Bedroom - TV Bedroom - TV"}},
        {"entity_id": "device_tracker.us_24", "state": "not_home", "attributes": {"friendly_name": "US 24 PoE 250W US 24 PoE 250W"}},
        {"entity_id": "device_tracker.renamed", "state": "home", "attributes": {"friendly_name": "Rack Switch"}}]
_keep = srv._client
srv._client = FakeHA2(_reg2, _st2, [{"domain": "unifi", "state": "loaded"}])
g2 = srv._controller_gear()
check("1b · the gear is named once — the device's name, never the platform's doubled friendly name (899)",
      g2["68:d7:9a:49:0a:0a"]["name"], "Bedroom - TV")
check("1b · …the installer's own name for the device wins", g2["24:5a:4c:00:00:01"]["name"], "Garage Switch")
check("1b · …and a name given to the tracker itself wins over both", g2["24:5a:4c:00:00:02"]["name"], "Rack Switch")
srv._client = _keep
check("2 · a UniFi Network integration is present", srv._network_integration_present(), True)

srv._client = FakeHA([], [], [{"domain": "hue", "state": "loaded"}])
check("2 · no integration: no gear", srv._controller_gear(), None)
check("2 · …and it is answered from the platform's entries", srv._network_integration_present(), False)

try:
    unifinet.UniFiNetClient(None)._login()
    msg = "signed in"
except unifinet.NetError as e:
    msg = str(getattr(e, "message", e))
check("3 · ProOS never signs in to the UniFi controller", "does not sign in" in msg)
# RE-PINNED 7 Oct 2026 (register 699, Dave: "Everything needs to support Unifi API not reverse engineered"):
# the private Protect surface is gone altogether — no sign-in method, no private base, and a request to
# anything but the official Integration API is refused before it leaves Core.
_U = open(os.path.join(os.path.dirname(__file__), "..", "proos", "unifi.py"), encoding="utf-8").read()
check("3 · …nor to the Protect console's private API — the sign-in and the private surface no longer exist",
      (hasattr(unifi.ProtectClient, "_session_login"), hasattr(unifi, "PRIVATE"), "/proxy/protect/api" in _U.split('"""', 2)[2]),
      (False, False, False))
try:
    unifi.ProtectClient(None)._req("GET", "/proxy/protect/api", "/events")
    msg = "sent"
except unifi.ProtectError as e:
    msg = e.message
except Exception as e:  # noqa: BLE001
    msg = str(e)
check("3 · …and anything but the official Integration API is refused", "official" in msg or "not configured" in msg)

p = srv._physical_status()
check("4 · port readings are not provided, with no instruction to follow",
      (p.get("available"), p.get("not_provided"), p.get("why")), (False, True, ""))
check("4 · …and no device has a port reading", srv._device_port_reading("media_player.office_tv"), None)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

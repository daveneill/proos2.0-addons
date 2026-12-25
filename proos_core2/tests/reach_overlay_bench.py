"""The tracker overlay must not throw away the address.
Run: python3 tests/reach_overlay_bench.py

FOUND ON DAVE'S SCREEN, 16 AUGUST 2026, AN HOUR AFTER SHIPPING 1.0.425.

He opened Pro's awareness list to look for the new physical port line and it
was not there. Not a rendering fault — Core was serving no port reading at all,
for any device.

WHY. `netmap.harvest()` builds `{entity: {"ip": ...}}` from the registries.
`harvest_unifi_trackers()` then overlays the controller's own client tracker as
the authoritative witness — and **replaced** the spec outright:

    out[eid] = {"sensor": tracker, "via": "unifi_tracker"}

The address was gone. That was harmless while the ip existed only to drive a
TCP probe the tracker supersedes. It stopped being harmless the moment the
physical port reading needed to look a device up in the controller BY ITS
ADDRESS — and on his box **every** watched device has a UniFi tracker, so
every single one lost its ip and the feature silently did nothing.

**No bench named `harvest_unifi_trackers`.** That is the whole reason this
shipped: 111 trackers on the live box, a function at the centre of the second
signal, and nothing driving it. This is that bench.

WHAT IT PINS
------------
 1. the tracker becomes the witness — the controller's view beats a probe
 2. **the address survives**, so the device can still be found in the
    controller's client table
 3. precedence is unchanged: `sensor` is consulted first, `ip` only as fallback
 4. a device with no matching tracker is left exactly as it was
 5. a failure to read the template claims nothing
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import netmap as nm                                   # noqa: E402
from proos.watcher import Watcher                                # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


TRACKERS = ('[{"e": "device_tracker.shield_bedroom", "ip": "192.168.1.189",'
            '  "mac": "58:d3:00:00:00:01"},'
            ' {"e": "device_tracker.samsung_tv_bedroom", "ip": "192.168.1.160",'
            '  "mac": "5c:c1:d7:21:c3:9a"}]')


class _HA:
    fail = False

    @staticmethod
    def render_template(_t):
        if _HA.fail:
            raise RuntimeError("template render failed")
        return TRACKERS


IPMAP = {
    "remote.bedroom_shield": {"ip": "192.168.1.189", "port": 7000},
    "media_player.bedroom_tv": {"ip": "192.168.1.160"},
    "media_player.office_sonos": {"ip": "192.168.1.10"},   # no tracker
}

# ── 1 · the controller's tracker becomes the witness ──────────────────────
out = nm.harvest_unifi_trackers(_HA, IPMAP)
check("a device with a matching tracker gets it as its witness",
      out["remote.bedroom_shield"]["sensor"], "device_tracker.shield_bedroom")
check("  …marked as coming from the controller",
      out["remote.bedroom_shield"]["via"], "unifi_tracker")

# ── 2 · THE DEFECT: the address must survive ──────────────────────────────
check("THE 16 AUG DEFECT: the device's ADDRESS is not thrown away",
      out["remote.bedroom_shield"].get("ip"), "192.168.1.189")
check("  …for every overlaid device, not just some",
      out["media_player.bedroom_tv"].get("ip"), "192.168.1.160")
check("  …so the physical port reading can still find it in the controller",
      all(s.get("ip") for s in out.values()), True)

# ── 3 · precedence is unchanged: the tracker still wins ───────────────────
# Both keys are now present. The witness resolver must still consult the
# SENSOR and never fall back to probing an address it was told to stop using.
class _C:
    def __init__(self, st):
        self.states = st

    def snapshot(self, eids):
        return {e: {"state": self.states[e]} for e in eids if e in self.states}


W = [{"name": "Bedroom Shield", "kind": "media",
      "entity": "remote.bedroom_shield", "healthy_when": "available",
      "ignore_states": [], "fault_after": 30, "power_aware": True,
      "guidance": "g"}]
w = Watcher(_C({"remote.bedroom_shield": "on",
                "device_tracker.shield_bedroom": "home"}),
            watches=list(W),
            reachability={"remote.bedroom_shield":
                          out["remote.bedroom_shield"]},
            now=lambda: 1.0)
w.tick()
check("with BOTH keys present the SENSOR is what answers — the controller's "
      "view still beats a blind probe",
      w.report()["items"][0]["reachable"], True)
check("  …and it counts as confirmed evidence",
      w.report()["items"][0]["signal"], "confirmed")

# ── 4 · a device with no tracker is left alone ────────────────────────────
check("a device the controller does not know is NOT overlaid",
      "media_player.office_sonos" in out, False)
check("  …so its original probe spec survives untouched",
      IPMAP["media_player.office_sonos"], {"ip": "192.168.1.10"})

# ── 5 · blind is not broken ───────────────────────────────────────────────
_HA.fail = True
check("a template that fails overlays NOTHING, rather than clearing witnesses",
      nm.harvest_unifi_trackers(_HA, IPMAP), {})
_HA.fail = False
check("no ip map at all overlays nothing", nm.harvest_unifi_trackers(_HA, {}),
      {})

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

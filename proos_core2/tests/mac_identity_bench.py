"""The network witness is found by the device's MAC — DRIVEN (register 1017; audit 1013 step 3).
Run: python3 tests/mac_identity_bench.py

Read on Dave's box, 26 Oct 2026: the Bedroom and Living Room TVs were off; their UniFi trackers read not_home and
carried NO ip (UniFi drops a client's address when it leaves). The witness was joined by address only, so both TVs
had no witness — and the sweep said "no network witness bound" about devices the platform links, by MAC, to a UniFi
client. The Family Room TV, on, had an address and a witness. netmap built a MAC table and never used it.

 1. an OFF TV whose tracker has no address is bound by the MAC the platform holds for it
 2. the address the device had is kept beside the witness (the port reading needs it)
 3. a client on a private MAC (the Apple TV case) still joins by address
 4. the MAC beats an address that now belongs to another client (a stale DHCP lease)
 5. a device with neither a matching MAC nor address gets nothing; a sensor entity is never given a witness
 6. MACs match in any spelling (AA-BB… / aa:bb…)
 7. DRIVEN THROUGH THE REAL WATCHER, the readings that follow from it agree with the platform:
    TV off + away -> normal (not a fault); TV unavailable + away -> offline; a device's OWN connection sensor still
    outranks the tracker
 8. a template that cannot be read binds nothing (never clears or invents)
"""
import json
import os
import sys
import tempfile

os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_mac_")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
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


TRACKERS = [
    {"e": "device_tracker.samsung_tv_bedroom", "ip": "", "mac": "5c:c1:d7:21:c3:9a"},           # off: no address
    {"e": "device_tracker.samsung_tv_family_room", "ip": "192.168.8.160", "mac": "5c:c1:d7:00:00:02"},
    {"e": "device_tracker.apple_tv_private", "ip": "192.168.8.233", "mac": "58:d3:00:00:00:09"},  # private MAC
    {"e": "device_tracker.someone_elses_phone", "ip": "192.168.8.150", "mac": "aa:aa:aa:aa:aa:aa"},
    {"e": "device_tracker.office_tv", "ip": "192.168.8.171", "mac": "5c:c1:d7:00:00:03"},
]
DEVICES = [
    {"id": "d_btv", "connections": [["mac", "5C-C1-D7-21-C3-9A"]]},
    {"id": "d_ftv", "connections": [["mac", "5c:c1:d7:00:00:02"]]},
    {"id": "d_atv", "connections": [["mac", "9e:32:00:00:00:01"]]},      # the integration's MAC, not UniFi's
    {"id": "d_otv", "connections": [["mac", "5c:c1:d7:00:00:03"]]},
    {"id": "d_none", "connections": []},
]
ENTS = [
    {"entity_id": "media_player.bedroom_tv", "device_id": "d_btv"},
    {"entity_id": "sensor.bedroom_tv_signal", "device_id": "d_btv"},
    {"entity_id": "media_player.family_room_tv", "device_id": "d_ftv"},
    {"entity_id": "remote.apple_tv", "device_id": "d_atv"},
    {"entity_id": "media_player.office_tv", "device_id": "d_otv"},
    {"entity_id": "media_player.mystery", "device_id": "d_none"},
]
IPMAP = {
    "media_player.bedroom_tv": {"ip": "192.168.8.158"},          # the address the platform holds from setup
    "media_player.family_room_tv": {"ip": "192.168.8.160"},
    "remote.apple_tv": {"ip": "192.168.8.233"},
    "media_player.office_tv": {"ip": "192.168.8.150"},            # stale: that address is now someone's phone
    "media_player.mystery": {"ip": "192.168.8.99"},
}


class HA:
    fail = False

    def render_template(self, _t):
        if HA.fail:
            raise RuntimeError("template failed")
        return json.dumps(TRACKERS)

    def device_registry(self):
        return DEVICES

    def entity_registry(self):
        return ENTS


out = nm.harvest_unifi_trackers(HA(), IPMAP)
b = out.get("media_player.bedroom_tv") or {}
check("1 · the OFF Bedroom TV (tracker has no address) is bound by its MAC",
      (b.get("sensor"), b.get("via")), ("device_tracker.samsung_tv_bedroom", "unifi_tracker_mac"))
check("2 · …and the address the platform holds is kept beside it", b.get("ip"), "192.168.8.158")
check("1 · the ON Family Room TV is bound too (by MAC)", (out.get("media_player.family_room_tv") or {}).get("sensor"),
      "device_tracker.samsung_tv_family_room")
a = out.get("remote.apple_tv") or {}
check("3 · the Apple TV on a private MAC still joins by address",
      (a.get("sensor"), a.get("via")), ("device_tracker.apple_tv_private", "unifi_tracker"))
check("4 · the MAC beats a stale address that now belongs to someone's phone",
      (out.get("media_player.office_tv") or {}).get("sensor"), "device_tracker.office_tv")
check("5 · no MAC match and no address match -> nothing", "media_player.mystery" in out, False)
check("5 · a sensor entity is never given a witness", "sensor.bedroom_tv_signal" in out, False)
check("6 · MACs match whatever the spelling (5C-C1-… vs 5c:c1:…)", b.get("sensor") is not None, True)

# under the OLD join (address only) the Bedroom TV had no witness — the defect, reproduced
old = {e: s for e, s in out.items() if s.get("via") == "unifi_tracker"}
check("the defect, reproduced: an address-only join would leave the off Bedroom TV unwitnessed",
      "media_player.bedroom_tv" in old, False)


# 7 · through the real watcher
def run(state, tracker, inline=None):
    w = {"name": "Bedroom TV", "kind": "display", "entity": "media_player.bedroom_tv", "healthy_when": "available",
         "ignore_states": [], "fault_after": 45, "platform": "samsungtv", "power_aware": True,
         "guidance": "g", "guidance_wedged": "g"}
    if inline:
        w["reach"] = {"sensor": inline}

    class C:
        def snapshot(self, ents):
            return {"media_player.bedroom_tv": {"state": state}, "device_tracker.samsung_tv_bedroom": {"state": tracker},
                    "binary_sensor.tv_connection": {"state": "on"}}

        def _req(self, *a, **k):
            return []

    clk = [1000.0]
    wt = Watcher(C(), watches=[w], reachability={"media_player.bedroom_tv": out["media_player.bedroom_tv"]},
                 now=lambda: clk[0], audit_path=os.path.join(os.environ["PROOS_DATA_DIR"], "a.log"))
    for _ in range(6):
        wt.tick()
        clk[0] += 30
    return wt.report()["items"][0]


i = run("off", "not_home")
check("7 · TV off + tracker away -> normal, not a fault (the platform says off)", i["status"] != "fault", True)
check("7 · …and it is no longer 'no witness': the tracker is the witness",
      i["witness_sensor"], "device_tracker.samsung_tv_bedroom")
i = run("unavailable", "not_home")
check("7 · TV unavailable + tracker away -> offline (both agree)", (i["status"], i["verdict"]), ("fault", "offline"))
i = run("on", "home", inline="binary_sensor.tv_connection")
check("7 · a device's OWN connection sensor still outranks the tracker", i["witness_sensor"], "binary_sensor.tv_connection")

# 8 · blind is not broken
HA.fail = True
check("8 · a template that fails binds nothing", nm.harvest_unifi_trackers(HA(), IPMAP), {})
HA.fail = False

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

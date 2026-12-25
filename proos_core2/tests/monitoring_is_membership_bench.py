"""Monitoring is membership — DRIVEN (register 1015; audit 1013 step 2).
Run: python3 tests/monitoring_is_membership_bench.py

The product law: "an assigned room reports". On Dave's box, 26 Oct 2026, ten devices assigned to rooms were never
watched because their brand was on no list: Shelly relays shown as lights by the platform's switch_as_x helper, Bond
blinds, the ESPHome Pro Mic (offline, and Pro said nothing). The fakes are those devices, shape for shape.

 1. every enabled device assigned to a room is watched, whatever its brand (switch_as_x light, Bond cover, ESPHome)
 2. the control that stands for it is a real control (the light, the cover), never a diagnostic or hidden entity
 3. a device in NO room, a service entry and a disabled device are not made members
 4. a brand already on a list keeps its own watch exactly as before (LIFX lamp: lighting, recovery as before)
 5. a hardware twin (Marantz as denonavr + heos) is still ONE watch
 6. a member watch claims only the platform's word: no recovery, not power-aware, guidance that says "unavailable"
 7. DRIVEN THROUGH THE REAL WATCHER: the platform says Pro Mic is unavailable -> it is a fault on /watchers;
    the platform says the relay is "off" -> not a fault
 8. DRIVEN THROUGH THE REAL MESSENGER: the member fault never reaches a phone (Dave, 26 Oct: critical only by
    default), while a branded fault in the same pass (a Sonos) still does — the filter is the flag, not a muted messenger
"""
import os
import sys
import tempfile

_DATA = tempfile.mkdtemp(prefix="proos_mm_")
os.environ["PROOS_DATA_DIR"] = _DATA
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import watcher as W, netmap, proactive as P          # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


ENTRIES = [{"entry_id": "sh", "domain": "shelly"}, {"entry_id": "sx", "domain": "switch_as_x"},
           {"entry_id": "bo", "domain": "bond"}, {"entry_id": "es", "domain": "esphome"},
           {"entry_id": "lx", "domain": "lifx"}, {"entry_id": "dn", "domain": "denonavr"},
           {"entry_id": "he", "domain": "heos"}, {"entry_id": "sun", "domain": "sun"}, {"entry_id": "so", "domain": "sonos"}]
DEVICES = [
    {"id": "d_relay", "name": "Main Lights", "area_id": "office", "config_entries": ["sh", "sx"]},
    {"id": "d_blind", "name": "Office Blinds", "area_id": "office", "config_entries": ["bo"]},
    {"id": "d_mic", "name": "Pro Mic", "area_id": "office", "config_entries": ["es"]},
    {"id": "d_loose", "name": "Spare Sensor", "area_id": None, "config_entries": ["es"]},
    {"id": "d_svc", "name": "Sun", "area_id": "office", "config_entries": ["sun"], "entry_type": "service"},
    {"id": "d_off", "name": "Old Relay", "area_id": "office", "config_entries": ["sh"], "disabled_by": "user"},
    {"id": "d_lamp", "name": "Bec's Lamp", "area_id": "bedroom", "config_entries": ["lx"]},
    {"id": "d_sonos", "name": "Office Sonos", "area_id": "office", "config_entries": ["so"]},
    {"id": "d_avr", "name": "Marantz SR5014", "area_id": "living", "config_entries": ["dn"],
     "identifiers": [["denonavr", "Marantz SR5014-BHL36191003541"]], "connections": []},
    {"id": "d_heos", "name": "Marantz SR5014", "area_id": "living", "config_entries": ["he"],
     "identifiers": [["heos", "x"]], "serial_number": "BHL36191003541", "connections": []},
]
ENTS = [
    {"entity_id": "switch.office_main", "device_id": "d_relay", "platform": "shelly", "hidden_by": "integration"},
    {"entity_id": "event.office_main_button", "device_id": "d_relay", "platform": "shelly"},
    {"entity_id": "light.office_main_lights", "device_id": "d_relay", "platform": "switch_as_x"},
    {"entity_id": "sensor.office_main_rssi", "device_id": "d_relay", "platform": "shelly", "entity_category": "diagnostic"},
    {"entity_id": "button.office_blinds_preset", "device_id": "d_blind", "platform": "bond"},
    {"entity_id": "cover.office_blinds", "device_id": "d_blind", "platform": "bond"},
    {"entity_id": "sensor.pro_mic_temperature", "device_id": "d_mic", "platform": "esphome"},
    {"entity_id": "media_player.pro_mic", "device_id": "d_mic", "platform": "esphome"},
    {"entity_id": "assist_satellite.pro_mic", "device_id": "d_mic", "platform": "esphome"},
    {"entity_id": "sensor.spare_temp", "device_id": "d_loose", "platform": "esphome"},
    {"entity_id": "sensor.sun_next_dawn", "device_id": "d_svc", "platform": "sun"},
    {"entity_id": "switch.old_relay", "device_id": "d_off", "platform": "shelly"},
    {"entity_id": "light.becs_lamp", "device_id": "d_lamp", "platform": "lifx"},
    {"entity_id": "media_player.office_sonos", "device_id": "d_sonos", "platform": "sonos"},
    {"entity_id": "media_player.marantz_sr5014", "device_id": "d_avr", "platform": "denonavr"},
    {"entity_id": "media_player.marantz_sr5014_2", "device_id": "d_heos", "platform": "heos"},
]
netmap.load_registries = lambda sd, c=None: (ENTRIES, DEVICES, ENTS)
netmap.load_areas = lambda sd, c=None: {"office": "Office", "bedroom": "Bedroom", "living": "Living Room"}
ws = W.discover_watches("/nowhere")
by = {w["entity"]: w for w in ws}

check("1 · the switch_as_x relay light is watched", "light.office_main_lights" in by)
check("1 · the Bond blind is watched", "cover.office_blinds" in by)
check("1 · the ESPHome Pro Mic is watched", any(w["name"] == "Pro Mic" for w in ws))
check("2 · the relay stands by its light, never its hidden switch, event or diagnostic sensor",
      [e for e in by if e in ("switch.office_main", "event.office_main_button", "sensor.office_main_rssi")], [])
check("2 · Pro Mic stands by its media player (a control), not its temperature sensor",
      next((w["entity"] for w in ws if w["name"] == "Pro Mic"), None), "media_player.pro_mic")
check("3 · a device in no room is not made a member", "sensor.spare_temp" in by, False)
check("3 · a service entry is not a member", "sensor.sun_next_dawn" in by, False)
check("3 · a disabled device is not a member", "switch.old_relay" in by, False)
lamp = by.get("light.becs_lamp") or {}
check("4 · the LIFX lamp keeps its own lighting watch", (lamp.get("kind"), bool(lamp.get("membership"))), ("lighting", False))
check("4 · …and its recovery, as before", bool(lamp.get("recover")), True)
check("5 · the Marantz twins are still ONE watch",
      [e for e in by if e.startswith("media_player.marantz")], ["media_player.marantz_sr5014"])
mic = next(w for w in ws if w["name"] == "Pro Mic")
check("6 · a member watch has no recovery", "recover" in mic, False)
check("6 · …is NOT power-aware (no calm standby the platform never said) and is a member that does not notify",
      (bool(mic.get("power_aware")), mic.get("membership"), mic.get("notify")), (False, True, False))
check("6 · …and says only what the platform said", "reports Pro Mic as unavailable" in mic["guidance"], True)


# 7 · through the real watcher
class Box:
    def __init__(self):
        self.states = {w["entity"]: {"state": "on"} for w in ws}
        self.sent = []

    def snapshot(self, ents):
        return {e: self.states.get(e, {"state": "unknown"}) for e in ents}

    def _req(self, method, path, data=None):
        if path == "/api/services":
            return [{"domain": "notify", "services": {"mobile_app_dave": {}}}]
        if path.startswith("/api/services/notify/"):
            self.sent.append((data or {}).get("title") or (data or {}).get("message"))
            return []
        return []

    def entity_registry(self):
        return ENTS

    def device_registry(self):
        return DEVICES


box = Box()
clock = [1000.0]
wt = W.Watcher(box, watches=ws, now=lambda: clock[0], audit_path=os.path.join(_DATA, "audit.log"))
box.states["media_player.pro_mic"] = {"state": "unavailable"}
box.states["light.office_main_lights"] = {"state": "off"}
box.states["media_player.office_sonos"] = {"state": "unavailable"}
for _ in range(6):
    wt.tick()
    clock[0] += 30
rep = wt.report()
it = {i["entity"]: i for i in rep["items"]}
check("7 · the platform says Pro Mic is unavailable -> a fault on /watchers",
      it["media_player.pro_mic"]["status"], "fault")
check("7 · the platform says the relay is off -> not a fault", it["light.office_main_lights"]["status"] != "fault", True)
check("7 · the report says it is a member that does not notify",
      (it["media_player.pro_mic"]["membership"], it["media_player.pro_mic"]["notify"]), (True, False))

# 8 · through the real messenger
P._quiet = lambda: False
pr = P.Proactive(box, wt)
did = pr.sweep()
check("8 · the member fault (Pro Mic) does not reach a phone",
      any("Pro Mic" in str(x) for x in box.sent) or "media_player.pro_mic" in (did.get("notified") or []), False)
check("7 · a branded fault in the same pass (the Office Sonos) is a fault too", it["media_player.office_sonos"]["status"], "fault")
check("8 · (1022) the branded Sonos fault does not reach the phone by default either — not on the critical list",
      any("Office Sonos" in str(x) for x in box.sent), False)
P.set_device_optin("d_sonos", True)
pr2 = P.Proactive(box, wt)
pr2.sweep()
check("8 · …with the Sonos's notifications switch on, it does",
      any("Office Sonos" in str(x) for x in box.sent), True)

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

"""The Apple TV driver's Connection sensor hears every connect and disconnect (register 1031) — DRIVEN.
Run: python3 tests/apple_tv_connection_sensor_hears_the_driver_bench.py

Found 27 Oct on Dave's box (register 1030, F1): binary_sensor.<room>_apple_tv_connectivity read CONNECTED for Family Room
and Bedroom while both drivers had been disconnected since the day before (remote off, keyboard unavailable). The sensor
gives itself its own id (<id>_connection, so it does not collide with the keyboard sensor), and the shared entity code
listened for connect / disconnect under the ENTITY's id — "<signal>_<id>_connection", which the driver never sends. The
sensor kept whatever it read at start-up: "assumed, not confirmed" in the one reading added to be the confirmation.

DRIVES the real core/drivers/apple_tv/entity.py and binary_sensor.py against a stand-in platform (the platform's
dispatcher, entity and binary-sensor bases are replaced by minimal fakes; the driver's own code is untouched):
 1. a sensor added while the driver is disconnected reads off
 2. the driver connects (the manager's own signal, addressed by the device's id) → the sensor reads on, and it is WRITTEN
 3. the driver disconnects → the sensor reads off, written
 4. it reconnects → on again (it follows every change, not just the first)
 5. the remote (whose id IS the device's id) still follows the same signals — nothing else changed
 6. the sensor stays available throughout (an always-present reading for Health)
"""
import asyncio
import importlib.util
import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
DRV = os.path.join(HERE, "..", "drivers", "apple_tv")
DRV = os.environ.get("ATV_DRIVER_DIR", DRV)            # lets the bench be pointed at an older copy to prove it fails

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


# ── a minimal stand-in platform ─────────────────────────────────────────────────────────────────────────────────────
_LISTENERS = {}


def _mod(name, **kw):
    m = types.ModuleType(name)
    m.__dict__.update(kw)
    sys.modules[name] = m
    return m


def async_dispatcher_connect(hass, signal, target):
    _LISTENERS.setdefault(signal, []).append(target)
    return lambda: _LISTENERS[signal].remove(target)


def send(signal, *args):
    for t in list(_LISTENERS.get(signal, [])):
        t(*args)


class Entity:
    hass = None
    _attr_unique_id = None
    _attr_available = True

    @property
    def unique_id(self):
        return self._attr_unique_id

    @property
    def available(self):
        return self._attr_available

    def async_on_remove(self, f):
        pass

    def async_write_ha_state(self):
        self.written = getattr(self, "written", 0) + 1


class BinarySensorEntity(Entity):
    _attr_is_on = None

    @property
    def is_on(self):
        return self._attr_is_on


class RemoteEntity(Entity):
    pass


class _Enum:
    def __getattr__(self, k):
        return k


_mod("homeassistant")
_mod("homeassistant.core", callback=lambda f: f, HomeAssistant=object)
_mod("homeassistant.const", CONF_NAME="name", EntityCategory=_Enum())
_mod("homeassistant.helpers")
_mod("homeassistant.helpers.dispatcher", async_dispatcher_connect=async_dispatcher_connect)
_mod("homeassistant.helpers.entity", Entity=Entity)
_mod("homeassistant.helpers.device_registry", DeviceInfo=dict)
_mod("homeassistant.helpers.entity_platform", AddConfigEntryEntitiesCallback=object)
_mod("homeassistant.components")
_mod("homeassistant.components.binary_sensor", BinarySensorEntity=BinarySensorEntity, BinarySensorDeviceClass=_Enum())
_mod("homeassistant.components.remote", RemoteEntity=RemoteEntity, ATTR_DELAY_SECS="delay_secs",
     ATTR_HOLD_SECS="hold_secs", ATTR_NUM_REPEATS="num_repeats", DEFAULT_DELAY_SECS=0.4, DEFAULT_HOLD_SECS=0)
_mod("pyatv")
_mod("pyatv.interface", AppleTV=object, KeyboardListener=object)
_mod("pyatv.const", FeatureName=_Enum(), FeatureState=_Enum(), KeyboardFocusState=_Enum(), InputAction=_Enum())

# the driver package: its real const.py, entity.py, binary_sensor.py and remote.py; its __init__ (the manager) stood in
pkg = _mod("atvpkg", __path__=[DRV])


def _load(name):
    spec = importlib.util.spec_from_file_location("atvpkg." + name, os.path.join(DRV, name + ".py"))
    m = importlib.util.module_from_spec(spec)
    sys.modules["atvpkg." + name] = m
    spec.loader.exec_module(m)
    return m


const = _load("const")
pkg.AppleTVManager = object
pkg.AppleTvConfigEntry = object
pkg.SIGNAL_CONNECTED = const.SIGNAL_CONNECTED
pkg.SIGNAL_DISCONNECTED = const.SIGNAL_DISCONNECTED
entity = _load("entity")
bs = _load("binary_sensor")
rm = _load("remote")


class Manager:
    atv = None


IDENT = "AA:BB:CC:DD:EE:FF"
mgr = Manager()
sensor = bs.AppleTVConnection("Bedroom Apple TV", IDENT, mgr)
remote = rm.AppleTVRemote("Bedroom Apple TV", IDENT, mgr)
asyncio.run(sensor.async_added_to_hass())
asyncio.run(remote.async_added_to_hass())

check("1 · added while the driver is disconnected, the sensor reads off", sensor.is_on, False)
check("6 · …and it is available", sensor.available, True)

ATV = object()
mgr.atv = ATV
send(f"{const.SIGNAL_CONNECTED}_{IDENT}", ATV)
check("2 · the driver connects → the sensor reads on", sensor.is_on, True)
check("2 · …and the new reading is written to the platform", getattr(sensor, "written", 0) >= 1)

w = sensor.written if hasattr(sensor, "written") else 0
mgr.atv = None
send(f"{const.SIGNAL_DISCONNECTED}_{IDENT}")
check("3 · the driver disconnects → the sensor reads off", sensor.is_on, False)
check("3 · …written", getattr(sensor, "written", 0) > w)

mgr.atv = ATV
send(f"{const.SIGNAL_CONNECTED}_{IDENT}", ATV)
check("4 · it reconnects → on again (every change is followed)", sensor.is_on, True)
check("5 · the remote follows the same signals (its own connection: on)", remote.is_on, True)
mgr.atv = None
send(f"{const.SIGNAL_DISCONNECTED}_{IDENT}")
check("5 · …and off with the disconnect", remote.is_on, False)
check("6 · the sensor stays available throughout", sensor.available, True)
check("· the sensor keeps its own id (no clash with the keyboard sensor)", sensor.unique_id, IDENT + "_connection")

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

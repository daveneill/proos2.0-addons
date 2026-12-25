"""THE PROOS NEST DRIVER READS AND COMMANDS A THERMOSTAT — register 1627 (2 Dec 2026).
Run: python3 tests/the_nest_driver_reads_and_commands_a_thermostat_bench.py

Dave 2 Dec 2026: "build and integration for Nest Thermostats … a proper one". The driver's reading and commanding is one plain
module (drivers/proos_nest/sdm.py), held here to Google's own thermostat guide (developers.google.com/nest/device-access/api/
thermostat, read 2 Dec): modes HEAT / COOL / HEATCOOL / OFF; Eco is a separate switch (MANUAL_ECO / OFF); a setpoint can be changed
only in HEAT (SetHeat), COOL (SetCool) or HEATCOOL (SetRange), in Celsius, never while OFF or in Eco; Eco's own setpoints are the
person's and cannot be changed; the fan is a timer.
 1. a thermostat as Google sends it is read into plain facts; a camera is not a thermostat
 2. what the thermostat does not report is None — never a made-up number
 3. in Eco the target shown is Eco's own
 4. each command is spelled as Google's guide spells it
 5. a temperature is set with the command for the mode it is in; a range needs both ends
 6. OFF or Eco: the change is refused in words, and nothing is sent
 7. Google's addresses are built from the project and the device's own name
 8. the driver's files are there, read as Python, name ProOS and Google only, and ride in the zip
"""
import ast, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); CORE = os.path.dirname(HERE)
DRV = os.path.join(CORE, "drivers", "proos_nest"); sys.path.insert(0, DRV)
PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want: PASS += 1; print("PASS  " + name)
    else: FAIL.append(name); print("FAIL  " + name + "  wanted %r got %r" % (want, got))

import sdm as S

T = {"name": "enterprises/proj/devices/DEV1", "type": "sdm.devices.types.THERMOSTAT",
     "traits": {"sdm.devices.traits.Info": {"customName": "Hallway"},
                "sdm.devices.traits.Humidity": {"ambientHumidityPercent": 41.0},
                "sdm.devices.traits.Connectivity": {"status": "ONLINE"},
                "sdm.devices.traits.Fan": {"timerMode": "ON", "timerTimeout": "2026-12-02T03:22:42Z"},
                "sdm.devices.traits.ThermostatMode": {"mode": "HEAT", "availableModes": ["HEAT", "COOL", "HEATCOOL", "OFF"]},
                "sdm.devices.traits.ThermostatEco": {"availableModes": ["MANUAL_ECO", "OFF"], "mode": "OFF", "heatCelsius": 16.0, "coolCelsius": 28.0},
                "sdm.devices.traits.ThermostatHvac": {"status": "HEATING"},
                "sdm.devices.traits.Settings": {"temperatureScale": "CELSIUS"},
                "sdm.devices.traits.ThermostatTemperatureSetpoint": {"heatCelsius": 21.5},
                "sdm.devices.traits.Temperature": {"ambientTemperatureCelsius": 19.8}},
     "parentRelations": [{"parent": "enterprises/proj/structures/S/rooms/R", "displayName": "Hall"}]}
CAM = {"name": "enterprises/proj/devices/CAM", "type": "sdm.devices.types.CAMERA", "traits": {}}
# 1
f = S.read(T)
check("1 · read: id, name, room", (f["id"], f["name"], f["room"]), ("DEV1", "Hallway", "Hall"))
check("1 · read: online, mode, modes", (f["online"], f["mode"], f["modes"]), (True, "HEAT", ["HEAT", "COOL", "HEATCOOL", "OFF"]))
check("1 · read: now, humidity, doing", (f["temperature"], f["humidity"], f["doing"]), (19.8, 41.0, "HEATING"))
check("1 · read: target heat, eco off, fan on", (f["heat"], f["cool"], f["eco"], f["has_eco"], f["fan"], f["has_fan"]), (21.5, None, False, True, True, True))
check("1 · a camera is not a thermostat", (S.read(CAM), S.thermostats({"devices": [T, CAM]})[0]["id"], len(S.thermostats({"devices": [T, CAM]}))), (None, "DEV1", 1))
check("1 · no custom name: the room's", S.read(dict(T, traits=dict(T["traits"], **{"sdm.devices.traits.Info": {"customName": ""}})))["name"], "Hall")
# 2
bare = S.read({"name": "enterprises/p/devices/D2", "type": "sdm.devices.types.THERMOSTAT", "traits": {}})
check("2 · nothing reported: None, not a number", (bare["temperature"], bare["humidity"], bare["heat"], bare["cool"], bare["mode"], bare["doing"], bare["online"], bare["has_fan"], bare["has_eco"], bare["name"]),
      (None, None, None, None, None, None, False, False, False, "Thermostat"))
# 3
eco = S.read(dict(T, traits=dict(T["traits"], **{"sdm.devices.traits.ThermostatEco": {"availableModes": ["MANUAL_ECO", "OFF"], "mode": "MANUAL_ECO", "heatCelsius": 16.0, "coolCelsius": 28.0}})))
check("3 · in Eco the target is Eco's own", (eco["eco"], eco["heat"], eco["cool"]), (True, 16.0, 28.0))
# 4
check("4 · mode", S.cmd_mode("COOL"), {"command": "sdm.devices.commands.ThermostatMode.SetMode", "params": {"mode": "COOL"}})
check("4 · eco on / off", (S.cmd_eco(True), S.cmd_eco(False)), ({"command": "sdm.devices.commands.ThermostatEco.SetMode", "params": {"mode": "MANUAL_ECO"}}, {"command": "sdm.devices.commands.ThermostatEco.SetMode", "params": {"mode": "OFF"}}))
check("4 · fan on for an hour / off", (S.cmd_fan(True, 3600), S.cmd_fan(False)), ({"command": "sdm.devices.commands.Fan.SetTimer", "params": {"timerMode": "ON", "duration": "3600s"}}, {"command": "sdm.devices.commands.Fan.SetTimer", "params": {"timerMode": "OFF"}}))
try: S.cmd_mode("WARM"); check("4 · a mode Google does not have is refused", False)
except ValueError: check("4 · a mode Google does not have is refused", True)
# 5
check("5 · HEAT: SetHeat", S.cmd_setpoint(f, temperature=22), {"command": "sdm.devices.commands.ThermostatTemperatureSetpoint.SetHeat", "params": {"heatCelsius": 22.0}})
c = S.read(dict(T, traits=dict(T["traits"], **{"sdm.devices.traits.ThermostatMode": {"mode": "COOL", "availableModes": ["HEAT", "COOL", "HEATCOOL", "OFF"]}})))
check("5 · COOL: SetCool", S.cmd_setpoint(c, temperature=24.5), {"command": "sdm.devices.commands.ThermostatTemperatureSetpoint.SetCool", "params": {"coolCelsius": 24.5}})
hc = S.read(dict(T, traits=dict(T["traits"], **{"sdm.devices.traits.ThermostatMode": {"mode": "HEATCOOL", "availableModes": ["HEAT", "COOL", "HEATCOOL", "OFF"]}})))
check("5 · HEATCOOL: SetRange", S.cmd_setpoint(hc, low=20, high=25), {"command": "sdm.devices.commands.ThermostatTemperatureSetpoint.SetRange", "params": {"heatCelsius": 20.0, "coolCelsius": 25.0}})
for label, kw in (("one end only", {"low": 20}), ("a single temperature", {"temperature": 22}), ("ends the wrong way round", {"low": 26, "high": 20})):
    try: S.cmd_setpoint(hc, **kw); check("5 · HEATCOOL with %s is refused" % label, False)
    except ValueError: check("5 · HEATCOOL with %s is refused" % label, True)
try: S.cmd_setpoint(f, low=20, high=25); check("5 · HEAT given a range is refused", False)
except ValueError: check("5 · HEAT given a range is refused", True)
# 6
off = S.read(dict(T, traits=dict(T["traits"], **{"sdm.devices.traits.ThermostatMode": {"mode": "OFF", "availableModes": ["HEAT", "COOL", "HEATCOOL", "OFF"]}})))
for label, facts, word in (("OFF", off, "off"), ("Eco", eco, "Eco")):
    try: S.cmd_setpoint(facts, temperature=22); check("6 · %s: refused" % label, False)
    except ValueError as e: check("6 · %s: refused, and says why (%s)" % (label, e), word in str(e), True)
# 7
check("7 · the list address", S.url_devices("32c4-proj"), "https://smartdevicemanagement.googleapis.com/v1/enterprises/32c4-proj/devices")
check("7 · the command address", S.url_command("enterprises/proj/devices/DEV1"), "https://smartdevicemanagement.googleapis.com/v1/enterprises/proj/devices/DEV1:executeCommand")
try: S.url_command("https://evil.example/x"); check("7 · a name that is not a device's is refused", False)
except ValueError: check("7 · a name that is not a device's is refused", True)
# 8
need = ["__init__.py", "manifest.json", "config_flow.py", "coordinator.py", "climate.py", "sensor.py", "sdm.py", "const.py", "strings.json", "translations/en.json", "PROOS_BUILD.md"]
check("8 · the driver's files are there", [n for n in need if not os.path.exists(os.path.join(DRV, n))], [])
bad = []
for n in need:
    p = os.path.join(DRV, n)
    if not os.path.exists(p): continue
    t = open(p, encoding="utf-8").read()
    try:
        if n.endswith(".py"): ast.parse(t)
        if n.endswith(".json"): json.loads(t)
    except Exception as e: bad.append((n, str(e)[:60]))
check("8 · …and read as Python / JSON", bad, [])
m = json.load(open(os.path.join(DRV, "manifest.json"))) if os.path.exists(os.path.join(DRV, "manifest.json")) else {}
check("8 · its own name and domain, a config flow, no outside modules, a ProOS version", (m.get("domain"), m.get("name"), m.get("config_flow"), m.get("requirements"), "+proos" in str(m.get("version"))), ("proos_nest", "ProOS Nest", True, [], True))
words = json.dumps(json.load(open(os.path.join(DRV, "strings.json")))) if os.path.exists(os.path.join(DRV, "strings.json")) else "Home Assistant"
check("8 · what a person reads names ProOS and Google only", any(w in words for w in ("Home Assistant", "HASS", "Cloud project", "Pub/Sub")), False)
check("8 · strings and the English copy are the same", json.load(open(os.path.join(DRV, "strings.json"))) == json.load(open(os.path.join(DRV, "translations", "en.json"))) if not bad and words != "Home Assistant" else False, True)
z = open(os.path.join(CORE, "zipfiles.txt")).read().split("\n")
check("8 · every file rides in the zip", [n for n in need if "drivers/proos_nest/" + n not in z], [])
src = "".join(open(os.path.join(DRV, n), encoding="utf-8").read() for n in ("__init__.py", "coordinator.py", "climate.py") if os.path.exists(os.path.join(DRV, n)))
check("8 · the driver reads its pass from the file Core writes, and holds no Google secret", (".storage" in src and "proos_nest.token" in src, "client_secret" in src, "refresh_token" in src), (True, False, False))
print("\n%d checks passed, %d failed" % (PASS, len(FAIL))); sys.exit(1 if FAIL else 0)

"""A WATTBOX CAN BE GIVEN A NEW ADDRESS — register 1617 (30 Nov 2026).
Run: python3 tests/a_wattbox_can_be_given_a_new_address_bench.py

Dave 30 Nov 2026 16:05: "Says wattbox is currently integration cant connect id could be that the IP address has changed but the
integration has no where it shows what IP its connected to or looking for and allow me to change it"; 16:26: "I have always found it
annoying that in all the integrations a lot even get setup with an IP address but if you go into the device settings there is no
where you can check it and update if required".
READ: ProOS's own WattBox driver had no way to change the address of a WattBox already set up — only remove and add again (which
loses its outlets' names, rooms and recovery bindings). It now has the platform's own "reconfigure" step.

DRIVEN — the driver's own config_flow.py, loaded by file against a stand-in platform (this machine has none), with a stand-in
WattBox behind async_connect:
 1. asked with nothing typed, it shows a form that starts from the STORED address — and never shows the stored password
 2. a new address where the SAME WattBox answers: the address is saved, the login and everything else kept, and it reloads
 3. an address where nothing answers: nothing is saved; the form comes back saying it could not connect, with the reason
 4. an address where a DIFFERENT WattBox answers: nothing is saved; it says so
 5. the words for the step, the refusal and the success are in the driver's strings (both files)
"""
import asyncio, importlib, importlib.util, json, os, sys, types
sys.dont_write_bytecode = True      # the driver's folder is what Core ships — leave nothing in it

HERE = os.path.dirname(os.path.abspath(__file__))
DRV = os.path.join(HERE, "..", "drivers", "wattbox")
PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1; print("PASS  " + name)
    else:
        FAIL.append(name); print("FAIL  " + name + "  wanted %r got %r" % (want, got))


# ── a stand-in platform: only what the flow touches ──
class _AnyMeta(type):
    def __getattr__(cls, n):
        if n.startswith("__"): raise AttributeError(n)
        return n


class _Any(metaclass=_AnyMeta):
    def __init__(self, *a, **k): self.a, self.k = a, k
    def __call__(self, *a, **k): return _Any(*a, **k)
    def __getattr__(self, n): return _Any()


class _Mod(types.ModuleType):
    def __getattr__(self, n):
        if n.startswith("__"): raise AttributeError(n)
        if n.startswith("CONF_"): return n[5:].lower()
        return _Any
for _n in ["homeassistant", "homeassistant.components", "homeassistant.components.binary_sensor", "homeassistant.components.sensor",
           "homeassistant.const", "homeassistant.helpers", "homeassistant.helpers.selector", "homeassistant.helpers.importlib"]:
    sys.modules[_n] = _Mod(_n)
_core = _Mod("homeassistant.core"); _core.callback = lambda f: f; _core.HomeAssistant = object; sys.modules["homeassistant.core"] = _core
_exc = _Mod("homeassistant.exceptions"); _exc.HomeAssistantError = type("HomeAssistantError", (Exception,), {}); sys.modules["homeassistant.exceptions"] = _exc


class _Key:
    def __init__(self, key, default=None, description=None, required=False): self.schema, self.default, self.required = key, default, required
    def __hash__(self): return hash(self.schema)
    def __eq__(self, o): return getattr(o, "schema", o) == self.schema
_vol = types.ModuleType("voluptuous")
_vol.Schema = lambda d: types.SimpleNamespace(schema=d, extend=lambda e: None)
_vol.Required = lambda k, default=None, description=None: _Key(k, default, description, True)
_vol.Optional = lambda k, default=None, description=None: _Key(k, default, description, False)
sys.modules["voluptuous"] = _vol


class _Flow:
    def __init_subclass__(cls, domain=None, **k): super().__init_subclass__(**k)
    hass = None
    def async_show_form(self, **k): return {"type": "form", **k}
    def async_abort(self, reason): return {"type": "abort", "reason": reason}
    def _get_reconfigure_entry(self): return self._entry
    def async_update_reload_and_abort(self, entry, data=None, **k):
        entry.data = data; entry.reloaded = True; return {"type": "abort", "reason": "reconfigure_successful"}
_ce = _Mod("homeassistant.config_entries"); _ce.ConfigFlow = _Flow; _ce.OptionsFlow = object; _ce.ConfigEntry = object; _ce.ConfigFlowResult = dict
sys.modules["homeassistant.config_entries"] = _ce
sys.modules["homeassistant"].config_entries = _ce; sys.modules["homeassistant"].exceptions = _exc
sys.modules["homeassistant.helpers"].selector = sys.modules["homeassistant.helpers.selector"]

_pkg = types.ModuleType("wbdrv"); _pkg.__path__ = [DRV]; sys.modules["wbdrv"] = _pkg       # the package, WITHOUT running its __init__
cf = importlib.import_module("wbdrv.config_flow")
api = importlib.import_module("wbdrv.api")

# ── a stand-in WattBox behind the driver's own connect ──
BOXES = {"192.168.8.28": "SER-A", "192.168.8.60": "SER-A", "192.168.8.99": "SER-OTHER"}
SEEN = []


async def _connect(hass, host, port, username, password, transport=None):
    SEEN.append((host, port, username, password, transport))
    if host not in BOXES: raise api.WattBoxError("cannot connect to %s:%s: no answer" % (host, port))
    b = types.SimpleNamespace(serial_number=BOXES[host], supports_outlet_metering=False)
    async def _close(): pass
    b.async_close = _close
    return b
cf.async_connect = _connect


def entry():
    return types.SimpleNamespace(unique_id="SER-A", options={"skip_regexp": "Router"}, reloaded=False,
        data={"host": "192.168.8.28", "port": 23, "connection_type": "telnet", "username": "wattbox", "password": "s3cret-kept", "name": "WattBox", "outlet_metering_supported": False})


def run(e, user_input=None):
    f = cf.ConfigFlow(); f._entry = e
    return asyncio.run(f.async_step_reconfigure(user_input))

# 1
e = entry(); r = run(e)
keys = {k.schema: k for k in r["data_schema"].schema}
check("1 · asked with nothing typed, it shows the step's form", (r["type"], r["step_id"]), ("form", "reconfigure"))
check("1 · the form starts from the STORED address", keys["host"].default, "192.168.8.28")
check("1 · …and the stored way of speaking to it", keys["connection_type"].default, "telnet")
check("1 · the stored password is never put in the form", (keys["password"].default, "s3cret-kept" in repr(r)), (None, False))
# 2
e = entry(); SEEN.clear(); r = run(e, {"host": "192.168.8.60", "connection_type": "telnet", "username": "wattbox"})
check("2 · a new address where the same WattBox answers: saved, and the entry reloads", (r, e.data["host"], e.reloaded), ({"type": "abort", "reason": "reconfigure_successful"}, "192.168.8.60", True))
check("2 · it was asked AT the new address with the stored login (a blank password keeps the stored one)", SEEN[-1], ("192.168.8.60", 23, "wattbox", "s3cret-kept", "telnet"))
check("2 · the login, the name and the port are kept", (e.data["password"], e.data["name"], e.data["port"], e.data["username"]), ("s3cret-kept", "WattBox", 23, "wattbox"))
check("2 · its options (the outlets to skip) are not touched", e.options, {"skip_regexp": "Router"})
e = entry(); r = run(e, {"host": " 192.168.8.60 ", "connection_type": "telnet", "username": "wattbox", "password": "new-one"})
check("2 · a typed password is taken, and spaces round an address are dropped", (e.data["password"], e.data["host"]), ("new-one", "192.168.8.60"))
# 3
e = entry(); r = run(e, {"host": "192.168.8.77", "connection_type": "telnet", "username": "wattbox"})
check("3 · nothing answers: nothing saved", (e.data["host"], e.reloaded), ("192.168.8.28", False))
check("3 · …the form comes back saying it could not connect, with the reason", (r["type"], r["errors"], "no answer" in r["description_placeholders"].get("error_detail", "")), ("form", {"base": "cannot_connect"}, True))
check("3 · …and still holding what was typed", {k.schema: k for k in r["data_schema"].schema}["host"].default, "192.168.8.77")
# 4
e = entry(); r = run(e, {"host": "192.168.8.99", "connection_type": "telnet", "username": "wattbox"})
check("4 · a DIFFERENT WattBox answers: nothing saved, and it says so", (e.data["host"], e.reloaded, r["type"], r["errors"]), ("192.168.8.28", False, "form", {"base": "wrong_device"}))
# 5
for fn in ("strings.json", os.path.join("translations", "en.json")):
    c = json.load(open(os.path.join(DRV, fn), encoding="utf-8"))["config"]
    st = c["step"].get("reconfigure") or {}
    check("5 · %s: the step has its title, its words and its four fields" % fn, (bool(st.get("title")), bool(st.get("description")), sorted((st.get("data") or {}))), (True, True, ["connection_type", "host", "password", "username"]))
    check("5 · %s: the refusal and the success have words" % fn, (bool(c["error"].get("wrong_device")), bool(c["abort"].get("reconfigure_successful"))), (True, True))
check("the driver's build number moved (proos.5), so Core installs it", json.load(open(os.path.join(DRV, "manifest.json")))["version"], "1.3.0+proos.5")

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

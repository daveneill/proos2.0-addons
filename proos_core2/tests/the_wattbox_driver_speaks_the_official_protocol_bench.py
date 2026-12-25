"""THE WATTBOX DRIVER SPEAKS THE OFFICIAL PROTOCOL — registers 1186 → 1188 (3 Nov 2026).
Re-made 4 Nov 2026: the original bench (15) was lost with the cloud working copy; this one drives the same driver.
Run: python3 tests/the_wattbox_driver_speaks_the_official_protocol_bench.py

Dave's WB-250I (firmware 2.7.0.4) answered ?PowerStatus with #Error and the driver never connected (1186); the outlet
commands carried a ",0" delay the document allows on RESET only (1187); a 250 showed made-up power (1188). Snap One's
WattBox Integration Protocol v2.4 is the reference.

DRIVEN — the driver's own client (core/drivers/wattbox/api, loaded by file) over a REAL telnet connection to a stand-in
WattBox 250 that answers exactly as the document says (login prompts, key=value replies, #Error for what a 250 lacks):
 1. it logs in and reads the unit: model, firmware, two outlets by their braced names
 2. a 250 that answers ?PowerStatus with #Error still connects (1186) — and is recorded as not reporting power (1188)
 3. outlet commands go out as the document spells them: !OutletSet=2,OFF / ON / RESET — no delay field (1187)
 4. the outlet's state follows the command
 5. a WattBox that DOES report power is read (current, power, voltage), so nothing was switched off for everyone
"""
import asyncio
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
API = os.path.join(HERE, "..", "drivers", "wattbox", "api")
_spec = importlib.util.spec_from_file_location("wbapi", os.path.join(API, "__init__.py"), submodule_search_locations=[API])
wbapi = importlib.util.module_from_spec(_spec)
sys.modules["wbapi"] = wbapi
_spec.loader.exec_module(wbapi)
ip = importlib.import_module("wbapi.ip")

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


class FakeWattBox:
    """A WattBox on the Integration Protocol v2.4: Username:/Password: prompts, then one line in, one line out."""

    def __init__(self, model="WB-250", power=None):
        self.model, self.power, self.heard = model, power, []
        self.status = ["1", "1"]

    async def handle(self, r, w):
        w.write(b"Please Login to Continue\r\nUsername: "); await w.drain()
        await r.readline()
        w.write(b"Password: "); await w.drain()
        await r.readline()
        w.write(b"Successfully Logged In!\r\n"); await w.drain()
        while True:
            line = await r.readline()
            if not line:
                break
            cmd = line.decode().strip()
            self.heard.append(cmd)
            replies = {"?Model": "?Model=" + self.model, "?Firmware": "?Firmware=2.7.0.4", "?Hostname": "?Hostname=WattBox",
                       "?ServiceTag": "?ServiceTag=ST1250", "?OutletCount": "?OutletCount=2", "?UPSConnection": "?UPSConnection=0",
                       "?AutoReboot": "?AutoReboot=0", "?OutletName": "?OutletName={Family Room TV},{Router}",
                       "?OutletStatus": "?OutletStatus=" + ",".join(self.status), "?UPSStatus": "#Error"}
            if cmd == "?PowerStatus":
                out = ("?PowerStatus=" + self.power) if self.power else "#Error"
            elif cmd.startswith("!OutletSet="):
                n, _, act = cmd.split("=", 1)[1].partition(",")
                ok = act in ("ON", "OFF", "RESET", "TOGGLE") and n.isdigit()
                if ok:
                    self.status[int(n) - 1] = "0" if act == "OFF" else "1"
                out = "OK" if ok else "#Error"
            elif cmd == "!Exit":
                break
            else:
                out = replies.get(cmd, "#Error")
            w.write((out + "\n").encode()); await w.drain()
        w.close()


async def run(fake, act=None):
    srv = await asyncio.start_server(fake.handle, "127.0.0.1", 0)
    port = srv.sockets[0].getsockname()[1]
    box = ip.IpWattBox("127.0.0.1", "wattbox", "wattbox", port=port, transport="telnet", timeout=3, connect_timeout=3)
    try:
        await box.async_get_initial()
        await box.async_update()
        if act:
            await act(box)
        return box
    finally:
        await box.async_close()
        srv.close()


async def main():
    f = FakeWattBox()
    Cmd = wbapi.Commands

    async def act(box):
        await box.async_send_command(2, Cmd.OFF)
        global OFF_STATE
        OFF_STATE = box.outlets[2].status
        await box.async_send_command(2, Cmd.ON)
        await box.async_send_command(2, Cmd.RESET)
    try:
        box = await run(f, act)
        err = None
    except Exception as e:  # noqa: BLE001
        box, err = None, repr(e)
    check("1 · it logs in and reads the unit (model, firmware, two outlets by name)",
          (err, box and box.firmware_version, box and sorted((i, o.name) for i, o in box.outlets.items())),
          (None, "2.7.0.4", [(1, "Family Room TV"), (2, "Router")]))
    check("2 · a 250 answering ?PowerStatus with #Error still connects (1186)", err is None and "?PowerStatus" in f.heard)
    check("  …and is recorded as not reporting power (1188)", bool(box) and box.supports_power_status is False)
    sets = [c for c in f.heard if c.startswith("!OutletSet")]
    check("3 · outlet commands as the document spells them — no delay field (1187)", sets,
          ["!OutletSet=2,OFF", "!OutletSet=2,ON", "!OutletSet=2,RESET"])
    check("4 · the outlet's state follows the command (off after OFF, on after ON)",
          (globals().get("OFF_STATE"), bool(box) and box.outlets[2].status), (False, True))
    g = FakeWattBox(model="WB-800VPS-IPVM-18", power="4.10,480.5,121.3,0")
    try:
        box2 = await run(g)
        err2 = None
    except Exception as e:  # noqa: BLE001
        box2, err2 = None, repr(e)
    check("5 · a WattBox that reports power is read (current, power, voltage) — nothing switched off for everyone",
          (err2, box2 and box2.supports_power_status, box2 and (box2.current_value, box2.power_value, box2.voltage_value)),
          (None, True, (4.1, 480.5, 121.3)))

asyncio.run(main())
print("\n%d checks passed, %d failed" % (PASS, len(FAIL)) + ("  " + repr(FAIL) if FAIL else ""))
sys.exit(1 if FAIL else 0)

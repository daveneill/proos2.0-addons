"""THE BOX IS KNOWN BY ITS MAC — register 943.
Run: python3 tests/the_box_is_known_by_its_mac_bench.py

Dave, 18 Oct 2026, after the G-Flip's firmware was read holding "Default string" in every serial field: "okay go with
the MAC for now so we can get this done". A PC is known by the factory MAC of its built-in network port (the lowest,
when it has two), so the servicing page works the Developer login out from the address UniFi or the router shows.

DRIVEN: the real provision._hardware_id against a stand-in Supervisor reporting the G-Flip's interfaces as read on
18 Oct; then the real owner_password() against the servicing page's own derive(), run in node.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
_DATA = tempfile.mkdtemp(prefix="proos_mac_")
os.environ["PROOS_DATA_DIR"] = _DATA
os.environ["PROOS_OWNER_SECRET"] = "bench-only-servicing-secret"
from proos import provision as P                                  # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


GFLIP = {"data": {"interfaces": [
    {"interface": "eno1", "type": "ethernet", "mac": "C8:FF:BF:0D:C9:00"},
    {"interface": "wlp4s0", "type": "wireless", "mac": "00:72:EE:47:10:FD"},
    {"interface": "enp3s0", "type": "ethernet", "mac": "C8:FF:BF:0D:C9:01"},
    {"interface": "veth9", "type": "ethernet", "mac": "f2:08:2a:bc:7c:1a"}]}}
calls = []
P._sup = lambda m, p, payload=None: (calls.append(p) or GFLIP)
_real_open = open


def no_cpu_serial(path, *a, **k):          # a PC: cpuinfo has no Serial line
    if path == "/proc/cpuinfo":
        import io
        return io.StringIO("processor\t: 0\nmodel name\t: AMD Ryzen\n")
    return _real_open(path, *a, **k)


import builtins                                                     # noqa: E402
builtins.open = no_cpu_serial
try:
    hw = P._hardware_id()
    check("a PC is known by its built-in network port's factory MAC — the lower of two, never the Wi-Fi, never a "
          "virtual adapter — got %r" % hw, hw == "mac:c8ffbf0dc900")
    check("  …kept once read", _real_open(P.HWID_PATH).read().strip() == "mac:c8ffbf0dc900")
    GFLIP["data"]["interfaces"].insert(0, {"interface": "usb0", "type": "ethernet", "mac": "00:11:22:33:44:55"})
    check("  …so an adapter plugged in later never moves it", P._hardware_id() == "mac:c8ffbf0dc900")

    os.remove(P.HWID_PATH)
    P._sup = lambda m, p, payload=None: (_ for _ in ()).throw(RuntimeError("supervisor starting"))
    import time
    slept = []
    time.sleep = lambda s: slept.append(s)
    hw2 = P._hardware_id()
    check("the Supervisor never answering → asked three times, then a random id, kept (the password must not move)",
          hw2.startswith("rnd:") and len(slept) == 2 and _real_open(P.HWID_PATH).read().strip() == hw2)
finally:
    builtins.open = _real_open

check("addresses written any way are one address", P._norm_mac("c8-ff-bf-0d-c9-00") == P._norm_mac("C8FFBF0DC900") == "c8ffbf0dc900")
check("  …and nothing that is not a factory address counts",
      [P._norm_mac(x) for x in ("", "00:00:00:00:00:00", "ff:ff:ff:ff:ff:ff", "f2:08:2a:bc:7c:1a", "01:00:5e:00:00:01", "c8ff")]
      == [""] * 6)

# the servicing page, run as it runs in a browser
page = os.path.join(HERE, "..", "..", "tools", "proos-servicing.html")
H = _real_open(page, encoding="utf-8").read()
js = re.search(r"<script>(.*)</script>", H, re.S).group(1).split("['secret','hwid']")[0]
js = js.replace("const $ = id => document.getElementById(id);", "")
if shutil.which("node"):
    def page_says(typed):
        out = subprocess.run(["node", "-e", js + "\nconsole.log(derive(%r, normHwid(%r)))" % (os.environ["PROOS_OWNER_SECRET"], typed)],
                             capture_output=True, text=True)
        return out.stdout.strip()
    _real_open(P.HWID_PATH, "w").write("mac:c8ffbf0dc900")
    box = P.owner_password()
    check("the servicing page, given the MAC as UniFi shows it, works out the box's own Developer password",
          page_says("C8:FF:BF:0D:C9:00") == box and box.startswith("Px-"))
    check("  …however the MAC is typed", page_says("c8-ff-bf-0d-c9-00") == page_says("c8ffbf0dc900") == box)
    _real_open(P.HWID_PATH, "w").write("cpu:1ea2e31e05b2fa0e")
    check("  …and a Raspberry Pi's serial still works as before", page_says("1ea2e31e05b2fa0e") == P.owner_password())
else:
    check("node is needed to run the servicing page", False)

print("\n%d checks passed, %d failed%s" % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

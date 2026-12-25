"""EVERY NETWORK PORT CAN BE SET — AND PUT BACK (register 969z, 21 Oct 2026).
Run: python3 tests/every_port_can_be_set_and_put_back_bench.py

Dave, 16:05: "There is no way to ever modify these settings if needed to change to static or change DNS addresses like
most boxes and the Gflip has 2 x LAN connections". 16:07: one image for every device — show the ports the unit has.
DRIVEN: proos.boxnet (the ports, the change, the way back) and proos.netchange (Keep, put back, a restart in between)
with a fake Supervisor.
"""
import os
import sys
import tempfile
import time

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_net_")
from proos import boxnet, netchange                                 # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


def itf(name, kind="ethernet", primary=False, method="auto", addr=None, gw=None, dns=None, enabled=True, connected=True):
    return {"interface": name, "type": kind, "primary": primary, "enabled": enabled, "connected": connected,
            "ipv4": {"method": method, "address": addr or [], "gateway": gw, "nameservers": dns or []}}


GFLIP = {"interfaces": [itf("end1"), itf("end0", primary=True, addr=["192.168.8.120/24"], gw="192.168.8.1",
                                          dns=["192.168.8.1"]), itf("wlan0", "wireless", enabled=False, connected=False)],
         "host_internet": True}
ONE = {"interfaces": [itf("eth0", primary=True, addr=["10.0.0.5/24"], gw="10.0.0.1")]}

s = boxnet.summarise(GFLIP)
check("the G-Flip: every port it reports, named LAN 1 and LAN 2 in the order the box names them, Wi-Fi as Wi-Fi",
      [(i["name"], i["label"]) for i in s["interfaces"]], [("end0", "LAN 1"), ("end1", "LAN 2"), ("wlan0", "Wi-Fi")])
check("  ...with each port's own mode, mask and state", (s["interfaces"][0]["method"], s["interfaces"][0]["prefix"],
      s["interfaces"][2]["enabled"]), ("auto", 24, False))
check("a box with one wired port shows one, called LAN (no image per device)",
      [i["label"] for i in boxnet.summarise(ONE)["interfaces"]], ["LAN"])

ub = boxnet.update_body
check("Static: address, mask, gateway and DNS become the platform's own settings",
      ub({"method": "static", "address": "192.168.8.50", "prefix": 24, "gateway": "192.168.8.1", "dns": ["1.1.1.1", "8.8.8.8"]}),
      {"enabled": True, "ipv4": {"method": "static", "nameservers": ["1.1.1.1", "8.8.8.8"],
                                 "address": ["192.168.8.50/24"], "gateway": "192.168.8.1"}})
check("Automatic with its own DNS (the router's address, the installer's DNS)",
      ub({"method": "auto", "dns": ["9.9.9.9"]}), {"enabled": True, "ipv4": {"method": "auto", "nameservers": ["9.9.9.9"]}})
check("Off switches the port off", ub({"method": "disabled"}), {"enabled": False})


def refused(form, words):
    try:
        ub(form)
        return False
    except ValueError as e:
        return words in str(e)


check("a gateway on another network is refused, said",
      refused({"method": "static", "address": "192.168.8.50", "prefix": 24, "gateway": "192.168.9.1", "dns": ["1.1.1.1"]},
              "not on the same network"))
check("the network's own address is refused", refused({"method": "static", "address": "192.168.8.0", "prefix": 24,
                                                        "gateway": "192.168.8.1", "dns": ["1.1.1.1"]}, "network's own address"))
check("a static address with no DNS is refused, with the reason", refused({"method": "static", "address": "192.168.8.50",
      "prefix": 24, "gateway": "192.168.8.1"}, "at least one DNS"))
check("a DNS that is not an address is refused", refused({"method": "auto", "dns": ["dns.google"]}, "not a DNS server"))
check("put back: a port's settings exactly as the box stated them", boxnet.restore_body(GFLIP["interfaces"][1]),
      {"enabled": True, "ipv4": {"method": "auto", "nameservers": ["192.168.8.1"]}})


class Sup:
    def __init__(self):
        self.posts = []

    def __call__(self, method, path, body=None, timeout=None):
        if method == "GET" and path == "/network/info":
            return GFLIP
        self.posts.append((path, body))
        return {}


J = []
journal = lambda k, d: J.append(k)
netchange.KEEP_S = 0.4
sup = Sup()
out = netchange.apply(sup, "end1", {"method": "static", "address": "192.168.8.60", "prefix": 24, "gateway": "192.168.8.1",
                                    "dns": ["192.168.8.1"]}, journal)
check("a change goes through the box's own network control for that port",
      sup.posts[-1][0], "/network/interface/end1/update")
check("  ...and waits for Keep These Settings (the box says which port and for how long)",
      (out["label"], netchange.pending()["interface"]), ("LAN 2", "end1"))
try:
    netchange.apply(sup, "end0", {"method": "auto"}, journal)
    second = "allowed"
except ValueError as e:
    second = str(e)
check("a second change while one is waiting is refused, said", "waiting for Keep" in second)
time.sleep(0.8)
check("not kept in time: the box puts the port back exactly as it was, by itself, and journals it",
      (sup.posts[-1], netchange.pending(), "network_put_back" in J),
      (("/network/interface/end1/update", {"enabled": True, "ipv4": {"method": "auto", "nameservers": []}}), None, True))

netchange.KEEP_S = 30
n = len(sup.posts)
netchange.apply(sup, "end1", {"method": "auto", "dns": ["1.1.1.1"]}, journal)
check("Keep These Settings: kept, nothing is put back", (netchange.keep(journal)["kept"], netchange.pending()), (True, None))
time.sleep(0.2)
check("  ...and the box sends nothing more", len(sup.posts), n + 1)

netchange.apply(sup, "end1", {"method": "disabled"}, journal)
check("Put Back Now: the old settings straight away", (netchange.put_back(sup, journal)["put_back"], sup.posts[-1][1]["enabled"]),
      (True, True))

# a restart in between: the waiting change is in Core's store and is put back on time
netchange.KEEP_S = 0.3
netchange.apply(sup, "end1", {"method": "auto", "dns": ["1.1.1.1"]}, journal)
netchange._timer["t"].cancel()                    # Core stops before the clock runs out
netchange._timer["t"] = None
netchange.arm(sup, journal)                       # Core starts again
time.sleep(0.7)
check("Core restarted while a change was waiting: it is still put back on time", netchange.pending(), None)

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

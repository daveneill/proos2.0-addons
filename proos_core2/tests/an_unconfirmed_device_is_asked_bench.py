"""A device whose own readings disagree is UNCONFIRMED and asked about — plan A3 (3 Oct 2026).
Run: python3 tests/an_unconfirmed_device_is_asked_bench.py

T3 on Dave's box: the Family Room Apple TV asleep, then its power pulled. The integration
read "off", the UniFi tracker held "home", its switch port read NO LINK — and device watch
said OK for twelve minutes. Dave's ruling (L-18): no single source is trusted; the device's
own history decides, and when the readings disagree the person is asked.

BEHAVIOUR, driven:
 1. a device seen "off" WITH a link, now "off" with NO link, is unconfirmed — not ok, not fault
 2. …and says what disagrees: the state, since when, and when it last had a link in that state
 3. a device never seen with a link in that state (a panel that sleeps its port) is not asked
 4. "It's Fine" records it for that device and state — never asked again
 5. the link coming back clears it on its own
 6. the same arithmetic for any kind of device: nothing reads a brand or a class
 7. a watcher with no history path writes no shared file
"""
import os
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))

from proos.watcher import Watcher                                 # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


ATV, ATVW = "remote.family_room_apple_tv", "device_tracker.fr_atv"
TV, TVW = "media_player.living_room_tv", "device_tracker.lr_tv"


class Client:
    def __init__(self):
        self.states = {}

    def snapshot(self, eids):
        return {e: {"state": self.states[e]} for e in eids if e in self.states}


c = Client()
t = {"now": 3_000_000.0}
PORT = {ATV: {"gear": "USW-24-G2", "port": 7, "gear_online": True, "link": True},
        TV: {"gear": "USW-48", "port": 39, "gear_online": True, "link": False}}
ws = [{"name": "Family Room Apple TV", "kind": "media", "entity": ATV, "healthy_when": "available",
       "ignore_states": [], "fault_after": 30, "power_aware": True, "platform": "apple_tv",
       "reach": {"sensor": ATVW}, "guidance": "g", "guidance_wedged": "gw"},
      {"name": "Living Room TV", "kind": "display", "entity": TV, "healthy_when": "available",
       "ignore_states": [], "fault_after": 45, "power_aware": True, "platform": "samsungtv",
       "reach": {"sensor": TVW}, "guidance": "g", "guidance_wedged": "gw"}]
w = Watcher(c, watches=ws, now=lambda: t["now"])
w.gear_down_fn = lambda: []
w.port_fn = lambda ent: dict(PORT.get(ent) or {})


def item(name):
    return [i for i in w.report()["items"] if i["name"] == name][0]


def run(secs=60, step=10):
    end = t["now"] + secs
    w.tick()
    while t["now"] < end:
        t["now"] += step
        w.tick()


# asleep the ordinary way: off, still on the network, port live; the panel asleep with its port dark
c.states.update({ATV: "off", ATVW: "home", TV: "off", TVW: "not_home"})
run()
check("asleep with a live port: OK", item("Family Room Apple TV")["status"], "ok")
check("3 · a panel never seen with a link while off is not asked about",
      item("Living Room TV")["verdict"], "ok")

# the plug is pulled: still "off", tracker held "home", the port dark
PORT[ATV]["link"] = False
run(20)
a = item("Family Room Apple TV")
check("1 · now unconfirmed — not ok", a["verdict"], "unconfirmed")
check("1 · …and not faulted (amber)", a["status"], "amber")
uc = a.get("unconfirmed") or {}
check("2 · it says the state it reports", uc.get("state"), "off")
check("2 · …since when the port has been dark, and when it last had a link in that state",
      bool(uc.get("since")) and bool(uc.get("last_up")) and uc["last_up"] < uc["since"])

# 4 · the person says it's fine
got = w.confirm_answer(ATV, "normal")
check("4 · It's Fine is recorded for this device and this state", got, {"recorded": "normal", "state": "off"})
run(20)
check("4 · …and it is not asked again", item("Family Room Apple TV")["verdict"], "ok")

# 5 · a second device, link returns on its own
w2 = Watcher(c, watches=ws, now=lambda: t["now"])
w2.gear_down_fn = lambda: []
P2 = {ATV: {"gear": "USW-24-G2", "port": 7, "gear_online": True, "link": True}}
w2.port_fn = lambda ent: dict(P2.get(ent) or {})
w2.tick(); t["now"] += 10; w2.tick()
P2[ATV]["link"] = False
t["now"] += 10; w2.tick()
v1 = [i for i in w2.report()["items"] if i["entity"] == ATV][0]["verdict"]
P2[ATV]["link"] = True
t["now"] += 10; w2.tick()
v2 = [i for i in w2.report()["items"] if i["entity"] == ATV][0]["verdict"]
check("5 · the link coming back clears it on its own", (v1, v2), ("unconfirmed", "ok"))

# 6 · nothing reads a brand or a class: the disagreement check is arithmetic on readings
src = open(os.path.join(HERE, "..", "proos", "watcher.py"), encoding="utf-8").read()
body = src.split("def _port_disagrees", 1)[1].split("\n    def ", 1)[0]
check("6 · the check names no platform, kind or brand (source)",
      any(x in body for x in ("platform", "\"kind\"", "apple", "samsung", "OFFNET")), False)

# 7 · no history path, no shared file
check("7 · a watcher built without a path keeps its history in memory", w.port_history_path, None)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

"""The daily sweep lets a TV in standby rest — run: python3 tests/the_sweep_lets_a_resting_tv_rest_bench.py

Register 1087. Dave's ruling, 9 Aug 2026 (register, Core 1.0.382): "normal TVs — WoL/MAC is used to turn them on, the
network is off in standby." Restated 30 Oct 12:27 after the sweep raised "Living Room TV — the network has not seen it
since 2:43 am yesterday … more than a day" for a TV reporting off: "a TV does not stay on the network when in standby as
it uses its MAC address to turn it on then once its on it uses its IP address". The live watch has followed the ruling
since August (watcher.OFFNET_WHEN_OFF); sweep.check_devices never consulted it.

DRIVEN: sweep.check_devices with a stand-in reader — the live watch's item for each device (kind, state, status, witness)
and the router's tracker, two days gone. Fails on 1.0.1212: the resting TV is a problem card.
"""
import os
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_sweep_rest_")
from proos import sweep as SW   # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  %s\n        wanted %r\n        got    %r" % (name, want, got))


NOW = time.mktime((2026, 10, 30, 12, 21, 0, 0, 0, -1))
GONE = SW._iso(NOW - 2 * 86400)
TV, ATV = "media_player.living_room_tv", "media_player.living_room_apple_tv"
TRK, ATRK = "device_tracker.samsung_tv_living_room", "device_tracker.living_room_apple_tv"


class R:
    def __init__(self, tv_state="off", tv_status="ok", tv_kind="display", atv_state="idle"):
        self.items = [
            {"entity": TV, "name": "Living Room TV", "kind": tv_kind, "state": tv_state, "status": tv_status,
             "witness_sensor": TRK},
            {"entity": ATV, "name": "Living Room Apple TV", "kind": "source", "state": atv_state, "status": "ok",
             "witness_sensor": ATRK}]
        self.st = {TRK: {"state": "not_home", "last_changed": GONE}, ATRK: {"state": "not_home", "last_changed": GONE},
                   TV: {"state": tv_state}, ATV: {"state": atv_state}}

    def watchers(self):
        return {"items": self.items}

    def states(self):
        return self.st


MEMBERS = [("Living Room", "living_room", TV, "display"), ("Living Room", "living_room", ATV, "source")]


def run(r):
    out = SW.check_devices(r, NOW, MEMBERS, {}, NOW - SW.PERIOD_S)
    return {i["subject"].split(" (")[0]: i for i in out}


# 1. the case on Dave's box: TV reports off, gone from the network two days
o = run(R())
tv = o["Living Room TV"]
check("a TV reporting off and off the network for two days is confirmed resting, not a problem", tv["answer"], "confirmed")
check("…raises no card", bool(tv.get("card")), False)
check("…and says why, in the ruling's own terms", "woken by its MAC address" in tv["words"] and "reports off" in tv["words"], True)
check("standby counts the same as off", run(R(tv_state="standby"))["Living Room TV"]["answer"], "confirmed")

# 2. what the ruling does NOT cover stays a problem
check("a TV that says it is ON but the network can't see it for two days → problem",
      run(R(tv_state="on"))["Living Room TV"]["answer"], "problem")
check("a TV giving no reading (unavailable) gone two days → problem",
      run(R(tv_state="unavailable"))["Living Room TV"]["answer"], "problem")
check("a TV the live watch holds as a fault is not let off here (it is referenced as on Health)",
      run(R(tv_status="fault"))["Living Room TV"]["answer"], "problem")
check("an always-on box (the Apple TV) gone two days → problem — the ruling is for displays",
      o["Living Room Apple TV"]["answer"], "problem")
check("a device whose kind is not display, reporting off, gone two days → problem",
      run(R(tv_kind="audio"))["Living Room TV"]["answer"], "problem")

# 3. WIRING (source check, named as such): the sweep uses the live watch's own rule, not a copy
src = open(os.path.join(HERE, "..", "proos", "sweep.py"), encoding="utf-8").read()
check("wiring: the sweep reads watcher.OFFNET_WHEN_OFF", "from .watcher import OFFNET_WHEN_OFF" in src, True)

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

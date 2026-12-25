"""
Awareness-exclude toggle bench — run: python3 tests/awareness_exclude_bench.py

Dave, 9 Aug 2026: "We probably need a toggle, maybe in the room devices, where
we can exclude them from the awareness checks." The third layer of the model:
CLASS facts decide what's typical for a device type; the INSTALLER decides the
one-offs no class rule can know (a lamp that lives on a wall switch, seasonal
gear); the WITNESS decides everything else.

RULES PINNED
------------
1. THIRD AXIS, same store as the other two: set_devices accepts
   awareness_exclude alongside excluded / power_exclude; discover() serves it.
2. THE WATCHER HONOURS IT: an excluded device is not evaluated and cannot
   fault, however dead it looks.
3. HONESTY — never silently absent: an excluded device LEAVES items (so the
   watched/two-signal counts are truthful) and appears in excluded_items,
   with a count, so every surface can say "excluded by installer".
4. REVERSIBLE: clearing the toggle puts the device straight back under watch.
5. FAIL OPEN: an unreadable store excludes nothing.
"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
_TMP = tempfile.mkdtemp(prefix="proos_excl_")
os.environ["PROOS_DATA_DIR"] = _TMP

from proos import roomdevices                                   # noqa: E402
from proos.watcher import Watcher, OK, FAULT                    # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


# ── 1 · the third axis stores and serves ────────────────────────────────────
res = roomdevices.set_devices("bedroom", [
    {"entity_id": "light.daves_lamp", "awareness_exclude": True}])
check("set_devices accepts awareness_exclude", bool(res.get("ok")), True)
check("the reader exposes it", roomdevices.awareness_excluded(),
      {"light.daves_lamp"})
res = roomdevices.set_devices("bedroom", [
    {"entity_id": "light.daves_lamp", "awareness_exclude": False}])
check("clearing the toggle empties the set", roomdevices.awareness_excluded(),
      set())
# the other two axes are untouched by this one
roomdevices.set_devices("bedroom", [
    {"entity_id": "light.daves_lamp", "power_exclude": True,
     "awareness_exclude": True}])
ov = roomdevices.area_overlay("bedroom")["light.daves_lamp"]
check("axes are independent (power_exclude survives)", ov.get("power_exclude"),
      True)

# ── 2+3 · the watcher honours it, visibly ───────────────────────────────────
class Client:
    def __init__(self):
        self.states = {}

    def snapshot(self, eids):
        return {e: {"state": self.states[e]} for e in eids if e in self.states}


def mk_two():
    c = Client()
    t = {"now": 1000000.0}
    ws = []
    for name, ent in (("Dave's Lamp", "light.daves_lamp"),
                      ("Bedroom Shield", "media_player.bedroom_shield")):
        ws.append({"name": name, "kind": "media", "entity": ent,
                   "healthy_when": "available", "ignore_states": [],
                   "fault_after": 30, "platform": "androidtv_remote",
                   "guidance": "g", "guidance_wedged": "gw", "power_aware": True,
                   "reach": {"sensor": "device_tracker." + ent.split(".")[1]},
                   "area": "Bedroom"})
    w = Watcher(c, watches=ws, now=lambda: t["now"])
    return w, c, t


def run(w, c, t, seconds=60, step=10):
    end = t["now"] + seconds
    w.tick()
    while t["now"] < end:
        t["now"] += step
        w.tick()


# both devices look DEAD (off + witness gone) — only the shield may fault
w, c, t = mk_two()
c.states.update({
    "light.daves_lamp": "off", "media_player.bedroom_shield": "off",
    "device_tracker.daves_lamp": "not_home",
    "device_tracker.bedroom_shield": "not_home"})
run(w, c, t)
rep = w.report()
names = [i["name"] for i in rep["items"]]
check("excluded device is NOT in items", "Dave's Lamp" in names, False)
check("  the watched count is truthful (1, not 2)", len(rep["items"]), 1)
check("  the other device still faults", rep["items"][0]["status"], "fault")
check("  the exclusion is VISIBLE in excluded_items",
      [x["name"] for x in rep.get("excluded_items") or []], ["Dave's Lamp"])
check("  and counted", rep.get("excluded"), 1)

# ── 4 · reversible: clear the toggle -> watched (and faulting) again ────────
roomdevices.set_devices("bedroom", [
    {"entity_id": "light.daves_lamp", "awareness_exclude": False}])
w2, c2, t2 = mk_two()
c2.states.update(c.states)
run(w2, c2, t2)
rep2 = w2.report()
check("cleared toggle -> device is watched again", len(rep2["items"]), 2)
check("  and nothing sits in excluded_items", rep2.get("excluded"), 0)

# ── 5 · fail open: a corrupt store excludes nothing ─────────────────────────
with open(os.path.join(_TMP, "room_devices.json"), "w") as fh:
    fh.write("{ not json")
check("corrupt store -> nothing excluded (fail open)",
      roomdevices.awareness_excluded(), set())

# ── 6 · the surfaces stay honest (source-level) ─────────────────────────────
A = open(os.path.join(HERE, "..", "proos", "assist.py"), encoding="utf-8").read()
check("device_liveness shows excluded devices as excluded-by-installer",
      '"excluded-by-installer"' in A, True)
check("home_status coverage counts excluded_by_installer",
      '"excluded_by_installer"' in A, True)
S = open(os.path.join(HERE, "..", "proos", "roomdevices.py"), encoding="utf-8").read()
check("the axis is documented as the installer's call, honestly reported",
      "never silently absent" in S, True)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

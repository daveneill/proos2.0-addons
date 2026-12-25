"""The shipped product contains NO home. Dave's house is data, not code.
Run: python3 tests/no_shipped_home_bench.py

STAGE 5 BUILD 1 (16 Aug 2026). The whole-product audit: a dict of Dave's
OWN house — Family Room / Bedroom / Living Room, his Apple TVs, Shields
and their tracker entities — shipped inside controller.py, and
apply_commissioning() silently marked any customer room that happened to
share those names as COMMISSIONED (provisional cleared, witnesses set to
trackers that do not exist on their box). activities.py shipped a second
copy: a hardcoded Family Room activity set with his Samsung's HDMI codes.
And config.yaml's shipped DEFAULTS carried home_id "dave-family-home" and
a reachability example naming his Apple TV and his sensor's IP.

A product is not commissioned by its author's floor plan. Bindings are
per-box DATA: the committed project record, the reachability config, and
the identity-joined auto-harvest — all of which already exist and already
serve Dave's own box.

RULES DRIVEN / PINNED:
 1. controller.COMMISSIONING is EMPTY — the engine stays (a future
    installer UI / Control4 add-on populates it per box), the data goes
 2. apply_commissioning over a customer's "Family Room" changes NOTHING:
    no witness invented, provisional NOT cleared
 3. the hardcoded Family Room activity set is gone from activities.py
 4. Dave's binding strings exist nowhere in shipped Core code
 5. config.yaml defaults: no dave home_id, no reachability example row
"""
import os
import sys

HERE = os.path.dirname(__file__)
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
from proos import controller, activities                      # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


# 1 · the shipped overlay data is empty; the engine survives
check("controller.COMMISSIONING ships EMPTY — no home in the product",
      controller.COMMISSIONING, {})
check("  …the engine itself survives for per-box data",
      callable(controller.apply_commissioning))


# 2 · a customer's Family Room is left exactly as discovered
class Act:
    def __init__(self):
        self.source_eid = "media_player.family_room_apple_tv"
        self.provisional = True
        self.reachability_sensor = None
        self.route = None
        self.wake = None


a = Act()
controller.apply_commissioning("Family Room", [a])
check("a customer's 'Family Room' is NOT silently commissioned",
      a.provisional, True)
check("  …and no witness from another house is invented",
      a.reachability_sensor, None)

# 3 · the hardcoded Family Room activity set is gone
check("THE DELETION: no hardcoded family_watch_* activities ship",
      any(hasattr(activities, n) for n in
          ("family_watch_appletv", "family_watch_shield", "family_watch_tv")),
      False)
check("  …and no module constants naming the author's devices",
      any(hasattr(activities, n) for n in
          ("TV", "TV_REMOTE", "APPLE", "APPLE_REMOTE", "SHIELD",
           "SHIELD_REMOTE", "SONOS")),
      False)

# 4 · the binding strings exist nowhere in shipped code
MARKERS = ("device_tracker.apple_tv_family_room",
           "device_tracker.apple_tv_bedroom",
           "device_tracker.apple_tv_living_room",
           "device_tracker.shield_family_room",
           "device_tracker.shield_bedroom",
           "device_tracker.shield_living_room",
           "remote.family_room_apple_tv",
           "media_player.family_room_family_room_tv")
found = []
for dirpath, dirnames, files in os.walk(os.path.join(ROOT, "proos")):
    dirnames[:] = [d for d in dirnames if d != "__pycache__"]
    for f in files:
        if not f.endswith(".py"):
            continue
        src = open(os.path.join(dirpath, f), encoding="utf-8").read()
        for m in MARKERS:
            if m in src:
                found.append(f + ":" + m)
src = open(os.path.join(ROOT, "server.py"), encoding="utf-8").read()
for m in MARKERS:
    if m in src:
        found.append("server.py:" + m)
check("no shipped Core code names the author's devices  %s" % (found or ""),
      found, [])

# 5 · config.yaml defaults carry no home
cfg = open(os.path.join(ROOT, "config.yaml"), encoding="utf-8").read()
check("config.yaml defaults: 'dave-family-home' is gone",
      "dave-family" in cfg, False)
check("  …and the shipped reachability default is an empty list "
      "(no example row naming a real device and a real sensor IP)",
      "media_player.family_room_apple_tv" in cfg
      or "binary_sensor.192_168_1_110" in cfg, False)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

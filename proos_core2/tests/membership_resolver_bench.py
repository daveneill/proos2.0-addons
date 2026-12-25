"""
Membership resolver bench — run: python3 tests/membership_resolver_bench.py

RULE (Awareness Doctrine / Architecture Standard; Dave's 5 Aug ruling): membership
is the HA area assignment, resolved by ONE order — entity area override, then
device area — through ONE resolver, everywhere. The 5 Aug audit found six inline
copies of `e.get("area_id") or dev_area.get(e.get("device_id"))`; drift across
copies is the "two mechanisms answer one question" disease.

This bench pins:
  1. proos.membership.area_of behaves correctly (override wins, else device, else None).
  2. The consumer modules import and call area_of, and no longer carry the inline copy.
  3. The watcher's DELIBERATE divergence (device-area only) is preserved and documented.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos.membership import area_of                              # noqa: E402

HERE = os.path.dirname(__file__)
PROOS = os.path.join(HERE, "..", "proos")

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


def src(mod):
    return open(os.path.join(PROOS, mod), encoding="utf-8").read()


# 1. behaviour
check("entity area override wins over device area",
      area_of({"area_id": "family_room", "device_id": "d1"},
              {"d1": "bedroom"}) == "family_room")
check("falls back to the device's area when entity has none",
      area_of({"device_id": "d1"}, {"d1": "bedroom"}) == "bedroom")
check("entity area of None still falls back to device area",
      area_of({"area_id": None, "device_id": "d1"}, {"d1": "bedroom"}) == "bedroom")
check("None when neither level carries an area",
      area_of({"device_id": "dx"}, {}) is None)

# 2. one resolver — every consumer imports and calls it, none keeps the inline copy
CONSUMERS = ["project.py", "ctlbridge.py", "assist.py", "roomdevices.py"]
for mod in CONSUMERS:
    s = src(mod)
    check("%s imports area_of" % mod, "from .membership import area_of" in s)
    check("%s calls area_of(" % mod, "area_of(" in s)

# the exact inline expressions the audit found must be gone from the consumers
check("project.py inline resolver removed",
      'or dev_area.get(e.get("device_id"))' not in src("project.py"))
check("assist.py inline resolvers removed",
      'or dev_area.get(e.get("device_id"))' not in src("assist.py")
      and 'or dev_area.get(e2.get("device_id"))' not in src("assist.py"))
check("ctlbridge.py inline resolver removed",
      'or devs.get(e.get("device_id"))' not in src("ctlbridge.py"))

# 3. the watcher's deliberate DEVICE-only divergence is preserved
w = src("watcher.py")
# Half of this was a comment pin: "deliberately NOT used" lives only in a
# comment in watcher.py, so it proved nothing (register 236). The half that
# matters — watcher must not import the shared resolver — is the negative,
# and it is kept alone rather than propped up by prose.
check("watcher keeps its deliberate device-only resolution (not area_of)",
      "from .membership import area_of" not in w
      and "membership.area_of" not in w)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

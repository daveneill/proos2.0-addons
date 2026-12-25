"""
AVR-as-source bench — run: python3 tests/avr_source_bench.py

The Living Room "commit didn't fully apply" cause (Dave, 5 Aug): the room's AV
switch (a Marantz here, but ANY AVR brand) was in the committed `sources`, so the
generator made a `watch_<avr>` activity. An AVR has no content to watch, so that
activity can never commission — it stays provisional forever, and re-committing
just regenerates it. Fix: the committed AV-switch entity is never a watchable
source (it stays the switch + audio endpoint, and still powers off with the room).
Keyed off the ROLE, not the brand.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import discovery, activities                        # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


D = discovery.Device
DISP = D("media_player.lr_tv", "Living Room TV", "samsungtv_smart", None, "certified")
ATV = D("media_player.lr_apple_tv", "Apple TV", "apple_tv", None, "certified")
AVR = D("media_player.marantz_sr5014", "Marantz SR5014", "denonavr", None, "compatible")


def keys(cl):
    return [a.key for a in activities.build_watch_activities(cl)]


# WITH the AVR committed as the room's switch -> no phantom watch for it
cl = discovery.AVCluster(area="Living Room", area_id="living_room", display=DISP,
                         sources=[AVR, ATV], audio=[AVR],
                         avswitch="media_player.marantz_sr5014")
ks = keys(cl)
check("no phantom watch activity for the AV switch (brand-agnostic)",
      not any("marantz" in k for k in ks))
check("a real source still gets its watch activity", "watch_lr_apple_tv" in ks)
check("the room still gets Watch TV + TV Off", "watch_tv" in ks and "tv_off" in ks)

# the AV switch still powers off with the room (kept as a sleep target)
off = next(a for a in activities.build_watch_activities(cl) if a.key == "tv_off")
_off_ents = [getattr(t, "entity_id", None) for t in getattr(off, "targets", [])]
check("the AV switch still powers off with the room",
      "media_player.marantz_sr5014" in _off_ents)

# CONTROL: without the switch role, the AVR is wrongly watchable (the old bug)
cl2 = discovery.AVCluster(area="Living Room", area_id="living_room", display=DISP,
                          sources=[AVR, ATV], audio=[AVR])
check("proof of cause: no switch role -> the AVR wrongly gets watch_marantz_sr5014",
      "watch_marantz_sr5014" in keys(cl2))

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

"""THE PANEL'S TOUCH STAYS ON THE PANEL'S OWN SCREEN, WHATEVER ELSE IS PLUGGED IN — one list 10.17, register 981.
Run: python3 tests/panel_touch_stays_on_its_own_screen_bench.py

Dave, 24 Oct (974g): a monitor on the G-Flip's HDMI port and the 5" panel's touch went dead — the kiosk picks its screen
by number among the connected ports and maps touch to it. Now the screen server is told (the kiosk's own xorg_conf
option) to ignore every port but the built-in panel. Read on the box 25 Oct with this written: the kiosk saw only eDP-1.
DRIVEN (the real panelsetup, the kernel's connector folder stood in with the G-Flip's own names, read on the box):
 1. on the G-Flip: every port but eDP-1 ignored — HDMI-A-1 under the screen server's name HDMI-1, DP-1…DP-6; never
    eDP-1, never the writeback connector
 2. the kiosk is given it, appended to its own config
 3. a box with no built-in panel (a wall screen over HDMI) is told to ignore nothing
 4. ports that cannot be read → nothing changed
"""
from __future__ import annotations

import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_touch_")
from proos import panelsetup as ps  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  %s\n      wanted %r\n      got    %r" % (name, want, got))


def drm(names):
    d = tempfile.mkdtemp(prefix="drm_")
    for n in names:
        os.mkdir(os.path.join(d, n))
    return d


GFLIP = ["card0", "card0-DP-1", "card0-DP-2", "card0-DP-3", "card0-DP-4", "card0-DP-5", "card0-DP-6",
         "card0-HDMI-A-1", "card0-Writeback-1", "card0-eDP-1", "renderD128", "version"]
conf = ps.other_screens_ignored(drm(GFLIP))
ids = [l.split('"')[1] for l in conf.splitlines() if "Identifier" in l]
check("1 · the G-Flip: every port but the panel ignored, by the screen server's names", ids,
      ["DP-1", "DP-2", "DP-3", "DP-4", "DP-5", "DP-6", "HDMI-1"])
check("  …each one an ignored monitor", conf.count('Option "Ignore" "true"'), 7)
check("  …never the panel itself, never the writeback connector", ("eDP" in conf, "Writeback" in conf), (False, False))
ps.DRM_PATH = drm(GFLIP)
opts = ps.kiosk_options("assist_satellite.proos_panel_assist_satellite", 8123)
check("2 · the kiosk is given it, appended to its own config", (opts.get("xorg_conf") == conf, opts.get("xorg_append_replace")),
      (True, "append"))
check("3 · no built-in panel (a wall screen over HDMI): nothing ignored",
      ps.other_screens_ignored(drm(["card0", "card0-HDMI-A-1", "card0-DP-1"])), "")
ps.DRM_PATH = drm(["card0", "card0-HDMI-A-1"])
check("  …and the kiosk is not given it", "xorg_conf" in ps.kiosk_options(None, 80), False)
check("4 · ports that cannot be read: nothing changed", ps.other_screens_ignored("/nonexistent/drm"), "")
check("  …a laptop-style LVDS panel counts as built in",
      [l.split('"')[1] for l in ps.other_screens_ignored(drm(["card1-LVDS-1", "card1-VGA-1"])).splitlines() if "Identifier" in l],
      ["VGA-1"])

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

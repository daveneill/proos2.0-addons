# REGISTER 1972 (Dave 13 Dec 2026 07:34 "a." — Dave programs each Savant service's PowerOn/PowerOff in Blueprint's Automator to
# run ProOS AV Bridge · ReportZone; ProOS does the rest). The values he types ARE the commissioning: Zone = the ProOS room id
# (e.g. bedroom), Value = the ProOS activity key (e.g. watch_apple_tv, or off). Core fires exactly that — no Pro mapping needed,
# nothing guessed from a name: the room id must be a ProOS room exactly and the activity must exist.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import savantfeed as F
n = 0; bad = 0
def check(msg, ok):
    global n, bad
    n += 1
    if not ok:
        bad += 1; print("  FAIL", msg)
exists = {"script.proos_bedroom_watch_apple_tv", "script.proos_bedroom_tv_off", "script.proos_living_room_watch_tv"}
has = lambda e: e in exists
check("a room id + activity key fire that activity",
      F.direct_target("bedroom", "watch_apple_tv", has) == ("bedroom", "script.proos_bedroom_watch_apple_tv"))
check("off means the room's TV Off", F.direct_target("bedroom", "off", has) == ("bedroom", "script.proos_bedroom_tv_off"))
check("an activity that does not exist fires nothing", F.direct_target("bedroom", "watch_netflix", has) is None)
check("a Savant zone NAME is not guessed into a room", F.direct_target("Bedroom", "watch_apple_tv", has) is None)
check("a room with spaces in its id still works exactly", F.direct_target("living_room", "watch_tv", has) == ("living_room", "script.proos_living_room_watch_tv"))
check("junk in the value fires nothing", F.direct_target("bedroom", "watch apple tv; rm", has) is None)
SV = open(os.path.join(os.path.dirname(__file__), "..", "server.py"), encoding="utf-8").read()
i = SV.index("def _savant_report(")
body = SV[i:SV.index("\ndef ", i + 10)]
check("the installer's Pro mapping still comes first", body.index("mapped_target(") < body.index("direct_target("))
check("Core checks the activity exists on the platform", "direct_target(zone, value, _savant_script_exists)" in body)
print("\n%d checks passed, %d failed" % (n - bad, bad)); sys.exit(1 if bad else 0)

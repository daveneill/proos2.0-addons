"""HEALTH HANDS A DEVICE TO THE AI ONCE A DAY, NOT EVERY 15 MINUTES — register 1164 (2 Nov 2026).
Run: python3 tests/ai_autofix_once_a_day_bench.py

Dave 07:07: "get rid of this fault going to AI every 15 mins"; ruled: "Once per device per day". The watcher's auto-heal
handed a faulted device to Assist up to 3 times per fault, but the count restarted whenever the device flickered back and
whenever Core restarted — a flapping lamp went to the model over and over (~US$0.09 a turn).

DRIVEN: the real proos/autofix.py against a temporary data folder.
  1. the first automatic hand-over of a device is allowed; again at 15 min or 23 h is not
  2. another device is not held back by the first
  3. after 24 h the same device may be handed over again
  4. it is REMEMBERED ACROSS A RESTART (the module loaded afresh reads the same file)
  5. WIRING: the watcher's "assist" recovery asks it before handing over; the Fix button's paths do not; factory reset
     clears it
"""
import importlib
import os
import re
import sys
import tempfile

os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_af_")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import autofix as AF  # noqa: E402

SRV = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
passed = failed = 0


def ok(c, m):
    global passed, failed
    if c:
        passed += 1
        print("  ok  " + m)
    else:
        failed += 1
        print("  FAIL " + m)


t0 = 1_800_000_000.0
ok(AF.allowed("light.becs_lamp", t0) is True and AF.allowed("light.becs_lamp", t0 + 900) is False
   and AF.allowed("light.becs_lamp", t0 + 23 * 3600) is False, "1 · first hand-over allowed; again at 15 min or 23 h — not")
ok(AF.allowed("media_player.office_tv", t0 + 60) is True, "2 · another device is not held back by the first")
ok(AF.allowed("light.becs_lamp", t0 + 24 * 3600 + 1) is True, "3 · after 24 h the same device may be handed over again")
AF2 = importlib.reload(AF)
ok(AF2.allowed("light.becs_lamp", t0 + 24 * 3600 + 900) is False, "4 · remembered across a restart (read from disk)")
AF2.clear()
ok(AF2.allowed("light.becs_lamp", t0 + 24 * 3600 + 901) is True and AF2.EVERY_S == 24 * 3600,
   "  …cleared (factory reset) → allowed again; the window is the ruling's 24 h")

ri = SRV[SRV.index("def _reload_integration("):SRV.index("def _reload_integration(") + 1600]
ok(re.search(r'if action == "assist":.*?if not _autofix_mod\.allowed\(entity\):.*?return False\s+return bool\(_hand_to_assist\(entity\)',
             ri, re.S) is not None, "5 · WIRING: the watcher's automatic hand-over asks the limit first")
ok('_hand_to_assist(entity, reason="Fix pressed in Pro")' in SRV and "_res0 = _hand_to_assist(_ent0" in SRV,
   "  …the Fix button's paths hand over directly, whenever pressed")
ok("_autofix_mod.clear()" in SRV, "  …factory reset clears it")

print("\n%d checks passed, %d failed" % (passed, failed))
sys.exit(1 if failed else 0)

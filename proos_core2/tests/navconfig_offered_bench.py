"""
navconfig `offered` bench — run: python3 tests/navconfig_offered_bench.py

Companion to tests/nav_offered_bench.js (Dave, 9 Aug 2026: new Bedroom lights
and the Home alarm never appeared, because the saved nav layout predated them
and gated them off forever).

Core's part: navconfig._clean whitelists keys — without this change the
dashboard's `offered` field would be silently STRIPPED on save, and the whole
fix would evaporate on the next round-trip. Pinned here:
  * offered survives save() -> load()
  * it is a clean list of strings
  * legacy configs without it are untouched (no invented key)
"""
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
_TMP = tempfile.mkdtemp(prefix="proos_nav_")
os.environ["PROOS_DATA_DIR"] = _TMP

from proos import navconfig                                    # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


out = navconfig.save({"home": ["media"], "areas": {"Bedroom": ["media"]},
                      "offered": ["media", "music", 3]})
check("save keeps offered", out.get("offered"), ["media", "music", "3"])
check("load round-trips it", navconfig.load().get("offered"),
      ["media", "music", "3"])

out2 = navconfig.save({"home": ["media"], "areas": {}})
check("legacy shape: no offered key invented", "offered" in out2, False)
check("  and load agrees", "offered" in navconfig.load(), False)

check("junk offered is ignored, not crashed",
      "offered" in navconfig.save({"home": [], "offered": "nope"}), False)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

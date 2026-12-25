"""
Env-assign bench — run: python3 tests/envassign_bench.py
Pins the STANDARD: unassigned weather -> Home placement candidates;
anything already placed (entity OR device area) is never touched.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos.envassign import unassigned_weather                 # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


ents = [{"entity_id": "weather.home", "area_id": None, "device_id": "d1"},
        {"entity_id": "weather.patio", "area_id": "alfresco",
         "device_id": None},
        {"entity_id": "weather.station", "area_id": None, "device_id": "d2"},
        {"entity_id": "light.office", "area_id": None, "device_id": None}]
devs = {"d2": "garage"}

got = unassigned_weather(ents, devs)
check("unassigned weather is a candidate", "weather.home" in got, True)
check("entity-assigned weather never touched", "weather.patio" in got, False)
check("device-area weather never touched", "weather.station" in got, False)
check("non-weather never touched", "light.office" in got, False)
check("empty registries -> nothing", unassigned_weather(None, None), [])

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

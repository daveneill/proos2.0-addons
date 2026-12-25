"""The box knows where in the world it is — time zone, country, currency (register 1002).
Run: python3 tests/the_box_knows_its_time_zone_bench.py

Dave, 25 Oct 2026: Jarvis said "10:15 AM" at 9:15 pm in Melbourne. Read on his box: time zone UTC, no country — ProOS's
headless onboarding sends the platform's core_config step empty. BEHAVIOUR, driven (homelocale.ensure against a
stand-in platform answering get_config / config/core/detect / config/core/update):
 1. a box never told (UTC, no country) asks the platform's own location service and writes its time zone, country
    and currency — one write
 2. a box whose country is set is never touched, even on UTC (a person or the platform's onboarding said so)
 3. a box already on a real time zone is never touched
 4. no internet (detect fails) → nothing written, an error said, not done (tried again later)
 5. a detect answer without a time zone writes nothing
 6. Core runs it at start, a pass at a time until done (SPELLING TEST of server.py)
"""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import homelocale as hl  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


def box(cfg, detect=None, detect_fails=False):
    writes = []

    def ws(t, **kw):
        if t == "get_config":
            return dict(cfg)
        if t == "config/core/detect":
            if detect_fails:
                raise RuntimeError("no route to the internet")
            return detect
        if t == "config/core/update":
            writes.append(kw)
            return None
        raise AssertionError(t)
    return ws, writes


MEL = {"time_zone": "Australia/Melbourne", "country": "AU", "currency": "AUD", "unit_system": "metric",
       "latitude": -37.8, "longitude": 145.0}
ws, w = box({"time_zone": "UTC", "country": None}, MEL)
r = hl.ensure(ws)
check("1 · never told: the platform's own answer is written", w, [{"time_zone": "Australia/Melbourne", "country": "AU", "currency": "AUD"}])
check("  …and it is done", r["done"], True)
ws, w = box({"time_zone": "UTC", "country": "GB"}, MEL)
check("2 · a box whose country is set is never touched", (hl.ensure(ws)["done"], w), (True, []))
ws, w = box({"time_zone": "Europe/London", "country": None}, MEL)
check("3 · a box on a real time zone is never touched", (hl.ensure(ws)["done"], w), (True, []))
ws, w = box({"time_zone": "UTC", "country": None}, detect_fails=True)
r = hl.ensure(ws)
check("4 · no internet: nothing written, not done, the reason said", (w, r["done"], "detect" in r.get("error", "")), ([], False, True))
ws, w = box({"time_zone": "UTC", "country": None}, {"country": "AU"})
r = hl.ensure(ws)
check("5 · no time zone in the answer: nothing written", (w, r["done"]), ([], False))
src = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
check("6 · Core runs it at start until done (SPELLING TEST)", "from proos import homelocale" in src and "_hl.ensure(_ws_call)" in src)
print("\n%d checks passed, %d failed" % (PASS, len(FAIL)) + ("  " + str(FAIL) if FAIL else ""))
sys.exit(1 if FAIL else 0)

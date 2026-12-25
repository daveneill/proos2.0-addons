"""CORE NO LONGER FETCHES SONOS'S LOGO LIST — register 1835 (re-pins 1827 and 1830, with cause).
Run: python3 tests/sonos_gives_every_service_its_logo_bench.py

RE-PINNED, 9 Dec 2026. 1827 had Core read Sonos's list of service logos, keep each picture on the box and hand a logo (1830: and
its edge colour) with each service. Seen on Dave's box four ways in ninety minutes, none of them his look: Sonos's pictures are
square app icons and cannot be drawn like his app tiles. He ruled the Music page's service tiles are HIS app tiles, which he
makes and uploads to ProOS Connect (21:11). Nothing draws Sonos's pictures any more.
Dave, 21:19, asked whether the unused fetch should come out: "Yes remove".
THE RULE NOW: Core does not read Sonos's logo list, keeps none of its pictures, serves none, and hands no logo with a service.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CORE = os.path.join(HERE, "..")
PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  got " + repr(got)[:300])


def read(*p):
    return open(os.path.join(CORE, *p), encoding="utf-8").read()


check("the module that read Sonos's logo list is gone", os.path.exists(os.path.join(CORE, "proos", "sonoslogos.py")), False)
check("… and does not ride in the zip", "proos/sonoslogos.py" in read("zipfiles.txt").split(), False)
SM, SRV = read("proos", "speakermusic.py"), read("server.py")
check("Core hands no logo with a service", [w for w in ("_with_logo", "sonoslogos", "logo_bg") if w in SM], [])
check("Core serves no Sonos logo and opens no address for one", [w for w in ('"speakers", "music", "logo"', "speakers/music/logo", "sonoslogos") if w in SRV], [])
check("nothing in Core names Sonos's logo list", [f for f in sorted(os.listdir(os.path.join(CORE, "proos"))) if f.endswith(".py") and "mslogo" in read("proos", f)], [])
check("the services Core offers are as they were before 1827 (a service that answers, with its own sign-in mark)",
      'x = dict(x, own_sign_in=bool(own_sign_in(sp.household_id, x["service_id"], x["default"])))\n            shown.append(x)' in SM
      and 'connect.append({"service_id": x["service_id"], "service": x["service"], "why": why})' in SM)
print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

"""A CAMERA'S STILL IS MADE TO FIT — register 1625 (1 Dec 2026). Run: python3 tests/a_cameras_still_is_made_to_fit_bench.py

Dave 1 Dec 2026 17:19, through ProOS Connect: "quite laggy main with loading say areas backgrounds and camera streams".
READ ON HIS BOX: one camera's still from the platform is 939 KB (2688 x 1512), and the platform does not shrink it when asked
(&width=640 came back the same 939 KB); the moving picture Pro put in every camera tile ran at 8,455 KB in 4 seconds.
Core fetches the still with its own platform connection and shrinks it (the tool the detection pictures use, register 696).
 1. only a camera can be asked for — anything else is refused before the platform is touched
 2. the still is fetched from the platform's own camera view, by the camera's id and nothing else
 3. a JPEG is shrunk to about the width asked; anything else, or a failed shrink, goes as it came
 4. the width asked for stays within 320–1920; nonsense is 640
 5. the route is the installer's only, never kept by the device, and the module rides in the zip
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); CORE = os.path.dirname(HERE); sys.path.insert(0, CORE)
PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want: PASS += 1; print("PASS  " + name)
    else: FAIL.append(name); print("FAIL  " + name + "  wanted %r got %r" % (want, got))

from proos import camstill as CS

JPEG = b"\xff\xd8" + b"x" * 5000
asked = []


def get(path):
    asked.append(path); return "image/jpeg", JPEG


def shrink(raw, keep=None, above=None):
    return b"\xff\xd8small:%d:%d" % (keep, above)

# 1
for bad in ("", "light.kitchen", "camera.", "camera.a/../../x", "camera.front?token=1", "camera.Front", "switch.camera.x", None, "camera.a b"):
    try: CS.still(get, shrink, bad, 640); check("refused: %r" % (bad,), False)
    except ValueError: check("refused: %r" % (bad,), True)
check("…and the platform was never asked", asked, [])
# 2
ct, data = CS.still(get, shrink, "camera.front_door_high", 640)
check("fetched from the platform's camera view by its id", asked, ["/api/camera_proxy/camera.front_door_high"])
# 3
check("a JPEG is shrunk to about the width asked", (ct, data), ("image/jpeg", b"\xff\xd8small:640:840"))
check("a picture that is not a JPEG goes as it came",
      CS.still(lambda p: ("image/png", b"\x89PNG..."), shrink, "camera.a", 640), ("image/png", b"\x89PNG..."))


def boom(raw, keep=None, above=None): raise RuntimeError("no tool")
check("a failed shrink sends the picture as it came", CS.still(get, boom, "camera.a", 640), ("image/jpeg", JPEG))
check("no shrinker at all: as it came", CS.still(get, None, "camera.a", 640), ("image/jpeg", JPEG))
# 4
check("width: 640 as asked", CS.width("640"), 640)
check("width: too small is 320", CS.width("10"), 320)
check("width: too large is 1920", CS.width("99999"), 1920)
check("width: nonsense is 640", CS.width("abc"), 640)
check("width: nothing is 640", CS.width(None), 640)
# 5
S = open(os.path.join(CORE, "server.py"), encoding="utf-8").read()
i = S.find('if parts == ["camera", "still"]:'); blk = S[i:i + 2400] if i >= 0 else ""
check("Core has the route", i >= 0)
check("…the installer's only", "installer access required" in blk and "is_tech" in blk)
check("…a still is never kept by the device", 'cache="no-store"' in blk)
check("…a camera that is not one is a 400, a platform that will not answer a 502", "400" in blk and "502" in blk)
check("the module rides in the zip", "proos/camstill.py" in open(os.path.join(CORE, "zipfiles.txt")).read().split("\n"))
print("\n%d checks passed, %d failed" % (PASS, len(FAIL))); sys.exit(1 if FAIL else 0)

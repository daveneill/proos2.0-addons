"""AWAY FROM HOME, SEND LESS (register 969w, 21 Oct 2026). Run: python3 tests/away_from_home_sends_less_bench.py

Measured on ProOS Connect while Dave used the dashboard on 5G, 21 Oct 13:24: 55 MB in one visit. The 1.7 MB page went
four times ("no-store"), and room photos went at full size (2.5-2.9 MB each, one up to five times).
DRIVEN: the real front door serving the page, and the real photo route, with a fake platform.
"""
import io
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_away_")
import server as srv                                                # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


class Out:
    def __init__(self):
        self.code, self.headers, self.body = None, {}, io.BytesIO()


def page(path, headers=None):
    h = object.__new__(srv.Handler)
    o = Out()
    h.path, h.command = path, "GET"
    h.headers = headers or {}
    h.wfile = o.body
    h.send_response = lambda c, *a: setattr(o, "code", c)
    h.send_header = lambda k, v: o.headers.__setitem__(k, v)
    h.end_headers = lambda: None
    handled = h._front_door("GET")
    return handled, o


ok, first = page("/")
etag = first.headers.get("ETag")
check("the dashboard page carries a fingerprint of its own bytes, and is re-checked every time (no-cache, not no-store)",
      (ok, first.code, bool(etag), first.headers.get("Cache-Control")), (True, 200, True, "no-cache"))
_, again = page("/", {"If-None-Match": etag})
check("a browser already holding these exact bytes is told 'unchanged' and is sent nothing",
      (again.code, again.body.getvalue()), (304, b""))
_, zstd = page("/", {"If-None-Match": 'W/' + etag[:-1] + '-zstd"'})
check("  ...also when Connect's compression handed the tag back marked weak, with its encoding added", zstd.code, 304)
_, old = page("/", {"If-None-Match": '"0123456789abcdef0123456789abcdef"'})
check("an older page in the browser gets the new one in full", (old.code, len(old.body.getvalue()) > 100000), (200, True))
_, pro = page("/pro")
check("Pro's page the same", (pro.code, bool(pro.headers.get("ETag"))), (200, True))

# the photo route
ID = "eb7f0057a9b7b71b39da50969edfa8e7"
asked = []
srv._platform_get_bytes = lambda p: (asked.append(p) or ("image/jpeg", b"\xff\xd8" + b"x" * 3000))
from proos import protectmedia as pm                                # noqa: E402
shrunk = []
pm.shrink = lambda raw, keep=None, above=None: (shrunk.append((keep, above)) or b"\xff\xd8small")
srv._photo_cache.clear()
ct, data = srv._room_photo(ID, 1280)
check("a room photo is read from the platform's own image (the original) and made to fit: long side about 1280",
      (asked, shrunk, ct, data), (["/api/image/serve/%s/original" % ID], [(1280, 1480)], "image/jpeg", b"\xff\xd8small"))
srv._room_photo(ID, 1280)
check("  ...asked for again, it comes from memory — the platform is not asked twice", len(asked), 1)
srv._platform_get_bytes = lambda p: ("image/png", b"\x89PNG....")
ct, data = srv._room_photo("a" * 32, 1280)
check("a picture nothing can read is passed as it is (never broken on the way)", (ct, data), ("image/png", b"\x89PNG...."))

# 969w, read on the G-Flip at 13:50: the room photos are PNG, 1536 x 1024, 2.7 MB — the weight is the format
import shutil, subprocess                                           # noqa: E402
if shutil.which("ffmpeg"):
    png = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i",
                          "testsrc2=size=1536x1024:rate=1", "-frames:v", "1", "-f", "image2", "-c:v", "png", "pipe:1"],
                         capture_output=True, check=True).stdout
    srv._platform_get_bytes = lambda p: ("image/png", png)
    ct, data = srv._room_photo("b" * 32, 1280)
    probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height", "-of", "csv=p=0", "-"],
                           input=data, capture_output=True).stdout.decode().strip()
    check("a 1536 x 1024 PNG room photo goes as a JPEG that fits (1280 wide) and is smaller",
          (ct, probe, len(data) < len(png)), ("image/jpeg", "1280,854", True))
else:
    print("MANUAL  ffmpeg is not on this machine — the PNG road is proven on a box with it (Core's image has it)")
check("the photo address answers only to a platform image id", (bool(srv._PHOTO_PATH.match("photo/" + ID)),
      bool(srv._PHOTO_PATH.match("photo/../etc")), bool(srv._PHOTO_PATH.match("photo/" + ID + "/x"))), (True, False, False))

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

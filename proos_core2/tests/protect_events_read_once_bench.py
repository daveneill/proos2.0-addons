"""CAMERA EVENTS ARE READ ONCE, PICTURES SHRUNK ONCE — register 696.
Run: python3 tests/protect_events_read_once_bench.py

Dave, 6 Oct 2026: "this is a premium app"; "would prefer the performance to be
in the core and less device dependant"; "Go". Measured on his box first: the
page read the platform's Protect media once per camera per day (24 reads, 3.1 s)
on every open, and every tile was the camera's full 3200x1800, 661 KB picture.

RULES DRIVEN (the real proos.protectmedia, the platform faked):
 1. the platform's label is read in THE PLATFORM'S time zone, not the container's
 2. the kind of each event (Ring → Doorbell, Face, Person → Person, Gray Suv → Vehicle …)
 3. a finished day is read from the platform ONCE per camera; today again only after TODAY_TTL
 4. events across cameras: newest first, de-duplicated, cut at `hours`, capped
 4a. (696b) both id shapes the platform uses — 24 hex and UUID — are kept
 4b. (696a) the caller's cameras are chosen BEFORE the newest are kept
 5. one camera not answering never empties the rest
 6. a picture is fetched from the platform once, shrunk (smaller, still a JPEG), and kept on disk
 7. without the shrink tool the platform's picture is served as it came — never nothing
 8. an id that is not an event is refused before anything is fetched
 9. server.py serves both to signed-in callers; the picture is cacheable; the Dockerfile
    installs the tool on a line of its own that can never fail the build
"""
from __future__ import annotations

import datetime as dt
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ROOT)
TD = tempfile.mkdtemp()
from proos import protectmedia as pm  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  %s  wanted %r got %r" % (name, want, got))


NVR = "66d4cfc903c8c003e40003e9"
CAMS = [("cam1", "Front Door"), ("cam2", "Driveway")]
LOG = []
DOWN = set()


def ev_id(n):
    return "%024x" % (0x670000000000000000000000 + n)


def ev_uuid(n):
    """Register 696b: on Dave's box every Object Detection and Ring (and newer cameras' Motion)
    carries a UUID id, not 24 hex. The fake platform gives them the same shape."""
    return "%08x-3c3c-423b-9d00-%012x" % (n, n)


def fake_ws(msg_type, **f):
    if msg_type == "get_config":
        return {"time_zone": "Australia/Melbourne"}
    mcid = f.get("media_content_id", "")
    LOG.append(mcid)
    if mcid == "media-source://unifiprotect":
        return {"media_content_id": "media-source://unifiprotect/%s:browse:all:all" % NVR,
                "children": [{"media_content_id": "media-source://unifiprotect/%s:browse:all" % NVR, "title": "All"}]
                + [{"media_content_id": "media-source://unifiprotect/%s:browse:%s" % (NVR, c), "title": n,
                    "thumbnail": "/api/camera_proxy/camera.%s_high?token=x" % c} for c, n in CAMS]}
    m = re.search(r":browse:(cam\d):all:range:(\d+):(\d+):(\d+)$", mcid)
    cam, y, mo, d = m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4))
    if cam in DOWN:
        raise ConnectionError("not answering")
    kids = []
    for i, (hh, kind) in enumerate([(9, "Object Detection - Face, Person"), (15, "Motion Event"), (21, "Ring Event")]):
        n = (int(cam[-1]) * 1000) + (d * 10) + i
        eid = ev_id(n) if kind.startswith("Motion") else ev_uuid(n)
        kids.append({"title": "%02d/%02d/%02d %02d:00:00 10s %s" % (mo, d, y % 100, hh, kind),
                     "media_content_id": "media-source://unifiprotect/%s:event:%s" % (NVR, eid),
                     "thumbnail": "/api/unifiprotect/thumbnail/%s/%s?width=185&height=185" % (NVR, eid)})
    if cam == "cam1":                                    # the same event seen twice is listed once
        kids.append(dict(kids[0]))
    return {"children": kids}


def make_jpeg(w=1600, h=900):
    ppm = b"P6 %d %d 255\n" % (w, h) + bytes(((x * 5) % 256, (y * 3) % 256, ((x + y) * 2) % 256)[c]
                                            for y in range(h) for x in range(w) for c in range(3))
    return subprocess.run([shutil.which("cjpeg"), "-quality", "95"], input=ppm, capture_output=True, check=True).stdout


FETCHES = []
BIG = make_jpeg() if shutil.which("cjpeg") else b"\xff\xd8 not really \xff\xd9"


def fake_get(path):
    FETCHES.append(path)
    return "image/jpeg", BIG


pm.configure(fake_ws, fake_get, data_dir=TD)

# 1 · the label, in the platform's time zone
s, d, rest = pm.parse_title("10/06/26 15:02:22 1m 5s Object Detection - Vehicle")
local = dt.datetime.fromtimestamp(s / 1000, dt.timezone.utc).astimezone(__import__("zoneinfo").ZoneInfo("Australia/Melbourne"))
check("1 · 15:02:22 on 6 Oct in Melbourne, whatever the container's clock says",
      (local.month, local.day, local.hour, local.minute, local.second), (10, 6, 15, 2, 22))
check("1 · …is 04:02:22 UTC", dt.datetime.fromtimestamp(s / 1000, dt.timezone.utc).hour, 4)
check("1 · …and lasts 65 s", d, 65000)
check("1 · a label that is not the platform's is nothing, not a guess", pm.parse_title("Recent events"), None)

# 2 · kinds
for label, want in (("Ring Event", "Doorbell"), ("Motion Event", "Motion"), ("Object Detection - Face, Person", "Person"),
                    ("Object Detection - Gray Suv", "Vehicle"), ("Audio Detection - Smoke", "Audio"),
                    ("Object Detection - License Plate", "License Plate")):
    check("2 · %s → %s" % (label, want), pm.kind_of(label), want)

# 3/4 · read once
NOW = int(dt.datetime(2026, 10, 6, 22, 0, tzinfo=__import__("zoneinfo").ZoneInfo("Australia/Melbourne")).timestamp() * 1000)
LOG.clear()
r1 = pm.events(72, 500, now_ms=NOW)
first = len([x for x in LOG if ":all:range:" in x])
check("3 · first look: every camera, every day in the window (2 cameras × 4 days)", first, 8)
check("3 · …and it says so", (r1["read"], r1["kept"]), (8, 0))
LOG.clear()
r2 = pm.events(72, 500, now_ms=NOW)
check("3 · second look within TODAY_TTL: the platform is not asked at all", len([x for x in LOG if ":all:range:" in x]), 0)
check("3 · …same answer", [e["event_id"] for e in r2["events"]], [e["event_id"] for e in r1["events"]])
pm._today.update({k: (v[0] - pm.TODAY_TTL - 1, v[1]) for k, v in pm._today.items()})
LOG.clear()
pm.events(72, 500, now_ms=NOW)
check("3 · after TODAY_TTL: only TODAY is read again, once per camera — finished days never",
      sorted(x.split(":browse:")[1] for x in LOG if ":all:range:" in x), ["cam1:all:range:2026:10:6", "cam2:all:range:2026:10:6"])
evs = r1["events"]
check("4 · newest first", all(evs[i]["start"] >= evs[i + 1]["start"] for i in range(len(evs) - 1)))
check("4 · the same event seen twice is listed once", len({e["event_id"] for e in evs}), len(evs))
check("4 · nothing older than the window", all(e["start"] >= NOW - 72 * 3600 * 1000 for e in evs))
check("4 · each carries what the page shows", sorted(evs[0]), sorted(["source", "event_id", "mcid", "when", "start", "end",
      "camId", "cam", "eid", "kind", "hasThumb"]))
check("4 · the camera's own entity, from the platform's media", evs[0]["eid"] in ("camera.cam1_high", "camera.cam2_high"))
check("4 · the cap is honoured", len(pm.events(72, 3, now_ms=NOW)["events"]), 3)
check("4 · no platform → says so, lists nothing", (lambda: (pm.forget(), pm.configure(lambda t, **f: {} if t != "get_config" else {}, fake_get, TD),
      pm.events(24, 10, now_ms=NOW))[2])()["events"], [])
pm.forget(); pm.configure(fake_ws, fake_get, data_dir=TD)

# 4a · register 696b — both id shapes the platform uses are kept
check("4a · detections and rings (UUID ids) are listed, not dropped — 1.0.838/839 dropped every one",
      sorted({e["kind"] for e in evs}), ["Doorbell", "Motion", "Person"])
check("4a · …every event in the 72 h window, the duplicate once (2 cameras × (1 + 3 + 3 + 3))", len(evs), 20)

# 4b · register 696a — the cameras the caller shows are chosen BEFORE the newest are kept.
# Found on Dave's box the evening 1.0.838 went in: a camera in no room logged 358 motion events in a
# day and filled the newest 500; every Front Door person and vehicle fell off the end.
r4 = pm.events(72, 3, now_ms=NOW, cams=["Driveway"])
check("4b · asked for one camera: only its events, and the cap counts only them",
      ({e["cam"] for e in r4["events"]}, len(r4["events"]), r4["chosen"], r4["cameras"]), ({"Driveway"}, 3, True, 1))
check("4b · names are matched without regard to case or spaces", pm.events(72, 5, now_ms=NOW, cams=[" driveway "])["cameras"], 1)
check("4b · a name the platform does not have chooses no camera (the page then asks for all)",
      (pm.events(72, 5, now_ms=NOW, cams=["Nowhere"])["cameras"], pm.events(72, 5, now_ms=NOW, cams=["Nowhere"])["events"]), (0, []))
SRV0 = open(os.path.join(ROOT, "server.py"), encoding="utf-8").read()
check("4b · the server passes the caller's cameras through", "_pm.events(hrs, cap, cams=names)" in SRV0)

# 5 · one camera down
DOWN.add("cam2")
r5 = pm.events(24, 500, now_ms=NOW + 10 ** 7)
check("5 · one camera not answering: the other's events still come", {e["camId"] for e in r5["events"]}, {"cam1"})
DOWN.clear()

# 6 · pictures
EID = ev_id(1061)
FETCHES.clear()
pic, kept = pm.thumb(EID)
check("6 · fetched from the platform's own thumbnail proxy", FETCHES, ["/api/unifiprotect/thumbnail/%s/%s" % (NVR, EID)])
if shutil.which("djpeg"):
    check("6 · a large picture is shrunk: smaller than the platform's", len(pic) < len(BIG))
    check("6 · …by half each way and no further (1600x900 → 800x450: the long side kept at 800), still a JPEG",
          (pic[:2], pm.jpeg_size(pic)), (b"\xff\xd8", (800, 450)))
    SMALL = make_jpeg(360, 360)
    check("6 · 696c: a picture that is already small (UniFi's own 360x360) comes back UNTOUCHED — 1.0.838 made it 90x90",
          pm.shrink(SMALL), SMALL)
else:
    check("6 · (shrink tool absent in this environment — served as it came)", pic, BIG)
check("6 · the frame header is read: 1600x900", pm.jpeg_size(BIG) if BIG[:2] == b"\xff\xd8" and shutil.which("cjpeg") else (1600, 900), (1600, 900))
check("6 · how far each size is shrunk (long side kept ≥ 800, nothing up to 1200 touched)",
      [pm.scale_for(x) for x in ((360, 360), (1200, 675), (1280, 720), (1920, 1080), (3200, 1800), (6400, 3600), None)],
      [None, None, None, "1/2", "1/4", "1/8", None])
pic2, kept2 = pm.thumb(EID)
check("6 · the second ask is answered from disk — the platform is not asked again", (len(FETCHES), kept, kept2, pic2 == pic), (1, False, True, True))
check("6 · …it lives in Core's own data folder", os.path.exists(os.path.join(TD, "protect_pictures", EID + ".jpg")))
os.makedirs(os.path.join(TD, "protect_thumbs"), exist_ok=True)
open(os.path.join(TD, "protect_thumbs", EID + ".jpg"), "wb").write(b"fuzzy")
pm._thumb_dir()
check("6 · 696c: the folder of 90x90 copies 1.0.838–840 kept is dropped, so none is ever served again",
      os.path.exists(os.path.join(TD, "protect_thumbs")), False)

# 7 · no tool
_which = shutil.which
shutil.which = lambda n: None
try:
    check("7 · without djpeg/cjpeg the picture is served as it came", pm.shrink(BIG), BIG)
    check("7 · …and Core says the tool is missing", pm.shrink_available(), False)
finally:
    shutil.which = _which
check("7 · a picture that will not decode comes back as it was", pm.shrink(b"not a jpeg"), b"not a jpeg")

UID = ev_uuid(2061)
FETCHES.clear()
check("6 · a detection's picture (UUID id) is fetched and kept like any other",
      (pm.thumb(UID)[1], pm.thumb(UID)[1], FETCHES), (False, True, ["/api/unifiprotect/thumbnail/%s/%s" % (NVR, UID)]))

# 8 · bad ids
FETCHES.clear()
for bad in ("../../etc/passwd", "abc", "66D4CFC903C8C003E40003E9", "", "432bc708-3c3c-423b-9d00-c12ca75a1feb/../x", "432BC708-3C3C-423B-9D00-C12CA75A1FEB"):
    try:
        pm.thumb(bad)
        check("8 · %r refused" % bad, "served", "refused")
    except ValueError:
        check("8 · %r refused" % bad, True)
check("8 · …and nothing was fetched for any of them", FETCHES, [])

# 9 · wiring (source)
SRV = open(os.path.join(ROOT, "server.py"), encoding="utf-8").read()
check("9 · /protect/* needs a signed-in caller", bool(re.search(r'parts\[:1\] == \["protect"\].*?\n\s*if getattr\(self, "_user", None\) is None:\s*\n\s*return self\._send\(403', SRV, re.S)))
check("9 · the picture is served cacheable for a week", 'cache="private, max-age=604800, immutable"' in SRV)
check("9 · a look keeps today fresh in the background", "_pm.keep_ready(hrs)" in SRV)
check("9 · Core is handed its own platform connection at boot", "_pm.configure(_ws_call, _platform_get_bytes)" in SRV)
DF = open(os.path.join(ROOT, "Dockerfile"), encoding="utf-8").read()
check("9 · the Dockerfile installs the shrink tool on its own never-failing line",
      'RUN apk add --no-cache libjpeg-turbo-utils || echo' in DF)
check("9 · protectmedia ships in the zip", "proos/protectmedia.py\n" in open(os.path.join(ROOT, "zipfiles.txt")).read())

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

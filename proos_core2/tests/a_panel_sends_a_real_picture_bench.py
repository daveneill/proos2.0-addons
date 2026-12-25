"""A PANEL SENDS A REAL PICTURE OF ITS SCREEN — register 963.
Run: python3 tests/a_panel_sends_a_real_picture_bench.py

Dave, 19 Oct 2026 10:16: Pro shows "a real picture of the screen that just updates when you navigate to the page".
10:31, option 1: the kiosk's own command door, opened on the box's INTERNAL network only, with a key Core makes and never
shows. DRIVEN: the real panelsetup (internal address, key, kiosk options), the real panelshot against a stand-in kiosk,
the real layouts register. READ (named so): the route in server.py, the dashboard's register call, the zip, the reset.
NOT BENCHED, a manual gate: that the kiosk on the G-Flip listens on the internal address and Core reaches it — read on
the box after install (register 963's reading).
"""
import json
import os
import stat
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_shot_")
os.environ["PROOS_MEDIA_DIR"] = tempfile.mkdtemp(prefix="proos_media_")
from proos import panelsetup as P                                  # noqa: E402
from proos import panelshot as S                                   # noqa: E402
from proos import layouts as L                                     # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


# the box's internal address, read from Core's own routing table (the hassio network's gateway on a real box)
rt = os.path.join(os.environ["PROOS_DATA_DIR"], "route")
with open(rt, "w") as fh:
    fh.write("Iface\tDestination\tGateway\tFlags\tRefCnt\tUse\tMetric\tMask\n"
             "eth0\t00201EAC\t00000000\t0001\t0\t0\t0\t00FEFFFF\n"
             "eth0\t00000000\t01201EAC\t0003\t0\t0\t0\t00000000\n")
check("the internal address is READ from Core's routing table (default gateway) — got %r" % P.internal_ip(rt), P.internal_ip(rt) == "172.30.32.1")
with open(rt + "2", "w") as fh:
    fh.write("Iface\tDestination\tGateway\tFlags\n")
check("  …no default route reads as no address (nothing assumed)", P.internal_ip(rt + "2") == "" and P.internal_ip("/nonexistent") == "")

P.ROUTE_PATH = rt
d1 = P.kiosk_rest()
d2 = P.kiosk_rest()
mode = stat.S_IMODE(os.stat(P.KIOSK_REST_PATH).st_mode)
check("the key is made once, kept in Core's own store readable by Core alone (0600), and the same next time",
      d1.get("token") and d1 == d2 and len(d1["token"]) >= 32 and mode == 0o600 and d1["ip"] == "172.30.32.1" and d1["port"] == 8080)
o = P.kiosk_options(None, 80)
check("the kiosk is told to listen on the internal address only, with the key — never on every address (0.0.0.0)",
      o.get("rest_ip") == "172.30.32.1" and o.get("rest_port") == 8080 and o.get("rest_bearer_token") == d1["token"]
      and o.get("rest_ip") not in ("0.0.0.0", "::"))
P.ROUTE_PATH = rt + "2"
o2 = P.kiosk_options(None, 80)
check("  …and when the address cannot be read, the kiosk's door is left exactly as it is", not any(k.startswith("rest_") for k in o2))
P.ROUTE_PATH = rt

# applying it never writes the key into Core's own set-up record (what ensure_addon returns is saved there)
state = {"options": {"ha_url": "x"}, "version": "1.3.2", "boot": "auto", "state": "started"}


def sup(m, p, b=None, timeout=None):
    if p.endswith("/info"):
        return dict(state)
    if p.endswith("/options") and b and "options" in b:
        state["options"] = b["options"]
    return {}


out = P.ensure_addon(sup, "k", P.kiosk_options(None, 80))
check("applying it names the options that changed — never the key itself — and restarts the kiosk once",
      "rest_bearer_token" in out.get("options", []) and d1["token"] not in json.dumps(out) and out.get("restarted"))

# the picture: a stand-in kiosk that behaves like the real one (read on the box, 963b) — scrot into /media/screenshots,
# and NEVER overwriting: a name that exists gets "_000", "_001" beside it
SD = os.path.join(os.environ["PROOS_MEDIA_DIR"], "screenshots")
os.makedirs(SD, exist_ok=True)
seen = {}


def scrot_post(url, token, body, timeout=15):
    seen.update(url=url, token=token, body=body)
    name = body["filename"]
    p = os.path.join(SD, name)
    n = 0
    while os.path.exists(p):
        p = os.path.join(SD, name[:-4] + "_%03d.jpg" % n)
        n += 1
    with open(p, "wb") as fh:
        fh.write(b"\xff\xd8NEWPICTURE" + name.encode())
    return {"success": True}


with open(os.path.join(SD, "proos-panel.jpg"), "wb") as fh:      # what 1.0.1013 left behind on the box
    fh.write(b"OLD")
os.utime(os.path.join(SD, "proos-panel.jpg"), (1, 1))
with open(os.path.join(SD, "holiday.jpg"), "wb") as fh:          # somebody else's picture in the same folder
    fh.write(b"KEEP")
os.utime(os.path.join(SD, "holiday.jpg"), (1, 1))
r = S.take({"shot": "kiosk"}, door_fn=lambda: d1, post=scrot_post)
check("a kiosk panel's picture is taken NOW: asked on the internal address with the key, under a name made for this request, read back",
      (r.get("jpeg") or b"").startswith(b"\xff\xd8NEWPICTURE") and seen["url"] == "http://172.30.32.1:8080/screenshot"
      and seen["token"] == d1["token"] and seen["body"]["filename"].startswith(S.SHOT_PREFIX) and "/" not in seen["body"]["filename"])
first = seen["body"]["filename"]
time.sleep(0.01)
r2 = S.take({"shot": "kiosk"}, door_fn=lambda: d1, post=scrot_post)
check("  …the next picture has a new name and is the new one (scrot never overwrites, so a reused name would read the old picture)",
      seen["body"]["filename"] != first and (r2.get("jpeg") or b"").endswith(seen["body"]["filename"].encode()))
left = sorted(os.listdir(SD))
check("  …pictures never pile up: each is removed once read, old ones of ours are swept — and nobody else's file is touched — left %r" % left,
      left == ["holiday.jpg"])
r = S.take({"shot": "kiosk"}, door_fn=lambda: d1, post=lambda *a, **k: {"success": True})
check("the app saying yes with no picture arriving is a failure in words, never an old picture — got %r" % r.get("why"),
      "jpeg" not in r and "no new picture" in (r.get("why") or ""))


def boom(*a, **k):
    raise OSError("connection refused")


r = S.take({"shot": "kiosk"}, door_fn=lambda: d1, post=boom)
check("the screen app not answering says so, in words", "did not answer" in (r.get("why") or "") and "jpeg" not in r)
r = S.take({"shot": "kiosk"}, door_fn=lambda: {}, post=scrot_post)
check("no internal address: says Core cannot reach the screen app", "cannot reach" in (r.get("why") or ""))
r = S.take({"shot": ""}, post=scrot_post)
check("a screen with no picture connector says it cannot send one (Pro shows that, not a stand-in)", "cannot send" in (r.get("why") or ""))

L.register("wall", "gflip", "Wall Panel", "kiosk")
L.register("wall", "poe1", "Wall Panel", "telnet")
check("a screen says which picture connector it has when it registers; an unknown one is refused",
      L.screen("gflip").get("shot") == "kiosk" and L.screen("poe1").get("shot") == "" and L.summary()["screens"]["gflip"]["shot"] == "kiosk")

SRV = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
i = SRV.find('if parts == ["panels", "shot"]:')
seg = SRV[i:i + 1400]
check("READ: GET /panels/shot is installer-only, takes a new picture, answers the JPEG or {why}",
      i > 0 and 'is_admin' in seg and "_pshot.take(" in seg and '"image/jpeg"' in seg and '"why"' in seg)
check("READ: the register route passes the screen's picture connector", '_layouts.register(b.get("kind"), b.get("screen"), b.get("name") or "",' in SRV
      and 'b.get("shot") or ""' in SRV)
check("READ: the key is cleared with the panel's login on a reset (the next pass makes a new one)", '"kiosk_rest.json",' in SRV)
DASH = open(os.path.join(HERE, "..", "apps", "dashboard.html"), encoding="utf-8").read()
check("READ: the panel page says it is the box's own kiosk (loaded from 127.0.0.1) when it registers",
      "shot:(location.hostname==='127.0.0.1'?'kiosk':'')" in DASH)
ZIP = open(os.path.join(HERE, "..", "zipfiles.txt"), encoding="utf-8").read().split()
check("READ: the module ships", "proos/panelshot.py" in ZIP)

print("\n%d checks passed, %d failed%s" % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

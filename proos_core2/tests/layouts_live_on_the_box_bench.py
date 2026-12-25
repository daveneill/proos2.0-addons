"""LAYOUTS LIVE ON THE BOX — register 960.
Run: python3 tests/layouts_live_on_the_box_bench.py

Dave, 19 Oct 2026: the wall panel is "the same as the app dashboards with support for adding devices and updating
dashboards", locked on the wall and edited from the app or Pro; and ProOS's own PoE touchscreens are coming. A layout
lived only in the browser that made it. DRIVEN: the real proos.layouts against a temporary store; READ (named so): the
routes and the per-site reset list in server.py, and the dashboard's copy-up.
"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_layouts_")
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


W = lambda *ids: [{"uid": "u" + i, "id": i} for i in ids]  # noqa: E731

r = L.resolve("tablet", "ipad-1")
check("an empty box: no layout for any screen (the screen keeps its own until it adopts)", r["pages"] == {} and r["kind"] == "tablet")

# copy up, never overwrite
a = L.adopt("tablet", "ipad-1", {"home": W("lights", "media"), "room_bedroom": W("activities", "lights")})
check("a device's layouts are copied up as its own, and seed its kind's home default — got %r" % a.get("adopted"),
      sorted(a["adopted"]["screen"]) == ["home", "room_bedroom"] and sorted(a["adopted"]["default"]) == ["home", "room_bedroom"])
b = L.adopt("tablet", "ipad-2", {"home": W("weather")})
check("  …a second iPad's copy-up keeps its OWN home, and does NOT replace the default the first one set",
      [w["id"] for w in L.resolve("tablet", "ipad-2")["pages"]["home"]] == ["weather"]
      and [w["id"] for w in L.load()["default"]["tablet"]["home"]] == ["lights", "media"]
      and b["adopted"]["default"] == [])
L.adopt("tablet", "ipad-1", {"home": W("camera")})
check("  …adopting again never overwrites what the box holds", [w["id"] for w in L.resolve("tablet", "ipad-1")["pages"]["home"]] == ["lights", "media"])

# a new screen of a kind takes the kind's default; a screen's own layout wins
r = L.resolve("tablet", "kitchen-poe")
check("a NEW screen of a kind (a PoE panel plugged in) shows that kind's home default, page by page",
      [w["id"] for w in r["pages"]["home"]] == ["lights", "media"] and r["scopes"]["home"] == "default")
L.save("tablet", "kitchen-poe", "home", W("climate"), "screen", "Kitchen Panel")
r = L.resolve("tablet", "kitchen-poe")
check("  …and its own layout, set from the app or Pro, wins for that page — named", [w["id"] for w in r["pages"]["home"]] == ["climate"]
      and r["scopes"]["home"] == "screen" and r["name"] == "Kitchen Panel" and r["scopes"]["room_bedroom"] == "default")
L.clear("kitchen-poe", "home")
check("  …cleared, it follows the default again", L.resolve("tablet", "kitchen-poe")["scopes"].get("home") == "default")
L.save("tablet", "", "home", W("scenes"), "default")
check("the home default for a kind can be set for every screen of that kind", [w["id"] for w in L.resolve("tablet", "kitchen-poe")["pages"]["home"]] == ["scenes"])
check("  …kinds are separate: a phone is not given the iPad's layout", L.resolve("phone", "phone-1")["pages"] == {})
L.save("tablet", "ipad-1", "home", [], "screen")
check("an EMPTY page is a layout somebody chose (register 440) — kept, not treated as missing",
      L.resolve("tablet", "ipad-1")["pages"]["home"] == [] and L.resolve("tablet", "ipad-1")["scopes"]["home"] == "screen")

# bounded, never raises
big = [{"uid": "x", "id": "device", "blob": "y" * 5000}] + W(*[str(i) for i in range(60)])
L.save("tablet", "ipad-1", "room_study", big, "screen")
got = L.resolve("tablet", "ipad-1")["pages"]["room_study"]
check("bounded: an oversized widget record is dropped, and a page holds at most %d" % L.MAX_WIDGETS, len(got) == L.MAX_WIDGETS and all(w["id"] != "device" for w in got))
check("a page name that is not the dashboard's own (home / room_<id>) is refused", "error" in L.save("tablet", "ipad-1", "../etc", W("a")))
check("an unknown kind is refused", "error" in L.save("toaster", "ipad-1", "home", W("a")))
with open(L.STORE, "w") as fh:
    fh.write("{not json")
check("a damaged store reads as empty and never raises", L.resolve("tablet", "ipad-1")["pages"] == {})

# register 962: wall panels are their own kind; a page no wall layout holds falls back to the iPad's
with open(L.STORE, "w") as fh:
    fh.write("{}")
L.save("tablet", "", "room_bedroom", W("lights", "media"), "default")
r = L.resolve("wall", "gflip")
check("962: a wall panel with nothing of its own draws the iPad layout for a room (the installer's tablet layout, 937)",
      [w["id"] for w in r["pages"]["room_bedroom"]] == ["lights", "media"] and r["scopes"]["room_bedroom"] == "fallback")
L.save("wall", "", "room_bedroom", W("lights", "climate"), "default")
check("  …\"All Wall Panels\" (the wall default) wins over the iPad's", [w["id"] for w in L.resolve("wall", "gflip")["pages"]["room_bedroom"]] == ["lights", "climate"])
L.save("wall", "gflip", "room_bedroom", W("camera"), "screen")
check("  …and one panel's own layout wins over all panels'", [w["id"] for w in L.resolve("wall", "gflip")["pages"]["room_bedroom"]] == ["camera"]
      and [w["id"] for w in L.resolve("wall", "kitchen")["pages"]["room_bedroom"]] == ["lights", "climate"])
L.register("wall", "kitchen", "Wall Panel")
L.rename("kitchen", "Kitchen Panel")
L.register("wall", "kitchen", "Wall Panel")
check("a panel registers itself so the app can list it; a name a person gave is never replaced by the panel's own default",
      {k: L.summary()["screens"]["kitchen"][k] for k in ("kind", "name", "pages", "shot")} == {"kind": "wall", "name": "Kitchen Panel", "pages": [], "shot": ""})
# re-pinned 963: the summary now also carries the screen's picture connector ("" — this panel said none); 964: and its
# settings and when it was last seen — the assertion keeps its four fields, compared by name

SRV = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
check("READ: Core answers GET /layouts (resolve, or ?summary=1) and POST /layouts (save / adopt / clear)",
      'if parts == ["layouts"]:' in SRV and "_layouts.resolve(" in SRV and "_layouts.adopt(" in SRV and "_layouts.clear(" in SRV
      and "_layouts.summary()" in SRV)
check("READ: the store is per-site — cleared with room order on an unticked reset (register 143)", '"room_order.json", "layouts.json"' in SRV)
ZIP = open(os.path.join(HERE, "..", "zipfiles.txt"), encoding="utf-8").read().split()
check("READ: the module ships", "proos/layouts.py" in ZIP)
DASH = open(os.path.join(HERE, "..", "apps", "dashboard.html"), encoding="utf-8").read()
check("READ: the dashboard writes each saved layout to the box as this screen's own, and copies its layouts up once per load",
      "_layoutToBox(widgetPageKey(), widgets);   // 960" in DASH and "try{ _layoutsAdopt(); }catch(e){}" in DASH
      and "adopt:byKind[kind]" in DASH)

print("\n%d checks passed, %d failed%s" % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

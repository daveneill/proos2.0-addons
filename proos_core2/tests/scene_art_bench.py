"""A scene's picture: one store, one write, and Remove gives the standard back.
Run: python3 tests/scene_art_bench.py

19 Aug 2026, register 249. Dave, after the photo fix:

    "I want scenes to get the curated pics as standard and then you can choose
     to override them the same way as you can with background art editor …
     as well as having the background as the background of the scene tile so
     its the same in Pro as in dashboard .. mirror the room background editor"

WHAT WAS ACTUALLY BROKEN. A scene had TWO pictures in two stores:
  Pro         read metadata.proos_bg out of the HA scene config
  the Dashboard read Core's per-scene store — where Ask ProOS writes
so a scene the assistant built had a picture on one screen and a dark tile on
the other, and neither app was wrong about its own store.

Core's store is the one place now, and this pins the parts of that which live
in Core:
  · the curated match is the STANDARD — an override is an override, and
    removing it hands the standard back rather than leaving a blank tile
  · POST /scenes/art GENERATES AND STORES NOTHING, exactly as /rooms/art does
    for a room, so the picture can be staged in a preview and abandoned
  · the style strip leads with the photo the scene is already wearing
"""
import io
import json
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))

_TMP = tempfile.mkdtemp()
os.environ["PROOS_DATA_DIR"] = _TMP
from proos import scenephotos                                    # noqa: E402
scenephotos._STORE = os.path.join(_TMP, "scene_photos.json")

SRC = io.open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


def store():
    try:
        return json.load(io.open(scenephotos._STORE, encoding="utf-8"))
    except Exception:
        return {}


# ── 1 · THE CURATED PHOTO IS THE STANDARD; AN OVERRIDE IS AN OVERRIDE ────
EID = "scene.work"
check("a scene with nothing set has NO override to serve",
      EID in scenephotos.load(), False)
check("  …and the standard for its name is the curated 'work' photo",
      scenephotos.match("Work"),
      next(c["url"] for c in scenephotos.CATALOG if c["key"] == "work"))

scenephotos.set_photo(EID, photo="/local/proos_scenes/work.png", name="Work")
check("an override is stored", store()[EID].get("photo"),
      "/local/proos_scenes/work.png")
check("  …alongside the name", store()[EID].get("name"), "Work")

# REMOVE. This is the behaviour Dave asked for in so many words: the curated
# picture is what you get back, not a hole. Storing "" as a picture would make
# every surface draw url('') and call it a choice.
scenephotos.set_photo(EID, photo="")
check("Remove clears the override rather than storing an empty picture",
      "photo" in store().get(EID, {}), False)
check("  …and does NOT take the name with it",
      store()[EID].get("name"), "Work")
check("  …so the scene is back to the curated standard",
      scenephotos.match(store()[EID]["name"]),
      next(c["url"] for c in scenephotos.CATALOG if c["key"] == "work"))
# whitespace is not a picture either
scenephotos.set_photo(EID, photo="   ")
check("  …and neither is a photo of spaces",
      "photo" in store().get(EID, {}), False)

# A name may still be cleared on its own — that is a separate control.
scenephotos.set_photo(EID, name="")
check("clearing the name clears the name and nothing else",
      store().get(EID), {})

# ── 2 · THE STYLE STRIP LEADS WITH THE PHOTO THE SCENE ALREADY WEARS ─────
st = scenephotos.styles_for("Movie Night")
check("the strip's first style is this scene's own match",
      st[0], scenephotos.match("Movie Night"))
check("  …every curated photo is offered", len(st), len(scenephotos.CATALOG))
check("  …and none of them twice", len(set(st)), len(st))
st2 = scenephotos.styles_for("")
check("a nameless scene still gets a full strip",
      (st2[0], len(st2)), (scenephotos.default_url(), len(scenephotos.CATALOG)))
check("  …and it leads with the catch-all, not with whatever is first in the list",
      st2[0], scenephotos.default_url())

# ── 3 · /scenes/art GENERATES AND STORES NOTHING ─────────────────────────
# This is what makes staging possible, and it is the difference between the
# room editor (stage → Save) and what the dashboard used to do (every tap
# wrote). Read the arm out of server.py and prove no write lives in it.
i0 = SRC.find('if parts == ["scenes", "art"]:')
i1 = SRC.find('if parts == ["rooms", "art"]:', i0)
ARM = SRC[i0:i1] if 0 < i0 < i1 else ""
check("the /scenes/art arm was found", len(ARM) > 200, True)
check("  …it never writes the store", "set_photo" in ARM, False)
check("  …nor saves a generated file", "save_generated" in ARM, False)
check("  …it hands the image back as base64", '"b64"' in ARM, True)
check("  …and no image key is answered with a curated one, not an error",
      '"origin": "curated"' in ARM and '"url": _scenephotos.match(' in ARM, True)
# The same shape as the room endpoint it mirrors — if one grows a behaviour
# the other has not, the two editors stop matching.
j0 = SRC.find('if parts == ["rooms", "art"]:')
j1 = SRC.find('import base64 as _b64', j0)
RARM = SRC[j0:j1] if 0 < j0 < j1 else ""
check("the room endpoint it mirrors was found", len(RARM) > 200, True)
check("  …and it answers keyless the same way",
      '"origin": "curated"' in RARM, True)

# ── 4 · THE STYLES ENDPOINT DELEGATES — no second ordering rule ──────────
k0 = SRC.find('if parts == ["scenes", "art", "styles"]:')
k1 = SRC.find('if parts == ["rooms", "identity"]:', k0)
SARM = SRC[k0:k1] if 0 < k0 < k1 else ""
check("the /scenes/art/styles arm was found", len(SARM) > 100, True)
check("  …and it asks scenephotos, rather than ordering the list itself",
      "_scenephotos.styles_for(" in SARM, True)
check("  …with no hand-rolled ordering left behind",
      "for c in _scenephotos.catalog()" in SARM, False)

# ── 5 · REMOVE-THE-OVERRIDE REACHES CORE AS AN EMPTY PHOTO ───────────────
# The route must not run "" through match(), which would answer with the
# catch-all — i.e. Remove would silently set a picture.
m0 = SRC.find('if parts == ["scenes", "photo"]:')
PARM = SRC[m0:SRC.find('if parts == ["scenes", "art"]:', m0)] if m0 > 0 else ""
check("the /scenes/photo arm was found", len(PARM) > 200, True)
check("  …and an empty photo is not sent to the matcher",
      'str(photo).strip() and' in PARM, True)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

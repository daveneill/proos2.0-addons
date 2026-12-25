"""The curated pictures: one list, named defaults, and the wrong ones stay dead.
Run: python3 tests/curated_photos_bench.py

19 Aug 2026, register 248. DAVE'S HOMEOWNER SCENES PAGE:

    "Says it matched a photo of workspace — this is the standard pic"

Nothing had matched wrongly. scenephotos.match("work") found the "work"
entry exactly as written. THE PICTURE BEHIND THE URL HAD CHANGED, months
after the URL was chosen, and no part of this product could tell.

Rendering all of them in a browser found nine that no longer suited their
key, across four separate lists — the scene catalog here, roomart's room
table, the dashboard's own copy of both, and Pro's style strip:

    relax   → a barista holding an espresso portafilter. relax is the
              catch-all, so this was EVERY unmatched scene's photo.
    work    → a corridor through an open-plan interior, no desk
    party   → a plated restaurant dish with wine — that is dinner
    garage  → the same barista photo
    outdoor → a house exterior, not an outdoor living space
    nursery → a living-room corner with a yellow armchair
    laundry → a dead link, no image at all
    kitchen → a real kitchen, but with two people cooking in it — TASTE
    bathroom→ a real bathroom, but a dated one          — TASTE

THE LAST TWO ARE MARKED TASTE ON PURPOSE. I first recorded them as wrong
("two people with a clipboard", "a bare white wall") and they were not; I
judged them from thumbnails. Same for the barista, which went into the
record as "a man handling a rifle". A GLANCE IS NOT A READING — that is
the fault this product exists to prevent, and it got into the fix for it.

WHAT A BENCH CAN AND CANNOT DO HERE.
It CANNOT look at a photograph. Only a person can, and that is written into
the comment at the top of each list. What it CAN do is make sure the nine
that were wrong can never come back, that there is only ONE list of them
left, and that the catch-all is found by NAME — because it used to be
CATALOG[0], a position, so reordering the list would have silently changed
every unmatched scene's photo with nothing to show for it.
"""
import io
import os
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import roomart, scenephotos                          # noqa: E402

ROOT = os.path.join(HERE, "..", "..")
PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


def read(rel):
    return io.open(os.path.join(ROOT, rel), encoding="utf-8").read()


# ── 1 · THE NINE THAT WERE WRONG STAY DEAD ───────────────────────────────
# Every live file, not just the one Dave happened to be looking at. The
# releases/ folder is deliberately excluded: those are frozen archives of
# what shipped, and rewriting history is the opposite of the point.
RETIRED = {
    "1558618666-fcd25c85cd64": "barista + portafilter (was: scene 'relax' — the catch-all — and room 'garage')",
    "1497366216548-37526070297c": "an open-plan corridor, no desk (was: scene 'work' + room 'office')",
    "1529543544282-ea669407fca3": "a plated restaurant dish (was: scene 'party')",
    "1556909114-f6e7ad7d3136": "a kitchen with two people cooking — TASTE (was: room 'kitchen')",
    "1416879595882-3373a0480b5b": "potting soil and seed trays (was: room 'garden')",
    "1558618047-3c7e5e8b0f8b": "a dead link (was: room 'garage/laundry')",
    "1552321554-5fefe8c9ef14": "a dated but real bathroom — TASTE (was: room 'bathroom')",
    "1586023492125-27b2c045efd7": "a living room with a yellow armchair (was: room 'nursery')",
    "1544006659-f0b21884ce1d": "a pair of hands on a laptop (was: a 'desk' variant)",
}
LIVE_FILES = ["core/proos/scenephotos.py", "core/proos/roomart.py",
              "deploy/dashboard.html", "deploy/pro.html"]
_blob = "".join(read(f) for f in LIVE_FILES)
for _pid, _what in sorted(RETIRED.items()):
    check("the %s photo is gone from every live file" % _what,
          _pid in _blob, False)
# …and the check itself can see: put one back and it must fail.
check("  …and this check would notice if one came back",
      any(p in (_blob + "photo-1558618666-fcd25c85cd64") for p in RETIRED),
      True)

# ── 2 · ONE LIST, NOT TWO ────────────────────────────────────────────────
# The dashboard carried its own copy of the SCENE photos. Both copies were
# wrong and both had to be found. It now asks Core (GET /scenes/photos).
_dash = read("deploy/dashboard.html")
check("the dashboard no longer keeps its own scene-photo list",
      "SCENE_PHOTOS" in _dash, False)
check("  …it matches against the list Core serves instead",
      "for(const c of (_sceneCatalog||[]))" in _dash, True)
check("  …and Core serves the keywords that match needs",
      all("keywords" in c for c in scenephotos.catalog()), True)
check("  …and every entry actually has some",
      min(len(c["keywords"]) for c in scenephotos.catalog()) > 0, True)
check("Core serves the catch-all too, so nobody has to guess it",
      '"default": _scenephotos.default_url()' in read("core/server.py"), True)

# ── 3 · THE CATCH-ALL IS FOUND BY NAME, NOT BY POSITION ──────────────────
# DRIVEN: shuffle the catalog under it. A default read as CATALOG[0] moves.
# One read by key does not.
_relax = next(c["url"] for c in scenephotos.CATALOG if c["key"] == "relax")
check("the catch-all is the 'relax' photo", scenephotos.default_url(), _relax)
_orig = list(scenephotos.CATALOG)
try:
    scenephotos.CATALOG[:] = list(reversed(_orig))
    check("reordering the catalog does NOT move the catch-all",
          scenephotos.default_url(), _relax)
    check("  …and an unmatched scene still lands on it",
          scenephotos.match("qqzzx no such mood"), _relax)
finally:
    scenephotos.CATALOG[:] = _orig
check("  …and the catalog was put back", len(scenephotos.CATALOG), len(_orig))

# ── 4 · MATCHING, DRIVEN ─────────────────────────────────────────────────
_by = {c["key"]: c["url"] for c in scenephotos.CATALOG}
check("'work' gets the work photo", scenephotos.match("Work"), _by["work"])
check("'Movie Night' gets the movie photo — first keyword wins",
      scenephotos.match("Movie Night"), _by["movie"])
# The keyword rule is word-START, not "contains". "network" containing "work"
# is exactly the sort of thing that puts a desk lamp on a comms rack.
check("'Network Rack' is NOT a work scene",
      scenephotos.match("Network Rack") == _by["work"], False)
check("a url is handed straight back, never re-matched",
      scenephotos.match("https://example.com/x.jpg"),
      "https://example.com/x.jpg")
check("  …and so is an uploaded /local one",
      scenephotos.match("/local/proos_scenes/a.png"),
      "/local/proos_scenes/a.png")

# ── 5 · TWO DIFFERENT KINDS OF ROOM ARE NOT THE SAME PICTURE ─────────────
# The real bug this found: mdi:desk's first "variant" WAS the living-room
# photo, so a study and a lounge were handed the same background and the
# study never looked like a study.
_kind_photos = {}
for keys, icon, photo in roomart.ROOM_KINDS:
    _kind_photos.setdefault(photo, set()).add(icon)
_shared = {p: i for p, i in _kind_photos.items() if len(i) > 1}
check("no two kinds of room share a curated photo", _shared, {})
_desk = set(roomart.KIND_VARIANTS["mdi:desk"])
_sofa = set(roomart.KIND_VARIANTS["mdi:sofa"]) | {roomart.photo_for("Lounge")}
check("a study's variants are not the living room's", _desk & _sofa, set())
check("  …and there are still several, so two studies differ",
      len(_desk) >= 3, True)
check("every kind still HAS a photo",
      all(p.startswith("https://") for _k, _i, p in roomart.ROOM_KINDS), True)
check("  …and so does a room whose name matches nothing",
      roomart.photo_for("Zzz Room"), roomart.DEFAULT_PHOTO)

# ── 6 · THE INSTRUCTION IS IN THE FILE, WHERE THE NEXT EDIT HAPPENS ──────
# Not doctrine in a prompt — a note at the top of each list, because the
# only thing that catches a changed photograph is somebody looking.
for _f in ("core/proos/scenephotos.py", "core/proos/roomart.py",
           "deploy/dashboard.html", "deploy/pro.html"):
    check("%s tells the next editor to look at the picture" % _f,
          "A HOSTED URL IS NOT A READING" in read(_f), True)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

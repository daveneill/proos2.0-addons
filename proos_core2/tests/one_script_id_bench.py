"""ONE derivation of a room's script ids — rename-proof, both consumers.
Run: python3 tests/one_script_id_bench.py

STAGE 5 BUILD 2 (16 Aug 2026). The audit's commissioning-integrity find:
the GENERATOR names scripts from the room's IMMUTABLE area_id
(`cluster.area_id or _slug(cluster.area)`), but the fire path the
dashboard uses — controller._script_entity_for(), whose result rides
every activity as `script` and feeds fire_plan() — slugged the room NAME.
Rename "Living Room" to "Theatre Room" and the generator's scripts keep
their area_id names while the dashboard starts firing
script.proos_theatre_room_* — scripts that DO NOT EXIST. The literal
mechanism of a room breaking on rename, silently.

THE RULE: one function — generator.area_slug(cluster) — is the ONLY
derivation. The generator names with it; the controller resolves with
it; the two can no longer disagree.

DRIVEN:
 1. a RENAMED room (area_id != slug(name)): the controller's fire target
    is exactly the generator's script id — keyed on area_id
 2. fire_plan() cancels and fires those same area_id-keyed scripts
 3. a pre-migration room (no area_id): both fall back to the name slug,
    still agreeing
 4. SOURCE PIN: the inline derivation appears nowhere outside
    area_slug() — one home, no copies
"""
import os
import re
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import generator                                    # noqa: E402
from proos.controller import RoomController                    # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


class Src:
    def __init__(self, entity):
        self.entity = entity


class Cluster:
    def __init__(self, area, area_id, sources):
        self.area = area
        self.area_id = area_id
        self.sources = sources

    def label_for(self, src):
        return "Apple TV"


class Act:
    def __init__(self, key, source_eid=None):
        self.key = key
        self.source_eid = source_eid


def ctl(area, cluster):
    c = object.__new__(RoomController)
    c.area = area
    c.cluster = cluster
    c.activities = {}
    return c


# 1 · a renamed room: the fire target is the generator's id, not the name's
renamed = Cluster("Theatre Room", "living_room",
                  [Src("media_player.living_room_apple_tv")])
c = ctl("Theatre Room", renamed)
watch = Act("watch_apple_tv", "media_player.living_room_apple_tv")
check("a RENAMED room fires the generator's area_id-keyed script",
      c._script_entity_for(watch), "script.proos_living_room_watch_apple_tv")
check("  …tv_off keys the same way",
      c._script_entity_for(Act("tv_off")), "script.proos_living_room_tv_off")
check("  …watch_tv too",
      c._script_entity_for(Act("watch_tv")), "script.proos_living_room_watch_tv")

# 2 · fire_plan cancels and fires those same scripts
c.activities = {"watch_apple_tv": watch, "tv_off": Act("tv_off")}
steps = c.fire_plan("script.proos_living_room_watch_apple_tv")
check("fire_plan cancels the OTHER area_id-keyed script and fires the target",
      steps,
      [{"domain": "script", "service": "turn_off",
        "entity_id": "script.proos_living_room_tv_off"},
       {"domain": "script", "service": "turn_on",
        "entity_id": "script.proos_living_room_watch_apple_tv"}])

# 3 · RE-PINNED 13 Sep 2026 (register 440): a room with NO area_id has NO
#     script id — neither side slugs the name any more. A slug of a name is
#     exactly what a rename orphans; the id, or nothing.
legacy = Cluster("Study", "", [Src("media_player.study_apple_tv")])
c2 = ctl("Study", legacy)
check("a room with NO area_id fires nothing — no name slug, either side",
      c2._script_entity_for(Act("watch_apple_tv",
                                "media_player.study_apple_tv")),
      None)

# 4 · the derivation matches generator.room_slug itself, and has ONE home
_rslug = getattr(generator, "room_slug", None)   # absent pre-fix -> red, not a crash
check("generator.room_slug is the one derivation",
      _rslug(renamed) if _rslug else None, "living_room")
check("  …and answers nothing for a room without an id (reg 440)",
      _rslug(legacy) if _rslug else None, "")
gen_src = open(os.path.join(HERE, "..", "proos", "generator.py"),
               encoding="utf-8").read()
ctl_src = open(os.path.join(HERE, "..", "proos", "controller.py"),
               encoding="utf-8").read()
inline = re.findall(r"area_id[\"',) ]*\s+or\s+_slug\(", gen_src)
check("SOURCE PIN: no derivation slugs a name anywhere (reg 440), room_slug() "
      "is the one home, and the controller resolves through it",
      len(inline) == 0 and gen_src.count("def room_slug(") == 1
      and "generator.room_slug(self.cluster)" in ctl_src
      and "_slug(self.area)" not in ctl_src)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

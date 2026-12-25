"""scene_create is a RAIL, not a device expert.
Run: python3 tests/assist_scene_create_bench.py

DAVE'S RULING (18 Aug 2026): "get it working 100% for developer first,
then we can build a filter for installer and Homeowner." The Developer
holds the platform's own tools; ProOS must not sit in front of them
deciding HOW a device works. This tool keeps only what is ProOS's own —
scene ownership, merge safety, companions, the photo, the dashboard
label, the honesty about unplayed music — and stops deciding what may
be in a scene or what a light can do.

WHAT WAS DELETED (and is pinned DEAD here):
 · the media-player refusal — it is what forced the invention of 16 Aug
   (asked for a music-only scene, the tool demanded states, so switches
   got captured)
 · the brightness_pct -> brightness 0-255 conversion — device maths
 · the light-capability stripping and its 'adjusted' report — guessing
   what a device can do, then reporting our own guess

WHAT STANDS (readings and ProOS law, driven here):
 1. a media player is ACCEPTED — this tool does not judge what belongs
 2. attributes are stored EXACTLY as sent — nothing converted, nothing
    stripped, nothing invented
 3. an entity that is not on this box is still refused and NAMED (a
    READING, not a rule): a scene against an invented id does nothing
    forever and nothing downstream would ever say so
 4. only scenes ProOS Assist created may be updated
 5. an update MERGES per attribute; bystanders survive; remove_entities
    drops exactly what it names
 6. a save failure is an error, never a false ok
 7. the model is no longer TOLD our device rules — the doctrine and the
    tool's own description carry no capability law and no 'adjusted'
"""
import os
import sys
import tempfile

os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_sc_")
HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import assist                                        # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


LIVE = {
    "light.desk": {"supported_color_modes": ["brightness"]},
    "light.strip": {"supported_color_modes": ["onoff"]},
    "cover.blind": {},
    "media_player.sonos": {},
}


class Client:
    def __init__(self, existing=None, save_fails=False, registry=None):
        self.saved = None
        self.existing = existing
        self.save_fails = save_fails
        # The scene tool reads the registry to answer two questions: is this
        # scene already on the homeowner's page, and IS THIS NAME ALREADY
        # TAKEN (register 243). Absent here until 19 Aug, so the second
        # could not be driven at all.
        self._registry = registry or []

    def entity_registry(self):
        return list(self._registry)

    def _req(self, method, path, data=None):
        if method == "GET" and path.startswith("/api/states/"):
            e = path.split("/api/states/")[1]
            if e in LIVE:
                return {"entity_id": e, "attributes": LIVE[e]}
            return None
        if method == "GET" and path.startswith("/api/config/scene/config/"):
            return {"entities": dict(self.existing or {})}
        if method == "POST" and path.startswith("/api/config/scene/config/"):
            if self.save_fails:
                raise RuntimeError("storage read-only")
            self.saved = data
            return {}
        return {}


def runner(client):
    r = object.__new__(assist.ToolRunner)
    r.client = client
    r.user = {"id": "t1", "tech": True}
    r.project = None
    r.actions = []
    r.ma = None
    r._audit = lambda *a, **k: None
    r._scene_eid_for_cfg = lambda sid: "scene." + sid       # no reload wait
    r._scene_cfg_id = lambda eid: eid.split("scene.", 1)[-1]
    return r


def create(args, client=None):
    c = client or Client()
    return runner(c).t_scene_create(args), c


# 1 · a media player is ACCEPTED — the refusal that forced invention is dead
out, c = create({"name": "Movie", "states": [
    {"entity_id": "media_player.sonos", "state": "playing"}]})
check("a media player is ACCEPTED — this tool no longer judges what "
      "belongs in a scene",
      out.get("ok"), True)
check("  …and it is saved exactly as sent",
      (c.saved or {}).get("entities", {}).get("media_player.sonos"),
      {"state": "playing"})

# 2 · attributes are stored VERBATIM — no conversion, no invention
out, c = create({"name": "Dinner", "states": [
    {"entity_id": "light.desk", "state": "on",
     "attributes": {"brightness_pct": 30}}]})
ent = (c.saved or {}).get("entities", {}).get("light.desk", {})
check("brightness_pct is stored EXACTLY as sent — no maths in here",
      ent, {"state": "on", "brightness_pct": 30})
check("  …and no brightness key is invented from it",
      "brightness" in ent, False)

# 3 · nothing is stripped by what we think a device can do
out, c = create({"name": "Dinner", "states": [
    {"entity_id": "light.strip", "state": "on",
     "attributes": {"brightness": 128, "rgb_color": [255, 0, 0]}}]})
ent = (c.saved or {}).get("entities", {}).get("light.strip", {})
check("an on/off light keeps everything that was sent — we don't decide "
      "what it can do",
      (ent.get("brightness"), ent.get("rgb_color")), (128, [255, 0, 0]))
check("  …and no 'adjusted' report is manufactured",
      "adjusted" in out, False)

# 4 · the READING stands: an entity not on this box is refused and named
out, c = create({"name": "Dinner", "states": [
    {"entity_id": "light.office_lamp", "state": "on"}]})
check("an entity that is NOT on this box is refused and NAMED",
      "light.office_lamp" in str(out.get("error", "")))
check("  …and nothing was saved", c.saved, None)
check("  …and the refusal orders a READING, not a named ProOS tool",
      ("area_entities" in str(out.get("error", "")),
       "invent" in str(out.get("error", "")).lower()),
      (False, True))

# 5 · only ProOS Assist scenes may be updated
out, c = create({"name": "Dinner", "scene_entity_id": "scene.hand_made",
                 "states": [{"entity_id": "light.desk", "state": "on"}]})
check("updating a scene Assist didn't create is refused",
      "can only update scenes ProOS Assist created" in str(out.get("error", "")))

# 6 · an update merges per attribute; bystanders survive
c = Client(existing={
    "light.desk": {"state": "on", "brightness": 102},
    "cover.blind": {"state": "closed"}})
out, _ = create({"name": "Dinner",
                 "scene_entity_id": "scene.proos_assist_dinner",
                 "states": [{"entity_id": "light.desk", "state": "on"}]},
                client=c)
ents = (c.saved or {}).get("entities", {})
check("re-listing a lamp bare never erases its stored brightness",
      ents.get("light.desk", {}).get("brightness"), 102)
check("  …and the other entity in the scene survives the update",
      ents.get("cover.blind", {}).get("state"), "closed")

# 7 · remove_entities drops exactly what it names
c = Client(existing={
    "light.desk": {"state": "on", "brightness": 102},
    "cover.blind": {"state": "closed"}})
out, _ = create({"name": "Dinner",
                 "scene_entity_id": "scene.proos_assist_dinner",
                 "states": [], "remove_entities": ["cover.blind"]},
                client=c)
ents = (c.saved or {}).get("entities", {})
check("remove_entities drops exactly what it names",
      ("cover.blind" in ents, "light.desk" in ents), (False, True))

# 8 · a save failure is an error, never a false ok
out, c = create({"name": "Dinner", "states": [
    {"entity_id": "light.desk", "state": "on"}]},
    client=Client(save_fails=True))
check("a save failure is an error, never a false ok",
      "couldn't save scene" in str(out.get("error", "")))

# 9 · the model is no longer TOLD our device rules.
# The doctrine is BUILT, not a constant — call the real builder. (First
# draft of this bench looked for a module constant, found none, and the
# two checks below passed against an empty string: a check that cannot
# fail. Caught by running it red.)
SYS = assist._system_doctrine({"id": "t1", "tech": True}, "Home")
# Anchored on the law, not on a tool name: the cut (register 227) took
# the scene choreography out of the prompt, and "scene_apply" with it.
check("the doctrine was actually built and carries its law",
      len(SYS) > 1500 and "NOTHING IS CLAIMED THAT WAS NOT READ" in SYS, True)
check("the doctrine carries NO capability law for the model to obey",
      ("caps.dimmable" in SYS, "can ONLY be on/off" in SYS), (False, False))
check("  …and no 'adjusted' report to relay", "'adjusted'" in SYS, False)
SCHEMA = next((t for t in assist.TOOLS if t["name"] == "scene_create"), {})
BLOB = str(SCHEMA)
check("the tool's own description no longer bans media players",
      "never media_player" in BLOB, False)
# The pin is on the PROMISE, not the word: my own replacement text says
# "nothing is converted", so a bare "converted" search pinned my own
# sentence and stayed red. Pin the old promise itself.
check("  …and no longer promises to convert what it is sent",
      ("accepted and converted" in BLOB, "nothing is converted" in BLOB),
      (False, True))
check("  …and says plainly that it stores attributes as given",
      "exactly as given" in BLOB, True)

# ── 12 · THE DUPLICATE-NAME REPORT WAS BACKED OUT (Dave, 19 Aug 2026) ────
# It reported, honestly, that a new scene's name was already taken — and it
# was 26 more lines inside a 273-line tool that ruling B says must SHRINK to
# a rail over the platform's own scene tool. Dave's ruling on being shown
# that trade: back it out. The duplicate scenes stay a known problem until
# the rail lands, and the "does this already exist" reading belongs in the
# rail, where it serves every tool, not bolted onto this one.
#
# The registry fake below stays: the tool still reads the registry for
# on_scenes_page, and until today nothing drove that at all.
REG = [{"entity_id": "scene.work", "name": None, "original_name": "Work"},
       {"entity_id": "scene.movie", "name": None, "original_name": "Movie"}]
out, c = create({"name": "Work", "states": [
    {"entity_id": "light.desk", "state": "on"}]}, Client(registry=REG))
check("a scene is created whatever else shares its name — nothing refused",
      out.get("ok"), True)
check("  …and NOTHING is claimed about duplicates",
      ("name_already_used_by" in out, "say_this" in out), (False, False))
check("the registry read still answers whether it is on the homeowner's page",
      out.get("on_scenes_page"), False)
out, c = create({"name": "Work", "states": [
    {"entity_id": "light.desk", "state": "on"}]},
    type("Blind", (Client,), {"entity_registry": lambda self: (_ for _ in ()).throw(
        RuntimeError("registry unreachable"))})())
check("a registry we cannot read never blocks the scene",
      (out.get("ok"), "on_scenes_page" in out), (True, False))

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

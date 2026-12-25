"""A ROOM GOES WHERE THE PLATFORM WANTS IT — register 817 (Dave 13 Oct 08:43 "yes"; the read is 815).
Run: python3 tests/room_on_the_device_bench.py

Platform 2026.10.1 (read in helpers/entity_registry.py): an entity with no name of its own stands for its device; a room of its
own on it is a repair, and an edit setting its room or name is REFUSED ("set the area on its device instead"); clearing its room
is allowed. DRIVEN: the real roomplace, roomdevices.rename and Core's start-up tidy, against a stand-in platform that enforces
exactly that rule, in the registry list's own shapes — the ten entities Dave's box flagged among them.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)

from proos import roomplace as R  # noqa: E402
from proos import roomdevices as RD  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


class Platform:
    """The 2026.10.1 rule, as written: a user edit setting area_id or name on an entity that ends with a room of its own,
    a device and no name of its own is refused."""

    def __init__(self, ents, devs):
        self.ents = {e["entity_id"]: dict(e) for e in ents}
        self.devs = {d["id"]: dict(d) for d in devs}
        self.writes = []

    def entity_registry(self):
        return [dict(e) for e in self.ents.values()]

    def device_registry(self):
        return [dict(d) for d in self.devs.values()]

    def _no_own_name(self, e):
        d = self.devs.get(e.get("device_id")) or {}
        return not R.has_own_name(e, [n for n in (d.get("name_by_user"), d.get("name")) if n])

    def set_entity_area(self, eid, area):
        new = dict(self.ents[eid], area_id=area or None)
        if new["area_id"] and new.get("device_id") and self._no_own_name(new):
            raise ValueError("An entity without a name of its own cannot have an area of its own, "
                             "set the area on its device instead")
        self.ents[eid] = new
        self.writes.append(("entity_area", eid, area or None))

    def set_device_area(self, did, area):
        self.devs[did]["area_id"] = area or None
        self.writes.append(("device_area", did, area or None))

    def set_entity_name(self, eid, name):
        new = dict(self.ents[eid], name=name)
        if new.get("area_id") and new.get("device_id") and self._no_own_name(new):
            raise ValueError("An entity without a name of its own cannot have an area of its own, "
                             "set the area on its device instead")
        self.ents[eid] = new
        self.writes.append(("entity_name", eid, name))

    def set_device_name(self, did, name):
        self.devs[did]["name_by_user"] = name
        self.writes.append(("device_name", did, name))

    def flagged(self):
        return sorted(e["entity_id"] for e in self.ents.values()
                      if e.get("area_id") and e.get("device_id") and self._no_own_name(e))


def ent(eid, dev, area=None, name=None, original=None, has_entity_name=True):
    return {"entity_id": eid, "device_id": dev, "area_id": area, "name": name, "original_name": original,
            "has_entity_name": has_entity_name, "entity_category": None, "disabled_by": None}


# Dave's box, 13 Oct 08:19 — the shapes read there: seven with the device in the same room, three with none.
DEVS = [{"id": "d_office", "name": "Office", "area_id": "office"}, {"id": "d_homepod", "name": "Office", "area_id": "office"},
        {"id": "d_btv", "name": "Bedroom TV", "area_id": None}, {"id": "d_fam", "name": "Family Room TV", "area_id": None},
        {"id": "d_marantz", "name": "Marantz SR5014", "area_id": None},
        {"id": "d_avr", "name": "Living AVR", "area_id": "living_room"}]
ENTS = [ent("media_player.office_office", "d_office", "office"), ent("media_player.office_2_office_2", "d_homepod", "office"),
        ent("media_player.bedroom_tv", "d_btv", "bedroom"), ent("media_player.family_room_tv", "d_fam", "family_room"),
        ent("media_player.marantz_sr5014", "d_marantz", "living_room"),
        ent("switch.office_crossfade", "d_office", None, original="Crossfade"),
        ent("media_player.living_avr_zone_2", "d_avr", "kitchen", original="Zone 2")]

# 1 · the platform's test
check("1 · no user name and no original name → no name of its own (the Sonos shape)", R.has_own_name(ent("x", "d")), False)
check("1 · an original name ('Zone 2') or a user name of its own → has one",
      [R.has_own_name(ent("x", "d", original="Zone 2")), R.has_own_name(ent("x", "d", name="Den Speaker"))], [True, True])
check("1 · a user name that is only the device's name (named after the device) → none of its own",
      R.has_own_name(dict(ent("x", "d", name="Office"), next_name_part="device"), ["Office"]), False)

# 2 · the tidy (Core at start) on Dave's shapes
P = Platform(ENTS, DEVS)
check("2 · before: the platform flags exactly the entities carrying a room with no name of their own",
      P.flagged(), ["media_player.bedroom_tv", "media_player.family_room_tv", "media_player.marantz_sr5014",
                    "media_player.office_2_office_2", "media_player.office_office"])
done = R.tidy(P)
check("2 · after: nothing flagged — every repair's cause gone", P.flagged(), [])
check("2 · NOTHING CHANGES ROOM: each device now carries the room its entity had",
      [P.devs[d]["area_id"] for d in ("d_office", "d_homepod", "d_btv", "d_fam", "d_marantz")],
      ["office", "office", "bedroom", "family_room", "living_room"])
check("2 · a device already in the same room is only cleared on the entity — never rewritten",
      [w for w in P.writes if w[1] == "d_office"], [])
check("2 · an entity with a name of its own keeps its own room (an AVR zone in the kitchen)",
      P.ents["media_player.living_avr_zone_2"]["area_id"], "kitchen")
check("2 · each move reported for the Master Log, all done", [len(done), all(r["ok"] for r in done)], [5, True])
check("2 · run again → nothing to do", R.tidy(P), [])

# 3 · placing from Pro
P = Platform([ent("media_player.den", "d_den"), ent("media_player.avr_zone_2", "d_avr", original="Zone 2")],
             [{"id": "d_den", "name": "Den", "area_id": None}, {"id": "d_avr", "name": "Living AVR", "area_id": "living_room"}])
r = R.place(P, "media_player.den", "den")
check("3 · placing a speaker that stands for its device → the DEVICE goes in the room; the platform has nothing to refuse",
      [r["road"], P.devs["d_den"]["area_id"], P.ents["media_player.den"]["area_id"], P.flagged()], ["device", "den", None, []])
r = R.place(P, "media_player.avr_zone_2", "kitchen")
check("3 · placing a control with a name of its own (an AVR zone) → its own room, as before; the AVR stays put",
      [r["road"], P.ents["media_player.avr_zone_2"]["area_id"], P.devs["d_avr"]["area_id"]], ["entity", "kitchen", "living_room"])
r = R.place(P, "media_player.den", None)
check("3 · taking a speaker out of its room → its device leaves the room", [r["road"], P.devs["d_den"]["area_id"]], ["device", None])


class Misjudged(Platform):
    """A shape the test can't see (the platform judges no name, ProOS's read says there is one) — the refusal decides."""

    def _no_own_name(self, e):
        return True


P = Misjudged([ent("media_player.odd", "d_odd", original="Odd")], [{"id": "d_odd", "name": "Odd", "area_id": None}])
r = R.place(P, "media_player.odd", "study")
check("3 · the platform refuses the entity anyway → ProOS follows its own instruction: the device", [r["road"], P.devs["d_odd"]["area_id"]],
      ["device", "study"])

# 4 · renaming on a room page
P = Platform([dict(ent("light.lamp", "d_lamp", "bedroom"), name="Old Lamp")], [{"id": "d_lamp", "name": "Lamp", "area_id": None}])
out = RD.rename(P, "light.lamp", "Reading Lamp")
check("4 · renaming a device's only control: device renamed, the entity's room moved to the device first, then its name dropped "
      "— the platform refuses nothing", [out.get("ok"), P.devs["d_lamp"]["area_id"], P.ents["light.lamp"]["name"], P.flagged()],
      [True, "bedroom", None, []])
P = Platform([ent("light.a", "d_two", "office", name="Strip A", original=None), ent("light.b", "d_two", None, original="B")],
             [{"id": "d_two", "name": "Two Way", "area_id": None}])
out = RD.rename(P, "light.a", "")
check("4 · clearing the name of one control of several that has its own room → said plainly, nothing attempted",
      ["needs a name of its own" in (out.get("error") or ""), P.writes], [True, []])

# 5 · Core's own wiring, lifted from server.py and run
src = open(os.path.join(ROOT, "server.py"), encoding="utf-8").read()
check("5 · Pro's room placement and the player placement both go through roomplace.place",
      ["_rp.place(_client, eid, aid or None)" in src, "_rp.place(_client, eid, area)" in src,
       "_client.set_entity_area(" not in src], [True, True, True])
a, b = src.index("def _rooms_tidy_once():"), src.index("def _reconnect_loop():")
logged = []
ns = {"_client": Platform(ENTS, DEVS), "_journal_mod": type("J", (), {"emit": staticmethod(lambda *x: logged.append(x))})}
exec(src[a:b], ns)
ns["_rooms_tidy_once"]()
check("5 · Core's start-up tidy runs the same tidy and writes each move to the Master Log",
      [len(logged), logged[0][1], ns["_client"].flagged()], [5, "room_tidy", []])
loop = src[b:src.index("\n\n\n", b)]
check("5 · it runs every time Core starts (so a restored backup or a reset box converges too)",
      loop.index("_rooms_tidy_once()") < loop.index("while True"), True)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

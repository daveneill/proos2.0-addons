"""A GROUP OF SPEAKERS HAS ITS OWN VOLUME — THE MAKER'S OWN — register 1592 (stage 3 of 1588).
Run: python3 tests/a_speaker_groups_own_volume_bench.py

Dave 29 Nov 2026 15:47: "with the group volume isnt this handled by sonos not ProOS as we are mirroring what Sonos app does
and using their control". A Sonos group has its own volume control (the one its app's Group slider uses); Core already
speaks to the speaker. So the group's volume is READ from and SET through the speaker's own group control — Core never
adds the rooms up itself for a make that has one.
DRIVEN: proos.speakergroup with a stood-in speaker in the shape the library gives (sp.group.volume / .mute /
.set_relative_volume / .members). A real group on his box is a MANUAL GATE.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))

from proos import speakergroup as G  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  %s — got %r, wanted %r" % (name, got, want))


class Room:
    def __init__(self, name, uid, vol, visible=True, mute=False):
        self.player_name, self.uid, self.volume, self.is_visible, self.mute = name, uid, vol, visible, mute


class Group:
    def __init__(self, rooms):
        self.members = set(rooms)
        self.coordinator = rooms[0]
        self._mute = False
        self.asked = []

    @property
    def volume(self):
        self.asked.append("read")
        vis = [m for m in self.members if m.is_visible]
        return int(round(sum(m.volume for m in vis) / float(len(vis))))

    @volume.setter
    def volume(self, v):
        self.asked.append(("set", v))
        d = v - self.volume
        for m in self.members:
            m.volume = max(0, min(100, m.volume + d))

    @property
    def mute(self):
        return self._mute

    @mute.setter
    def mute(self, on):
        self.asked.append(("mute", on))
        self._mute = on

    def set_relative_volume(self, d):
        self.asked.append(("step", d))
        for m in self.members:
            m.volume = max(0, min(100, m.volume + d))
        return self.volume


class Sp:
    def __init__(self, group):
        self.group = group


office, bed, sub = Room("Office", "RINCON_A", 10), Room("Bedroom", "RINCON_B", 30), Room("Sub", "RINCON_S", 0, visible=False)
g = Group([office, bed, sub])
sp = Sp(g)

r = G.read(sp)
check("the group's volume is the speaker's own answer (20), not Core's sum", r.get("volume"), 20)
check("…and it says so: ok, grouped, the maker's own control", (r.get("ok"), r.get("grouped"), r.get("by")), (True, True, "speaker"))
check("each room in the group is listed with its own volume, the leader first",
      [(x["name"], x["volume"]) for x in r["rooms"]], [("Office", 10), ("Bedroom", 30)])
check("a hidden member (a sub, a surround) is not a room", "Sub" in [x["name"] for x in r["rooms"]], False)
check("each room carries the speaker's own id, so the page can match it to its card", [x["uid"] for x in r["rooms"]], ["RINCON_A", "RINCON_B"])

r = G.step(sp, 1)
check("+ is asked of the speaker's own group control, as one step", ("step", 1) in g.asked, True)
check("…and the answer is the group's new volume, read back", r.get("volume"), 21)
check("…every room moved together, their difference kept", (office.volume, bed.volume), (11, 31))
r = G.step(sp, -1)
check("− the same way", (r.get("volume"), office.volume, bed.volume), (20, 10, 30))
check("a step is one point at most a press — a wild number is refused", G.step(sp, 40).get("ok"), False)

r = G.set_volume(sp, 35)
check("a slide sets the group's volume through the same control", ("set", 35) in g.asked and r.get("volume") == 35, True)
check("…never outside 0–100", (G.set_volume(sp, 140).get("ok"), G.set_volume(sp, -3).get("ok")), (False, False))
check("…and not a word", G.set_volume(sp, "loud").get("ok"), False)

r = G.set_mute(sp, True)
check("mute is the group's own", (("mute", True) in g.asked, r.get("muted")), (True, True))

solo = Sp(Group([Room("Study", "RINCON_C", 44)]))
r = G.read(solo)
check("a speaker on its own: not grouped, its own volume", (r.get("grouped"), r.get("volume"), len(r["rooms"])), (False, 44, 1))


class NoGroup:
    pass


r = G.read(NoGroup())
check("a make with no group control of its own says so plainly — never a made-up number",
      (r.get("ok"), "volume" in r, bool(r.get("reason"))), (False, False, True))
check("…and a step or a set on it is refused, not pretended", (G.step(NoGroup(), 1).get("ok"), G.set_volume(NoGroup(), 20).get("ok")), (False, False))


class Dead:
    @property
    def group(self):
        raise OSError("timed out")


r = G.read(Dead())
check("a speaker that doesn't answer: not ok, with the reason — never a guessed volume", (r.get("ok"), "timed out" in r.get("reason", "")), (False, True))

# the server asks through it, for every signed-in person, and never adds rooms up itself
src = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
check("Core answers GET /speakers/group/volume", 'parts == ["speakers", "group", "volume"]' in src and src.count('parts == ["speakers", "group", "volume"]') == 2, True)
check("…through the speaker (for_speaker), read by proos.speakergroup", "_sg.read(_sp)" in src and "_sg.step(_sp" in src and "_sg.set_volume(_sp" in src and "_sg.set_mute(_sp" in src, True)

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

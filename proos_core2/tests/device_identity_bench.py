"""A speaker is told WHAT IT IS, so nobody has to guess from its name.
Run: python3 tests/device_identity_bench.py

19 Aug 2026, register 246. DAVE'S OWN HOMEOWNER APP, tonight:

    Dave: whats in the office
    ProOS: The Office has two HomePod speakers set up:
           - **Office** (HomePod)  - **HomePod**

    Dave: I thought it was sonos in the office
    ProOS: From its technical attributes it looks like a HomePod, but if
           you're telling me it's actually a Sonos… what do you actually
           have in here?

    Dave: yes
    ProOS: so the Office has a Sonos speaker, but the system is showing it
           with HomePod-like characteristics.

**IT NEVER WENT AND LOOKED.** It agreed with him and invented
"HomePod-like characteristics" to explain a clash that did not exist.

THE BOX SAYS, PLAINLY, IN ONE READ:

    media_player.office_office    platform: sonos   unique_id: RINCON_…
    media_player.office_2_office_2 platform: apple_tv  name: "HomePod"

And ProOS's OWN committed record already holds it:
    meta["media_player.office_office"]["integration"] == "sonos"

A plain Claude session with the platform's MCP answered the same question
correctly on the first try — because `ha_get_entity` hands over
`platform: sonos`. **Ours had the identical reading and withheld it**,
leaving a friendly name as the only clue — and the OTHER speaker in that
room is literally called "HomePod".

THIS MATTERS MOST AT THE TIER THAT CANNOT CHECK. A homeowner holds no
platform tools at all: if ProOS does not say what a device is, nobody can.
Dave sells this to people who paid for a Sonos.

DRIVEN — both places a room's devices are described to the model:
 1. rooms_overview's members
 2. _room_contents, the inventory for the room the person is standing in
"""
import os
import sys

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


# Dave's Office, as his box actually holds it.
OFFICE = {
    "area_id": "office", "name": "Office", "kind": "music", "committed": True,
    "display": None, "sources": [], "tvaudio": None,
    "audio": ["media_player.office_office", "media_player.office_2_office_2"],
    "speakers": ["media_player.office_office", "media_player.office_2_office_2"],
    "meta": {"media_player.office_office": {"integration": "sonos",
                                            "tier": "certified"},
             "media_player.office_2_office_2": {"integration": "apple_tv",
                                                "tier": "compatible"}},
}
# A room commissioned before meta was kept — the reading is simply absent.
BARE = {"area_id": "den", "name": "Den", "kind": "music", "committed": True,
        "audio": ["media_player.den"], "speakers": [], "meta": {}}
PROJECT = {"areas": {"office": OFFICE, "den": BARE}}


class Project:
    def load(self):
        return PROJECT


class Client:
    def area_registry(self):
        return [{"area_id": "office", "name": "Office"},
                {"area_id": "den", "name": "Den"}]

    def snapshot(self, ids):
        # The friendly names his box really serves — note the trap.
        n = {"media_player.office_office": "Office",
             "media_player.office_2_office_2": "HomePod",
             "media_player.den": "Den"}
        return {e: {"attributes": {"friendly_name": n.get(e)}} for e in ids}


def runner():
    r = object.__new__(assist.ToolRunner)
    r.client = Client()
    r.project = Project()
    r.user = {"id": "h"}
    r.ma = None
    return r


# ── 1 · rooms_overview ───────────────────────────────────────────────────
rooms = runner().t_rooms_overview({})["rooms"]
office = next(r for r in rooms if r["area_id"] == "office")
byid = {m["entity_id"]: m for m in office["members"]}
check("the Sonos is named as a Sonos",
      byid["media_player.office_office"].get("integration"), "sonos")
check("  …and the HomePod beside it as Apple's",
      byid["media_player.office_2_office_2"].get("integration"), "apple_tv")
# THE FAULT ITSELF: the friendly name is the ONLY other clue, and one of
# these two is called "HomePod". Without the integration they are
# indistinguishable, which is exactly how a Sonos got called a HomePod.
check("the two speakers can no longer be mistaken for each other",
      byid["media_player.office_office"]["integration"]
      != byid["media_player.office_2_office_2"]["integration"], True)
den = next(r for r in rooms if r["area_id"] == "den")
check("a room commissioned without that reading CLAIMS NOTHING",
      "integration" in den["members"][0], False)
check("  …and is still listed, with what IS known",
      (den["members"][0]["entity_id"], den["members"][0]["role"]),
      ("media_player.den", "speaker"))

# ── 2 · the room the person is standing in ───────────────────────────────
inv = assist._room_contents(Client(), Project(), "office")
check("the standing-room inventory was built", bool(inv), True)
got = {d["name"]: d for d in (inv or [])}
check("the speaker called \"Office\" is reported as a sonos",
      got.get("Office", {}).get("integration"), "sonos")
check("  …and the one called \"HomePod\" as apple_tv",
      got.get("HomePod", {}).get("integration"), "apple_tv")
check("  …so the NAME is no longer the only thing to go on",
      len({d.get("integration") for d in (inv or [])
           if d.get("integration")}), 2)
inv_den = assist._room_contents(Client(), Project(), "den")
check("a room with no such reading still answers, claiming nothing",
      [("integration" in d) for d in (inv_den or [])], [False])

# ── 3 · the reading is PASSED ON, never composed ─────────────────────────
# ProOS must not translate "sonos" into a brand of its own choosing, or
# guess one from a name. It hands over the word the commissioned record
# holds, or it says nothing at all.
SRC = open(os.path.join(HERE, "..", "proos", "assist.py"),
           encoding="utf-8").read()
check("the integration is read from the COMMITTED record, both places",
      SRC.count('.get("integration")'), 2)
# My first spelling of the next check searched the whole FILE for the words
# "Sonos" and "HomePod" — and found them, in comments and in a habit
# example. Comments are records, not served words; the check was measuring
# letters again. DRIVEN instead: rename the devices to something absurd and
# the reported integration must not move a millimetre, because it comes
# from the commissioned record and nothing else.


class Liar(Client):
    def snapshot(self, ids):
        return {e: {"attributes": {"friendly_name": "HomePod"}} for e in ids}


_lied = assist._room_contents(Liar(), Project(), "office")
check("calling BOTH speakers 'HomePod' does not make either one a HomePod",
      sorted(d.get("integration") for d in (_lied or [])),
      ["apple_tv", "sonos"])
check("  …the name is reported as given, the identity is not taken from it",
      sorted({d["name"] for d in (_lied or [])}), ["HomePod"])

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

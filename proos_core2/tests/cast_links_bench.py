"""
Cast links — run: python3 tests/cast_links_bench.py

Register 1059 (ruling 1, Dave 28 Oct 14:17: the Shield's Cast side is linked once by the installer in Pro, never assumed;
22:04 "Go", the Cast Side line on the Shield's row).

DRIVEN: the real proos/castlinks.py against a temp data folder and a registry shaped like Dave's box (three Shields, each
as an Android TV Remote device and a separate Cast device). Nothing is linked until Link is pressed; a suggestion is only
ever one exact maker/model/name/room match; a link between anything the registry doesn't hold is refused; one Cast
player belongs to one box; Unlink undoes it. The last block is a WIRING pin on server.py (source check, named as such).
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
DATA = tempfile.mkdtemp()
os.environ["PROOS_DATA_DIR"] = DATA
from proos import castlinks                               # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


def dev(i, name, area, mac=False):
    return {"id": i, "name": name, "manufacturer": "NVIDIA", "model": "SHIELD Android TV", "area_id": area,
            "connections": [["mac", "x"]] if mac else []}


DEVS = [dev("c_br", "Bedroom Shield", "bedroom"), dev("r_br", "Bedroom Shield", "bedroom", True),
        dev("c_fr", "Family Room Shield ", "family_room"), dev("r_fr", "Family Room Shield ", "family_room", True),
        dev("c_lr", "Living Room Shield", "living_room"), dev("r_lr", "Living Room Shield", "living_room", True),
        dev("c_x", "Kitchen Speaker", "kitchen"), {"id": "tv", "name": "Bedroom TV", "manufacturer": "Samsung", "model": "QA65", "area_id": "bedroom"}]
ENTS = [{"entity_id": "media_player.bedroom_shield", "platform": "cast", "device_id": "c_br"},
        {"entity_id": "media_player.bedroom_shield_2", "platform": "androidtv_remote", "device_id": "r_br"},
        {"entity_id": "remote.bedroom_shield", "platform": "androidtv_remote", "device_id": "r_br"},
        {"entity_id": "media_player.family_room_shield", "platform": "cast", "device_id": "c_fr"},
        {"entity_id": "media_player.family_room_shield_2", "platform": "androidtv_remote", "device_id": "r_fr"},
        {"entity_id": "media_player.living_room_shield", "platform": "cast", "device_id": "c_lr"},
        {"entity_id": "media_player.living_room_shield_2", "platform": "androidtv_remote", "device_id": "r_lr"},
        {"entity_id": "media_player.kitchen_speaker", "platform": "cast", "device_id": "c_x"},
        {"entity_id": "media_player.bedroom_tv", "platform": "samsungtv_smart", "device_id": "tv"}]
STATES = [{"entity_id": e["entity_id"], "attributes": {"friendly_name": e["entity_id"].split(".")[1].replace("_", " ").title()}} for e in ENTS]
BR, BRC = "media_player.bedroom_shield_2", "media_player.bedroom_shield"
FR, FRC = "media_player.family_room_shield_2", "media_player.family_room_shield"


def seen():
    return castlinks.devices(ENTS, DEVS, STATES)


def box(d, e):
    return next(x for x in d["boxes"] if x["entity_id"] == e)


# 1. what the registry holds: the remote halves are the boxes, the Cast halves the players; the remote. entity is not a box
d = seen()
check("the three Shields' remote halves are the boxes (never the remote. entity, never the TV)",
      sorted(x["entity_id"] for x in d["boxes"]) == sorted([BR, FR, "media_player.living_room_shield_2"]))
check("every Cast player in the house is offered, with its room",
      {x["entity_id"]: x["area"] for x in d["cast_players"]}[BRC] == "bedroom" and len(d["cast_players"]) == 4)

# 2. nothing is linked until the installer links it — a match is a suggestion, said as one
check("nothing is linked to start with", castlinks.links() == {} and all("cast" not in x for x in d["boxes"]))
check("the Cast player with the same maker, model, name and room is SUGGESTED for its Shield", box(d, BR)["suggested"] == BRC)
check("a trailing space in a name doesn't stop the suggestion", box(d, FR)["suggested"] == FRC)
check("the dashboard's question — which Cast is this box's — answers none before a link", castlinks.cast_for(BR) is None)
DEVS2 = DEVS + [dev("c_br2", "Bedroom Shield", "bedroom")]
ENTS2 = ENTS + [{"entity_id": "media_player.bedroom_shield_x", "platform": "cast", "device_id": "c_br2"}]
check("two equal matches suggest nothing (it would be a guess)", box(castlinks.devices(ENTS2, DEVS2, STATES), BR)["suggested"] is None)

# 3. Link: records who and when; refuses anything the registry doesn't hold; one Cast player per box
boxes = [x["entity_id"] for x in d["boxes"]]
casts = [x["entity_id"] for x in d["cast_players"]]
r = castlinks.link(BR, BRC, "Dave", boxes, casts)
check("Link records the Cast player, who linked it and when", r.get("ok") and r["link"]["cast"] == BRC and r["link"]["by"] == "Dave" and r["link"]["at"] > 0)
check("…and the Shield page can now ask for it", castlinks.cast_for(BR) == BRC)
d = seen()
check("a linked box says who linked it and suggests nothing more", box(d, BR)["cast"] == BRC and box(d, BR)["by"] == "Dave" and box(d, BR)["suggested"] is None)
check("the linked Cast player says which box has it", next(x for x in d["cast_players"] if x["entity_id"] == BRC)["linked_to"] == BR)
check("the same Cast player can't be linked to a second box", "error" in castlinks.link(FR, BRC, "Dave", boxes, casts))
check("a Cast player the registry doesn't hold is refused", "error" in castlinks.link(FR, "media_player.made_up", "Dave", boxes, casts))
check("a box that isn't an Android TV box is refused", "error" in castlinks.link("media_player.bedroom_tv", FRC, "Dave", boxes, casts))
check("the installer may link a player ProOS didn't suggest (their call, recorded as theirs)",
      castlinks.link(FR, "media_player.kitchen_speaker", "Dave", boxes, casts).get("ok") and castlinks.cast_for(FR) == "media_player.kitchen_speaker")

# 4. Unlink undoes it; the store is its own file
check("Unlink undoes a link", castlinks.unlink(FR).get("ok") and castlinks.cast_for(FR) is None)
check("unlinking a box that isn't linked says so", "error" in castlinks.unlink(FR))
check("after Unlink the suggestion comes back", box(seen(), FR)["suggested"] == FRC)
check("the store is cast_links.json", os.path.exists(os.path.join(DATA, "cast_links.json")))

# 5. WIRING pin (source check): routes, installer-only changes, the link is checked against the registry
src = open(os.path.join(os.path.dirname(__file__), "..", "server.py"), encoding="utf-8").read()
seg = src[src.index("# ── REGISTER 1059: CAST LINKS (change)"):]
seg = seg[:seg.index("# ── REGISTER 1053: THE LIVE TV PAGE SENDS A CHANNEL")]
check("wiring: changes need the installer or owner", 'return self._send(403, {"error": "tech access required"})' in seg)
check("wiring: a link is checked against what the registry holds", "seen = _cast_devices()" in seg and "_castlinks.link(" in seg)
check("wiring: the reading route serves the boxes and players", 'if parts == ["cast_links"]:' in src and "return self._send(200, _cast_devices())" in src)
check("wiring: the store goes on a factory reset", '"cast_links.json",' in src)
zf = open(os.path.join(os.path.dirname(__file__), "..", "zipfiles.txt"), encoding="utf-8").read().split()
check("wiring: the module ships in the zip", "proos/castlinks.py" in zf)

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

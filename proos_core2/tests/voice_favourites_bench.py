"""FAVOURITES AND THE SPEAKER'S OWN PLAYLISTS AS INSTANT SENTENCES — register 855 (the Assist plan, build 3).
Run: python3 tests/voice_favourites_bench.py

DRIVEN: the real voicefavs module with the platform's browser stood in by the shapes read from Dave's Office Sonos (13 Oct:
the favourites folders, FV:2 items, the SQ: playlists), the platform's automation store and the proos_voice event. Seen working
is "play bec's top 100 in the office" from Dave with the time read from Core's log — a MANUAL GATE.
"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_vf_"))

from proos import voicefavs as V  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


check("1 · spoken forms: the whole name, and the short form before ' - ', ' | ' or ' ('",
      [V.speakable_name("Bec’s Top 100"), V.speakable_name("Chill House 2026 - Summer Vibes 2026 🌴🌊 | Chill Hits")[1], V.speakable_name("Light rain - 10 hours")],
      [["bec's top 100"], "chill house 2026", ["light rain - 10 hours", "light rain"]])
s = V.fav_sentences("Office", "Bec’s Top 100")
check("1 · sentences: play/put on … in the office, … on the office speaker(s); NOT the bare 'the office …' form (an app could share the name)",
      ["(play|put on) bec's top 100 in [the] office" in s, "(play|put on) bec's top 100 on [the] office speaker[s]" in s, any(x.startswith("[the] office") for x in s)],
      [True, True, False])
BOX = {
    ("favorites", ""): {"children": [{"title": "Playlists", "media_content_type": "favorites_folder", "media_content_id": "object.container.playlistContainer", "can_play": False, "can_expand": True},
                                      {"title": "Radio", "media_content_type": "favorites_folder", "media_content_id": "object.item.audioItem.audioBroadcast", "can_play": False, "can_expand": True}]},
    ("favorites_folder", "object.container.playlistContainer"): {"children": [{"title": "Bec’s Top 100", "media_content_type": "favorite_item_id", "media_content_id": "FV:2/16", "can_play": True},
                                                                                {"title": "Deep House 2024", "media_content_type": "favorite_item_id", "media_content_id": "FV:2/24", "can_play": True}]},
    ("favorites_folder", "object.item.audioItem.audioBroadcast"): {"children": [{"title": "Triple M", "media_content_type": "favorite_item_id", "media_content_id": "FV:2/3", "can_play": True}]},
    ("playlist", "SQ:"): {"children": [{"title": "Dave’s Tunes", "media_content_type": "playlist", "media_content_id": "SQ:2", "can_play": True}]},
}
ASKED = []


def ws(msg_type, **f):
    ASKED.append(f.get("entity_id"))
    return BOX.get((f.get("media_content_type"), f.get("media_content_id")), {})


favs = V.read_favourites(ws, "media_player.office_office", "sonos")
check("2 · a Sonos: its favourites (folders opened) and its own playlists, as the platform lists them",
      [(f["name"], f["media_content_type"], f["media_content_id"]) for f in favs],
      [("Bec’s Top 100", "favorite_item_id", "FV:2/16"), ("Deep House 2024", "favorite_item_id", "FV:2/24"), ("Triple M", "favorite_item_id", "FV:2/3"),
       ("Dave’s Tunes", "playlist", "Dave’s Tunes")])
check("2 · the speaker's own playlist is played BY ITS NAME with type playlist (the platform's rule, 831)", favs[-1]["media_content_id"], "Dave’s Tunes")
check("2 · a HEOS: favourites only (no SQ: list asked for)", [f["name"] for f in V.read_favourites(ws, "media_player.marantz", "heos")], ["Bec’s Top 100", "Deep House 2024", "Triple M"])
cfg = V.voice_favs_config([("office", "Office", [("media_player.office_office", favs)]), ("study", "Study", [("media_player.study", [])])])
check("3 · one trigger per (room, favourite); a room with none writes none; the event carries the speaker and the platform's own item",
      [len(cfg["triggers"]), cfg["variables"]["said"]["office|1"]],
      [4, {"say": "Office, Bec’s Top 100.", "area": "office", "entity_id": "media_player.office_office", "name": "Bec’s Top 100",
           "media_content_id": "FV:2/16", "media_content_type": "favorite_item_id", "room": "Office"}])
check("3 · the action is the platform's own event plus the reply set at once", [cfg["actions"][0]["event"], cfg["actions"][0]["event_data"]["kind"], "set_conversation_response" in cfg["actions"][1]],
      ["proos_voice", "favourite", True])
STORE = {}


class Client:
    def area_registry(self):
        return [{"area_id": "office", "name": "Office"}]

    def _req(self, method, path, body=None):
        if method == "GET":
            if path in STORE:
                return STORE[path]
            raise RuntimeError("HTTP 404")
        if method == "POST":
            STORE[path] = json.loads(json.dumps(body))
        if method == "DELETE":
            STORE.pop(path, None)
        return {}

    def call_service(self, domain, service, entity_id, data=None):
        CALLS.append((domain, service, entity_id, data))


CALLS = []
PROJ = {"areas": {"office": {"area_id": "office", "name": "Office", "audio": ["media_player.office_office"], "committed": False},
                  "bedroom": {"area_id": "bedroom", "name": "Bedroom", "display": "media_player.bedroom_tv"}}}
r = V.voice_favs(Client(), ws, PROJ, platform_of=lambda e: "sonos")
check("4 · written for the room's speakers from its record — committed or not (an assigned room is controllable) — a room with no speaker skipped",
      [r["action"], r["favourites"]], ["written", 4])
check("4 · unchanged the second time", V.voice_favs(Client(), ws, PROJ, platform_of=lambda e: "sonos")["action"], "unchanged")
res = V.handle(Client(), cfg["variables"]["said"]["office|1"] | {"kind": "favourite"})
check("5 · the event's act is the platform's own play of what it listed — the same play the Favourites tab makes",
      [CALLS[-1], res["ok"]], [("media_player", "play_media", "media_player.office_office", {"media_content_id": "FV:2/16", "media_content_type": "favorite_item_id"}), True])
check("5 · an event naming no speaker is refused in words", "named no speaker" in V.handle(Client(), {"kind": "favourite"}).get("error", ""), True)
src = open(os.path.join(ROOT, "server.py"), encoding="utf-8").read()
check("6 · Core routes a favourite event to the platform's play, writes the sentences at start and on commit, and the module ships",
      ['if data.get("kind") == "favourite":' in src, src.count("_voice_favs_write(") == 3, "proos/voicefavs.py" in open(os.path.join(ROOT, "zipfiles.txt")).read()], [True, True, True])
print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

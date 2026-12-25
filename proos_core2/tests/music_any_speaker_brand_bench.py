"""MUSIC BY NAME ON ANY SPEAKER BRAND — stage 6 of the planned build (16 Oct 2026, register 896).
Run: python3 tests/music_any_speaker_brand_bench.py

Josh plays "Adele in the study" whatever the speaker is. ProOS had roads for Sonos and HEOS (their own services) and
Music Assistant; any other brand answered "no music speaker in that room". The platform already has the mechanism —
media_player.search_media, answered by the speaker's own integration — so ProOS uses it (the law: use the platform)
and adds only the commissioned room's speaker, the same choosing rules as every other road, and the check.

DRIVEN: Core's real Assist tool (t_music_search_play) with the platform stood in — a Study whose commissioned speaker is
a WiiM (linkplay), whose search answers as the platform's does ({service_response: {eid: {version, result}}}), and a
Den whose speaker's integration refuses search with the platform's own words. Seen working on the box: register 896.
  1  an exact artist plays — the artist, not the top result — through the platform's play_media with the item's own id
  2  the reply is the room's shape ("Study, Adele.") and the play is checked after (taken, verified later)
  3  several exact titles of different kinds are ASKED about, and the answer plays the one chosen
  4  only words carried in a title → the first title carrying them; nothing → said, naming the speaker searched
  5  a speaker whose integration can't search: said honestly — never "no music speaker"
  6  an uncommissioned room is never searched (the commissioned room decides which speaker is the room's)
  7  the home's service order: saved from Pro, read first, cleared back to the add-on option
"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_anybrand_")

from proos import assist as A  # noqa: E402
from proos import musicsearch as MS  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


CATALOGUE = [
    {"title": "Adele", "media_class": "artist", "media_content_type": "music", "media_content_id": "wiim://artist/adele", "can_play": True},
    {"title": "Adele Live 2016", "media_class": "album", "media_content_type": "music", "media_content_id": "wiim://album/adele-live", "can_play": True},
    {"title": "Hello", "media_class": "track", "media_content_type": "music", "media_content_id": "wiim://track/hello", "can_play": True},
    {"title": "Hello", "media_class": "album", "media_content_type": "music", "media_content_id": "wiim://album/hello", "can_play": True},
    {"title": "Smooth Jazz Evening", "media_class": "playlist", "media_content_type": "playlist", "media_content_id": "wiim://pl/sj", "can_play": True},
    {"title": "Not Playable", "media_class": "track", "media_content_type": "music", "media_content_id": "wiim://x", "can_play": False},
]


class Box:
    def __init__(self):
        self.calls = []

    def area_registry(self):
        return [{"area_id": "study", "name": "Study"}, {"area_id": "den", "name": "Den"}, {"area_id": "loft", "name": "Loft"}]

    def device_registry(self):
        return [{"id": "dw", "area_id": "study"}, {"id": "dd", "area_id": "den"}, {"id": "dl", "area_id": "loft"}]

    def entity_registry(self):
        return [{"entity_id": "media_player.study_wiim", "platform": "linkplay", "device_id": "dw"},
                {"entity_id": "media_player.den_receiver", "platform": "marantz", "device_id": "dd"},
                {"entity_id": "media_player.loft_wiim", "platform": "linkplay", "device_id": "dl"}]

    def snapshot(self, e):
        return {x: {"state": "idle"} for x in e}

    def _req(self, m, p, b=None):
        self.calls.append((m, p, b))
        if p == "/api/states":
            return [{"entity_id": "media_player.study_wiim", "attributes": {"friendly_name": "Study WiiM"}},
                    {"entity_id": "media_player.den_receiver", "attributes": {"friendly_name": "Den Receiver"}}]
        if p.startswith("/api/states/"):
            return {"state": "idle", "attributes": {}}
        if p.startswith("/api/services/media_player/search_media"):
            eid = b["entity_id"]
            if eid != "media_player.study_wiim":
                raise RuntimeError("POST %s -> HTTP 400: {\"message\": \"Entity %s does not support action "
                                   "media_player.search_media\"}" % (p, eid))
            q = b["search_query"].lower()
            res = [dict(x) for x in CATALOGUE if all(w in x["title"].lower() for w in q.split())]
            return {"changed_states": [], "service_response": {eid: {"version": 1, "result": res}}}
        if p.startswith("/api/config/automation/config/"):
            return {}
        return []

    def played(self):
        return [b for m, p, b in self.calls if p == "/api/services/media_player/play_media"]


class Proj:
    @staticmethod
    def load():
        return {"areas": {"study": {"area_id": "study", "committed": True, "audio": ["media_player.study_wiim"]},
                          "den": {"area_id": "den", "committed": True, "audio": ["media_player.den_receiver"]},
                          "loft": {"area_id": "loft", "committed": False, "audio": ["media_player.loft_wiim"]}}}


def runner(box):
    A.ToolRunner._music_inflight.clear()
    r = A.ToolRunner(box, None, None, {"id": "u", "is_owner": True}, ma=None)
    r.project = Proj
    r.session_key = "bench"
    r.on_correction = None
    r._verify_play_later = lambda *a, **k: None     # the after-check is voicecheck's own bench; here: that it is asked for
    return r


# 1 + 2 · an exact artist
b = Box(); r = runner(b)
out = r.t_music_search_play({"area_id": "study", "query": "adele"})
check("1 · the exact artist plays (not 'Adele Live 2016', which is first-listed partial)", out.get("picked"), "Adele")
check("1 · through the platform's own play_media with the item's own id and type",
      b.played(), [{"entity_id": "media_player.study_wiim", "media_content_id": "wiim://artist/adele", "media_content_type": "music"}])
check("1 · the search went to the room's commissioned speaker, by the platform's search action",
      [x[2]["entity_id"] for x in b.calls if "search_media" in x[1]], ["media_player.study_wiim"])
check("2 · the reply is the room's shape", out.get("say"), "Study, Adele.")
check("2 · taken now, checked after (never claimed as heard)", (out.get("proof") or {}).get("checked_after"), True)

# 3 · several exact kinds → asked, and the answer plays it
b = Box(); r = runner(b)
out = r.t_music_search_play({"area_id": "study", "query": "hello"})
check("3 · 'Hello' is a song AND an album: asked, nothing played yet", (out.get("asked"), b.played()), (True, []))
# re-pinned 970yy (24 Oct): a name shared by the options is said once, and only the difference asked
check("3 · …in words", out.get("say"), "I found Hello as a song or an album. Which would you like?")
out2 = r.answer_choice("the album")
check("3 · 'the album' plays the album", (out2.get("picked"), b.played()[-1]["media_content_id"]), ("Hello", "wiim://album/hello"))

# 4 · carried words / nothing
b = Box(); r = runner(b)
out = r.t_music_search_play({"area_id": "study", "query": "smooth jazz"})
check("4 · words carried in a title → that title", out.get("picked"), "Smooth Jazz Evening")
out = r.t_music_search_play({"area_id": "study", "query": "not playable"})
check("4 · a title the speaker says it can't play is never chosen; nothing → said, naming the speaker",
      out.get("error"), "nothing found for not playable on Study WiiM")

# 5 · an integration that can't search
b = Box(); r = runner(b)
out = r.t_music_search_play({"area_id": "den", "query": "adele"})
# RE-PINNED, REGISTER 1528 (Dave 28 Nov 14:08, after ProOS Music was ruled out of the product, 1527: "assist just states search
# not availaible nothing related to name just not availaible or similar"). Was: the speaker named, "can't search music by name —
# its integration doesn't offer search. Ask for one of its favourites, or add ProOS Music in Pro".
_e5 = out.get("error") or ""
check("5 · said plainly: search isn't available in that room — and nothing more",
      (_e5, "ProOS Music" in _e5, "by name" in _e5, "integration" in _e5, "Den Receiver" in _e5),
      ("music search isn't available in the Den", False, False, False, False))
check("5 · …never 'no music speaker'", "no music speaker" in (out.get("error") or ""), False)
check("5 · …and nothing was played", b.played(), [])

# 5b · REGISTER 1532 (read on Dave's box 28 Nov 14:36, Core 1.0.1614: "Play Adele" typed in the Garage — a HomePod — answered
# "I couldn't do that just then."). The platform refused the HomePod's search in words 1528 did not expect, so it was taken for
# a failure. The platform says which players can search in the player's own reading (supported_features, the search flag); read
# there on his box: both HomePods and the Marantz no, the Office Sonos yes. A player whose reading says it cannot search is not
# asked at all.
class NoFlagBox(Box):
    def _req(self, m, p, b=None):
        if p == "/api/states/media_player.den_receiver":
            self.calls.append((m, p, b))
            return {"state": "idle", "attributes": {"supported_features": 448439}}          # the HomePod's own number
        if p.startswith("/api/services/media_player/search_media") and b["entity_id"] == "media_player.den_receiver":
            self.calls.append((m, p, b))
            raise RuntimeError("POST %s -> HTTP 500: Internal Server Error" % p)             # not the words 5 expects
        return Box._req(self, m, p, b)


b = NoFlagBox(); r = runner(b)
out = r.t_music_search_play({"area_id": "den", "query": "adele"})
check("5b · a player whose own reading says it cannot search: 'music search isn't available in the Den' — whatever the platform would have said",
      out.get("error"), "music search isn't available in the Den")
check("5b · …and it was never asked to search", [1 for m, p, x in b.calls if p.startswith("/api/services/media_player/search_media")], [])

# 6 · uncommissioned
b = Box(); r = runner(b)
out = r.t_music_search_play({"area_id": "loft", "query": "adele"})
check("6 · an uncommissioned room's speaker is never searched",
      ([x for x in b.calls if "search_media" in x[1]], "no music speaker" in (out.get("error") or "")), ([], True))

# 7 · service order
check("7 · nothing saved → no Pro order", MS.saved_order(), None)
check("7 · saved from Pro (repeats and blanks dropped)", MS.save_order(["Apple Music", " ", "apple music", "Spotify"]),
      ["Apple Music", "Spotify"])
check("7 · read first by the search order", MS.preferred_order(), ["apple music", "spotify"])
check("7 · and it decides which service is searched first",
      [x[2] for x in MS.order_services([(1, "a", "Spotify"), (2, "b", "TuneIn"), (3, "c", "Apple Music")])],
      ["Apple Music", "Spotify", "TuneIn"])
MS.save_order([])
check("7 · cleared → no Pro order at all (the file is gone, so the add-on option decides again)", (MS.saved_order(), os.path.exists(MS.order_path())), (None, False))
_opt = os.path.join(os.environ["PROOS_DATA_DIR"], "options.json")
json.dump({"music_service_order": "TuneIn, Spotify"}, open(_opt, "w"))
MS.OPTIONS_PATH = _opt
check("7 · …and an add-on option set on the box is used again after Clear", MS.preferred_order(), ["tunein", "spotify"])
MS.save_order(["Apple Music"])
check("7 · a Pro order wins over the add-on option", MS.preferred_order(), ["apple music"])
MS.save_order([])
os.remove(_opt)

SRC = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
check("7 · (spelling) Core serves the order to Pro at GET and POST /music/order, installer access to change it",
      SRC.count('parts == ["music", "order"]'), 2)

# 8 · what Pro is shown is the order voice uses (register 896b — seen on the box: the speaker's own list put Sonos Radio
# first while a spoken "play" tries streaming first). Core's real route function, with the speakers stood in.
import importlib.util  # noqa: E402
_spec = importlib.util.spec_from_file_location("server", os.path.join(HERE, "..", "server.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)


class _C:
    def entity_registry(self):
        return [{"entity_id": "media_player.office", "platform": "sonos"}]


S._client = _C()
_real_ss = MS.speaker_services
MS.speaker_services = lambda client, eid, fresh=False: (None, None, None, [(1, "a", "Sonos Radio"), (2, "b", "Spotify"),
                                                                            (3, "c", "TuneIn"), (4, "d", "Apple Music")])
check("8 · nothing saved: the services are listed in the order voice tries them (streaming before radio)",
      S._music_order_read()["services"], ["Apple Music", "Spotify", "Sonos Radio", "TuneIn"])
MS.save_order(["TuneIn"])
check("8 · a saved order leads the list", (S._music_order_read()["order"], S._music_order_read()["services"][0]), (["TuneIn"], "TuneIn"))
MS.save_order([])
MS.speaker_services = _real_ss

# 970yy · Dave, 24 Oct 10:05: "it suggests the same thing on spotify twice" — heard "the song Abc Jazz on Spotify, the
# playlist ABC Jazz on Spotify". The name is said once, in its playlist spelling, and only the difference is asked.
_w = r._ask_which("office", [{"kind": "track", "title": "Abc Jazz", "service": "Spotify"},
                             {"kind": "playlist", "title": "ABC Jazz", "service": "Spotify"}])
check("970yy · one name on one service: said once — 'ABC Jazz on Spotify as a song or a playlist'",
      _w["say"], "I found ABC Jazz on Spotify as a song or a playlist. Which would you like?")
check("970yy · …and both are still offered, so 'the playlist' picks it", [o["kind"] for o in _w["options"]], ["track", "playlist"])
_w = r._ask_which("office", [{"kind": "artist", "title": "Adele"}, {"kind": "favourite", "title": "Adele Radio"}])
check("970yy · different names are said as before", _w["say"],
      "I found a few: the artist Adele, the favourite Adele Radio. Which would you like?")
print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

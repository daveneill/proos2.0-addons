"""ONE SEARCH, EVERY SERVICE — register 863 (Dave 14 Oct 2026 10:49: "the search needs to work like the Sonos app —
it searches all the added services and shows what it finds under each service, not search the selected service").
Run: python3 tests/music_search_every_service_bench.py
DRIVEN: musicsearch.search_all with the services stood in (one slow, one failing), the rank the voice road uses, the
service order, and the words for nothing found.
"""
import os
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))

from proos import musicsearch as M  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


# ── kinds and order ──
check("1 · a service's own category becomes one of ours", [M.kind_of(c) for c in ("artists", "Tracks", "songs", "Album", "Playlists", "Station", "stations", "podcasts", "Genres and Moods", "weird")],
      ["artist", "track", "track", "album", "playlist", "station", "station", "podcast", "genre", "other"])
SV = [(303, 1, "Sonos Radio"), (12, 2, "Spotify"), (204, 3, "Apple Music"), (254, 4, "myTuner Radio")]
# RE-PINNED, register 884 (read on the box 15 Oct): within a tier the speaker's own list order varied between reads; ties now go by name
check("1 · streaming first, radio last — the home's default order, ties by name", [n for _s, _a, n in M.order_services(SV, "p!nk")], ["Apple Music", "Spotify", "myTuner Radio", "Sonos Radio"])
check("1 · 'radio' or 'station' in the words puts radio first", [n for _s, _a, n in M.order_services(SV, "triple m radio")], ["myTuner Radio", "Sonos Radio", "Apple Music", "Spotify"])
check("1 · a name the home put first (the add-on option) goes first", [n for _s, _a, n in M.order_services(SV, "x", option=["spotify"])], ["Spotify", "Apple Music", "myTuner Radio", "Sonos Radio"])
check("1 · the option as a comma list reads the same", M.preferred_order("Apple Music, Spotify"), ["apple music", "spotify"])

# ── every service at once, within a budget ──
LOG = []


def searcher(mod, sp, sid, words, acct, tz, count):
    LOG.append((sid, words))
    if sid == 254:
        time.sleep(1.2)                       # slow
        return [{"category": "stations", "items": [{"id": "st:late", "title": words + " late", "play": True}]}]
    if sid == 303:
        raise RuntimeError("the service said no")
    if sid == 12:
        return [{"category": "artists", "items": [{"id": "art:1", "title": "P!nk", "open": True}]},
                {"category": "playlists", "items": [{"id": "pl:1", "title": "P!nk Essentials", "open": True}]}]
    return [{"category": "songs", "items": [{"id": "s:1", "title": "P!nk", "play": True}]}]


SERVICES = (None, None, "Australia/Melbourne", SV)
M.forget()
t0 = time.time()
r = M.search_all(None, "media_player.office", "p!nk", budget_s=0.4, searcher=searcher, services=SERVICES)
took = time.time() - t0
check("2 · every service is asked, at once (all four asked, the answer back inside the budget)", (sorted(set(s for s, _w in LOG)), took < 1.0), ([12, 204, 254, 303], True))
check("2 · the answer is grouped UNDER EACH SERVICE, in the home's order", [s["name"] for s in r["services"]], ["Apple Music", "Spotify", "myTuner Radio", "Sonos Radio"])
sp = next(x for x in r["services"] if x["name"] == "Spotify")
check("2 · each service in its own kinds, every card carrying its service", (sorted(sp["kinds"]), sp["kinds"]["artist"][0]["sid"], sp["kinds"]["artist"][0]["service"], sp["kinds"]["artist"][0]["kind"]),
      (["artist", "playlist"], 12, "Spotify", "artist"))
# RE-PINNED, register 1645 (Dave 2 Dec 2026 18:56 "Seems to get nothing from Spotify"; read on his box: a failure recorded as nothing
# and kept ten minutes). A service that fails is now asked ONCE MORE before it is called a failure, and what the page is given is
# plain words ("didn't answer") — the machine's own reason goes to Core's log, not to a homeowner's screen.
check("2 · a service that failed says so in plain words; a slow one is 'pending' — neither hides the others",
      (next(x for x in r["services"] if x["name"] == "Sonos Radio").get("error"), next(x for x in r["services"] if x["name"] == "myTuner Radio").get("pending"), r["pending"]), ("didn\u2019t answer", True, ["myTuner Radio"]))
time.sleep(1.2)
r2 = M.search_all(None, "media_player.office", "p!nk", budget_s=0.4, searcher=searcher, services=SERVICES)
check("2 · asked again: the kept answer, now with the slow service's results in it (no second search)",
      (r2.get("kept"), len(LOG), next(x for x in r2["services"] if x["name"] == "myTuner Radio").get("pending"), [c["title"] for c in next(x for x in r2["services"] if x["name"] == "myTuner Radio")["kinds"]["station"]]), (True, 5, False, ["p!nk late"]))   # 5: the four, and the failed one asked once more (1645)
check("2 · forget(speaker) drops the kept answer", (M.forget("media_player.office"), M.search_all(None, "media_player.office", "p!nk", budget_s=0.4, searcher=searcher, services=SERVICES).get("kept")), (None, None))

# ── what voice picks ──
check("3 · the kind said: 'the album rumours' → album, rumours; 'triple m radio' → station; plain words → none",
      [M.kind_said(w) for w in ("the album rumours", "triple m radio", "play p!nk", "pink playlist")],
      [("album", "rumours"), ("station", "triple m"), (None, "play p!nk"), ("playlist", "pink")])
check("3 · a title carries the words: equal, begins with, or holds them whole in order",
      [M.carries(t, "triple m") for t in ("Triple M", "Triple M Radio", "Hit Triple M 80s", "Triple R", "CSBC Life", "")], [True, True, True, False, False, False])
check("3 · same words: letters and digits alike ('Bec's' is 'bec’s'), 'P!nk' is not 'pink'",
      (M.same_words("Bec's Top 100", "bec’s top 100"), M.same_words("P!nk", "pink")), (True, False))
how, opts = M.rank(r2, "p!nk")
# RE-PINNED, register 884: an exact ARTIST is the artist on whichever service has it — Apple Music is first in the order
# now and holds a SONG called P!nk; Spotify's artist P!nk still wins
check("3 · an exact artist anywhere beats another service's song of the same name: Spotify's artist, though Apple Music is first",
      (how, [(o["service"], o["kind"], o["title"]) for o in opts]), ("exact", [("Spotify", "artist", "P!nk")]))
how, opts = M.rank(r2, "the song p!nk")
check("3 · the kind said narrows it: 'the song p!nk' → Apple Music's song", (how, [(o["service"], o["kind"]) for o in opts]), ("exact", [("Apple Music", "track")]))
how, opts = M.rank(r2, "p!nk essentials")
check("3 · an exact playlist title", (how, [o["id"] for o in opts]), ("exact", ["pl:1"]))
how, opts = M.rank(r2, "essentials")
check("3 · nothing exact: the first title CARRYING the words, service order then kind order", (how, [o["id"] for o in opts]), ("partial", ["pl:1"]))
how, opts = M.rank(r2, "netflix")
check("3 · nothing carries the words: none — NEVER the top result (seen on the box 14 Oct 10:35: 'Netflix' played CSBC Life)", (how, opts), ("none", []))
check("3 · said with the services asked, radio named last; a slow one named as still answering",
      M.nothing_found(r, "netflix"), "nothing found for netflix on Apple Music, Spotify or Sonos Radio (myTuner Radio was still answering)")
check("3 · …and once every service answered", M.nothing_found(r2, "netflix"), "nothing found for netflix on Apple Music, Spotify, myTuner Radio or Sonos Radio")

# ── register 864 (seen on the box 14 Oct 11:40): "play Adele" asked "the artist Adele, the other Adele" ──
R4 = {"services": [{"name": "Spotify", "kinds": {"artist": [{"id": "ar", "title": "Adele", "kind": "artist"}],
                                                   "other": [{"id": "ot", "title": "Adele", "kind": "other"}],
                                                   "album": [{"id": "al", "title": "Adele", "kind": "album"}]}}]}
how, opts = M.rank(R4, "adele")
check("5 · a name that IS an artist is the artist — nothing to ask, and a shelf of unknown kind never counts as one", (how, [o["id"] for o in opts]), ("exact", ["ar"]))
how, opts = M.rank(R4, "the album adele")
check("5 · …unless the kind was said", (how, [o["id"] for o in opts]), ("exact", ["al"]))
how, opts = M.rank({"services": [{"name": "Spotify", "kinds": {"other": [{"id": "ot", "title": "Adele", "kind": "other"}]}}]}, "adele")
check("5 · only an unknown-kind shelf carries the name: it still plays (better than nothing, said as what it is)", (how, [o["id"] for o in opts]), ("exact", ["ot"]))

# ── register 872/875: a station family (the room's favourites begin with the words) — the nearest station wins over an artist ──
R5 = {"services": [{"name": "Spotify", "kinds": {"artist": [{"id": "ar", "title": "Triple M", "kind": "artist"}]}},
                   {"name": "Triple M", "kinds": {"station": [{"id": "s2000", "title": "Triple M 2000s", "kind": "station"},
                                                              {"id": "smel", "title": "Triple M Melbourne", "kind": "station"},
                                                              {"id": "s80", "title": "Triple M 80s", "kind": "station"}]}}]}
check("6 · with 'Triple M 80s' among the favourites the words are a station family: the nearest station (fewest extra words) wins over the artist",
      M.rank(R5, "triple m", ["Triple M 80s", "Bec's Top 100"]), ("exact", [R5["services"][1]["kinds"]["station"][0]]))
R5b = {"services": [R5["services"][0], {"name": "Triple M", "kinds": {"station": [{"id": "s2000", "title": "Triple M 2000s", "kind": "station"}, {"id": "s", "title": "Triple M", "kind": "station"}]}}]}
check("6 · an exact station title is taken before any leading match", M.rank(R5b, "triple m", ["Triple M 80s"])[1][0]["id"], "s")
check("6 · no such favourite: the artist rule stands", M.rank(R5, "triple m", ["Bec's Top 100"])[1][0]["id"], "ar")

# ── several kinds in one service → the voice road asks (the options are what rank returns) ──
R3 = {"services": [{"name": "Spotify", "kinds": {"track": [{"id": "t", "title": "Bec's Top 100", "kind": "track", "service": "Spotify"}],
                                                   "playlist": [{"id": "p", "title": "Bec's Top 100", "kind": "playlist", "service": "Spotify"}]}},
                   {"name": "Apple Music", "kinds": {"album": [{"id": "a", "title": "Bec's Top 100", "kind": "album", "service": "Apple Music"}]}}]}
how, opts = M.rank(R3, "bec's top 100")
check("4 · the same name as a song AND a playlist on the first service: both come back (the voice road asks which); Apple's album does not",
      (how, [o["id"] for o in opts]), ("exact", ["t", "p"]))

# ── register 880 (read on the box 14 Oct 19:58: "speaker 3.4s" — the first spoken request after the kept list went stale paid
# the speaker's cold read, and the reply reached the platform with 0.15 s of its wait left): the warmer keeps the committed
# room speakers' lists current, re-reading each shortly before it would go stale ──
READ = []
_real = M.speaker_services
M.speaker_services = lambda client, eid, fresh=False: READ.append((eid, fresh))
M._services["media_player.office"] = (("m", "s", "tz", []), time.time())                                 # fresh
M._services["media_player.bedroom"] = (("m", "s", "tz", []), time.time() - M.SERVICES_KEPT_S + M.WARM_EVERY_S)   # about to go stale
check("7 · the warmer re-reads a speaker whose list is about to go stale, FRESH from the speaker; a fresh one is left; a speaker never read is read",
      (M.warm_once(None, ["media_player.office", "media_player.bedroom", "media_player.kitchen"]), READ),
      (["media_player.bedroom", "media_player.kitchen"], [("media_player.bedroom", True), ("media_player.kitchen", True)]))
M.speaker_services = lambda client, eid, fresh=False: (_ for _ in ()).throw(RuntimeError("no answer"))
check("7 · a speaker that doesn't answer the warmer is logged and skipped — the pass goes on", M.warm_once(None, ["media_player.kitchen"]), [])
M.speaker_services = lambda client, eid, fresh=False: READ.append((eid, fresh))
check("7 · …and it is not knocked on again every minute: left WARM_RETRY_S, then asked again",
      (M.warm_once(None, ["media_player.kitchen"]), M.warm_once(None, ["media_player.kitchen"], now=time.time() + M.WARM_RETRY_S + 1)), ([], ["media_player.kitchen"]))
M.speaker_services = _real
SRC = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
check("7 · SOURCE: Core starts the warmer at boot over the committed rooms' speakers", ("_msw.start_warmer(_client, _music_speakers)" in SRC, "def _music_speakers" in SRC), (True, True))

# ── register 880: the AI's reading is waited for only within the road's budget ──
import tempfile
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_ms_"))
from proos import assist as A  # noqa: E402
rn = A.ToolRunner.__new__(A.ToolRunner)
rn.client, rn.MUSIC_ROAD_BUDGET_S = None, 1.0
rn._room_sonos_speaker = lambda area: "media_player.office"
rn._favourites_like = lambda area, asked: []
rn._favourite_names = lambda area: []
rn._cached_ai_words = lambda asked: (time.sleep(3.0), ("name", "adele"))[1]           # the AI is slow tonight
M.speaker_services = lambda client, eid, fresh=False: ("mod", "sp", "tz", [(12, 1, "Spotify")])
M.search_all = lambda client, eid, words, **k: {"services": [{"name": "Spotify", "kinds": {"playlist": [{"id": "ar", "title": "Some Adele Hits", "kind": "playlist", "service": "Spotify", "sid": 12, "acct": 1}]}}], "ms": 5}
PICKED = []
rn._play_pick = lambda area, eid, mod, sp, sid, acct, service, tz, pick, words, how, asked, times: (PICKED.append((pick["title"], how, words, round(times.get("ai", 0), 1))), {"ok": True})[1]
t0 = time.time()
r = rn._play_by_speaker("office", "some adele")
took = time.time() - t0
check("8 · nothing exact as said and the AI slow: the road moves on at its budget with the words as said (the first title carrying them), not after the AI",
      (r.get("ok"), PICKED[-1][0], PICKED[-1][1], PICKED[-1][2], took < 2.5), (True, "Some Adele Hits", "service, carries the name", "some adele", True))

# ── register 883 (read on the Office speaker 15 Oct): Sonos Radio returns the same stations under every category ──
SR = [{"category": "stations", "items": [{"id": "sonos:154250", "title": "Smooth Jazz", "type": "program"}, {"id": "sonos:1", "title": "Adele Radio", "type": "program"}]},
      {"category": "artists", "items": [{"id": "sonos:154250", "title": "Smooth Jazz", "type": "program"}, {"id": "sonos:1", "title": "Adele Radio", "type": "program"}]},
      {"category": "genres", "items": [{"id": "sonos:154250", "title": "Smooth Jazz", "type": "program"}]},
      {"category": "all", "items": [{"id": "sonos:154250", "title": "Smooth Jazz", "type": "program"}]}]
g = M._group(SR, 303, 1, "Sonos Radio")
check("9 · an item the service types as a program is a STATION whatever category it came under — once, not four times",
      ({k: [c["title"] for c in v] for k, v in g.items()}), {"station": ["Smooth Jazz", "Adele Radio"]})
R9 = {"services": [{"name": "Sonos Radio", "kinds": g}, {"name": "Spotify", "kinds": {}}]}
how, opts = M.rank(R9, "adele")
check("9 · so 'play adele' never takes 'Adele Radio' as an exact ARTIST — with nothing exact anywhere it is a partial STATION, said as one",
      (how, [(o["kind"], o["title"]) for o in opts]), ("partial", [("station", "Adele Radio")]))
check("9 · an item with no type keeps its category's kind; a typed track under 'artists' is a track",
      [M.kind_of_item({"type": None}, "artist"), M.kind_of_item({"type": "track"}, "artist"), M.kind_of_item({"type": "trackList"}, "other")], ["artist", "track", "playlist"])

# ── register 884 (read on the box 15 Oct): the speaker's own list order varies between reads; ties are settled the same way every time ──
SV2 = [(204, 3, "Apple Music"), (12, 2, "Spotify"), (303, 1, "Sonos Radio")]
SV3 = [(12, 2, "Spotify"), (204, 3, "Apple Music"), (303, 1, "Sonos Radio")]
check("10 · with no option and nothing playing, two reads of the speaker's list in different orders give ONE order (by name)",
      ([n for *_x, n in M.order_services(SV2, "adele")], [n for *_x, n in M.order_services(SV3, "adele")]), (["Apple Music", "Spotify", "Sonos Radio"], ["Apple Music", "Spotify", "Sonos Radio"]))
check("10 · the service the speaker last played from goes first among equals (its own media id says which)",
      ([n for *_x, n in M.order_services(SV2, "adele", last_sid=12)], M.last_service_sid({"media_content_id": "x-sonos-spotify:spotify%3atrack%3a5Oh?sid=12&flags=8232&sn=2"}), M.last_service_sid({})),
      (["Spotify", "Apple Music", "Sonos Radio"], 12, None))
check("10 · the home's own option still wins over both", [n for *_x, n in M.order_services(SV2, "adele", option=["sonos radio"], last_sid=12)], ["Sonos Radio", "Spotify", "Apple Music"])

# ── REGISTER 1536 (Dave's box, the Office runs of 28 Nov: "Play the album 21 by Adele" → nothing found; "Play Fleetwood Mac
# Rumours" → said "Fleetwood Mac – Rumours" and Dr. Dre played). READ ON HIS BOX (Spotify asked through Core for those words):
# albums: "21" [Adele] first — the service HAD it; every card carries its artist. A name may be a title WITH its artist.
def _c(kind, title, artist=None, cid=None):
    return {"id": cid or ("%s:%s" % (kind, title)), "title": title, "artist": artist, "kind": kind, "sid": 12, "acct": 2, "service": "Spotify"}


R21 = {"services": [{"name": "Spotify", "kinds": {
    "artist": [_c("artist", "Adele")],
    "album": [_c("album", "21", "Adele"), _c("album", "25", "Adele"), _c("album", "21 Adele", "T_y_A")],
    "track": [_c("track", "Easy On Me", "Adele"), _c("track", "Hello", "Adele"), _c("track", "Hello", "Lionel Richie", "track:hello2")],
    "playlist": [_c("playlist", "Adele 21 album", "Romanisabella"), _c("playlist", "Fleetwood Mac – Rumours", "someone")]}}]}
h, o = M.rank(R21, "the album 21 by adele")
check("1536 · 'the album 21 by Adele' → the album 21 whose artist is Adele", (h, [(x["kind"], x["title"], x["artist"]) for x in o]), ("exact", [("album", "21", "Adele")]))
h, o = M.rank(R21, "21 by adele")
check("1536 · '21 by Adele' (no kind said) → the same album", (h, [x["id"] for x in o]), ("exact", ["album:21"]))
h, o = M.rank(R21, "hello by lionel richie")
check("1536 · 'Hello by Lionel Richie' → HIS Hello, not the first Hello", (h, [x["id"] for x in o]), ("exact", ["track:hello2"]))
RFM = {"services": [{"name": "Spotify", "kinds": {
    "artist": [_c("artist", "Fleetwood Mac")],
    "album": [_c("album", "Rumours", "Fleetwood Mac"), _c("album", "Rumours (Super Deluxe)", "Fleetwood Mac")],
    "playlist": [_c("playlist", "Fleetwood Mac – Rumours", "someone")]}}]}
h, o = M.rank(RFM, "fleetwood mac rumours")
check("1536 · 'Fleetwood Mac Rumours' (artist then title, no 'by') → the ALBUM Rumours by Fleetwood Mac — ahead of a playlist that is merely titled so",
      (h, [(x["kind"], x["title"]) for x in o]), ("exact", [("album", "Rumours")]))
h, o = M.rank(RFM, "rumours fleetwood mac")
check("1536 · …and title then artist", (h, [x["id"] for x in o]), ("exact", ["album:Rumours"]))
h, o = M.rank(RFM, "fleetwood mac")
check("1536 · the artist alone is still the artist", (h, [x["kind"] for x in o]), ("exact", ["artist"]))
h, o = M.rank(R21, "stand by me")
check("1536 · a title that merely contains 'by' is not split into a title and an artist (nothing here is called that → not exact)", h != "exact", True)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

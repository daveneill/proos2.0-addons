"""Search reads Apple's own TV catalogue and says so when it can't (register 1036) — DRIVEN.
Run: python3 tests/apple_tv_catalogue_bench.py

Drives the real core/proos/atvcatalog.py with answers shaped like Apple's TV-app catalogue (its network call replaced):
 1. every film and show in a search answer is found wherever Apple put it, once each, with title, year and a poster
    sized from Apple's own template
 2. a title's apps come from Apple's own channel list, each with its app id and the link that opens it, once each;
    Apple's own parameters are read from its /configurations answer and the catalogue is asked as an Apple TV asks
 3. an unreachable catalogue answers in words — never an empty "nothing found"
 4. an empty search asks nothing of Apple
 5. (wiring) Core serves /appletv/search and /appletv/title, and the module ships in the release (SPELLING TEST)
 6. (register 1037) iTunes is listed as "Apple TV · Buy or Rent", opening in the TV app with Apple's own link, once
 7. (register 1037) what is playing is matched to an episode ONLY exactly — the show by its exact name, the episode by its
    exact title (and its season / episode when the Apple TV gave them); two with that title and nothing to tell them
    apart → no match, never a pick; a match brings season, episode, description and full-size art
 8. (register 1038) no series named → a film is looked up ONLY when the Apple TV says a film is playing
 9. (register 1038) a title opens with Apple's "play" link where Apple gives one, "open" otherwise
10. (register 1043) a series' episodes come back as Apple lists them: seasons in order with their counts, each episode
    with its own id, number, title, length, year and a 16:9 picture; all pages are read
11. (register 1043) one episode's links: each app once, Apple's "play" link first; an unreachable catalogue says so
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import atvcatalog as C                                  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


SEARCH = {"data": {"canvas": {"shelves": [
    {"header": {"title": "Top Results"}, "items": [
        {"type": "Show", "id": "umc.cmc.show1", "title": "The Long Coast", "releaseDate": 1704067200000,
         "images": {"shelfItemImage": {"url": "https://is1.mzstatic.com/x/{w}x{h}CA.{f}", "width": 2000, "height": 3000}}},
        {"type": "Movie", "id": "umc.cmc.movie1", "title": "Coast to Coast", "releaseDate": 1546300800000, "images": {}}]},
    {"header": {"title": "Movies"}, "items": [
        {"type": "Movie", "id": "umc.cmc.movie1", "title": "Coast to Coast"},
        {"type": "Person", "id": "p1", "title": "Not a title"}]}]}}}
TITLE = {"data": {"content": {"description": "Families watch telly."},
                  "channels": {"tvs.sbd.1": {"name": "StreamOne", "appBundleIds": ["com.s1"]},
                               "tvs.sbd.2": {"name": "Cinema+", "appBundleIds": ["com.cp"]}},
                  "playables": {"a": {"channelId": "tvs.sbd.1", "punchoutUrls": {"open": "streamone://show/1"}},
                                "b": {"channelId": "tvs.sbd.1", "punchoutUrls": {"open": "streamone://show/1?s=2"}},
                                "c": {"channelId": "tvs.sbd.2", "url": "https://tv.apple.com/au/show/x"}}}}

res = C.parse_search(SEARCH)
check("1 · every film and show found, once each (a person is not a title)", [(r["kind"], r["title"]) for r in res],
      [("show", "The Long Coast"), ("movie", "Coast to Coast")])
check("1 · year from Apple's release date", [r["year"] for r in res], [2024, 2019])
check("1 · poster sized from Apple's own template (none when Apple gives none)",
      [res[0]["poster"], res[1]["poster"]], ["https://is1.mzstatic.com/x/300x450CA.jpg", None])

w = C.parse_where(TITLE)
check("2 · the apps Apple lists, once each, with app id and link",
      w, [{"name": "StreamOne", "bundle": "com.s1", "url": "streamone://show/1"},
          {"name": "Cinema+", "bundle": "com.cp", "url": "https://tv.apple.com/au/show/x"}])

real = C._get


def boom(*a, **k):
    raise TimeoutError()


check("2 · …and the title's description", C.parse_description(TITLE), "Families watch telly.")

# 2b · Apple's own parameters are read from /configurations, then asked AS AN APPLE TV (the full catalogue)
CONF = {"data": {"applicationProps": {"requiredParamsMap": {"Default": {"utsk": "x" * 38, "caller": "web", "sf": "143460", "v": "100", "pfm": "web", "locale": "en-AU"}}}}}
seen = []
real_fetch = C._fetch
C._fetch = lambda url: (seen.append(url) or (CONF if "/configurations" in url else SEARCH))
C._conf.update({"at": 0.0, "params": None})
C._cache.clear()
out = C.search("coast")
check("2b · the parameters come from Apple's /configurations, not from this file", "/configurations?" in seen[0], True)
check("2b · …and the search asks as an Apple TV does (pfm=appletv)", "pfm=appletv" in seen[1] and "searchTerm=coast" in seen[1], True)
check("2b · …and finds the titles", len(out.get("results", [])), 2)
C._fetch = real_fetch

C._get = boom
out = C.search("coast")
check("3 · an unreachable catalogue answers in words", ("error" in out, "Typing on the TV still works" in out.get("error", "")), (True, True))
check("3 · …for a title too", "error" in C.title("show", "umc.cmc.show1"), True)
calls = []
C._get = lambda *a, **k: calls.append(a) or {}
check("4 · an empty search asks nothing of Apple", (C.search("  "), calls), ({"results": []}, []))
C._get = real

# 6 · iTunes → Apple TV · Buy or Rent
T2 = {"data": {"channels": {"i": {"name": "iTunes", "appBundleIds": ["com.apple.MobileStore"]}, "h": {"name": "HBO Max", "appBundleIds": ["com.wbd.stream"]}},
               "playables": {"1": {"channelId": "i", "punchoutUrls": {"open": "itms://x"}, "url": "https://tv.apple.com/au/show/a"},
                             "2": {"channelId": "h", "punchoutUrls": {"open": "hbomax://x"}},
                             "3": {"channelId": "i", "punchoutUrls": {"open": "itms://y"}, "url": "https://tv.apple.com/au/show/b"}}}}
check("6 · iTunes is listed once as Apple TV · Buy or Rent, opening in the TV app with Apple's link",
      C.parse_where(T2), [{"name": "Apple TV · Buy or Rent", "bundle": "com.apple.TVWatchList", "url": "https://tv.apple.com/au/show/a"},
                          {"name": "HBO Max", "bundle": "com.wbd.stream", "url": "hbomax://x"}])

# 7 · exact matching of what is playing
EPS = [{"title": "Pilot", "seasonNumber": 1, "episodeNumber": 1, "description": "Two physicists meet Penny.",
        "images": {"contentImage": {"url": "https://is1.mzstatic.com/e/{w}x{h}.{f}", "width": 3840, "height": 2160}}},
       {"title": "The Big Bran Hypothesis", "seasonNumber": 1, "episodeNumber": 2},
       {"title": "Reunion", "seasonNumber": 2, "episodeNumber": 1}, {"title": "Reunion", "seasonNumber": 5, "episodeNumber": 3}]
check("7 · an exact title finds its one episode", (C.match_episode(EPS, "pilot") or {}).get("episodeNumber"), 1)
check("7 · two episodes with that title and nothing to tell them apart → no match", C.match_episode(EPS, "Reunion"), None)
check("7 · …told apart by the season the Apple TV gave", (C.match_episode(EPS, "Reunion", season=5) or {}).get("episodeNumber"), 3)
check("7 · a near title is not a match", C.match_episode(EPS, "The Big Bang Hypothesis"), None)
EPS2 = [{"title": "The Fuzzyboots Corollary", "seasonNumber": 1, "episodeNumber": 3}, {"title": "The Luminous Fish Effect", "seasonNumber": 1, "episodeNumber": 4}]
check("7 · (register 1042) the same words spaced differently are the same title — HBO's 'The Fuzzy Boots Corollary' is Apple's 'The Fuzzyboots Corollary'",
      (C.match_episode(EPS2, "The Fuzzy Boots Corollary") or {}).get("episodeNumber"), 3)
check("7 · …but a different letter is still not a match", C.match_episode(EPS2, "The Fuzzy Boot Corollary"), None)
SR = {"data": {"x": [{"type": "Show", "id": "s1", "title": "The Big Bang Theory"}, {"type": "Show", "id": "s2", "title": "The Big Bang Theory Podcast"}]}}
C._get = lambda path, extra: SR if path == "/search" else {"data": {"episodes": EPS, "totalEpisodeCount": len(EPS)}}
np = C.now_playing("The Big Bang Theory", "Pilot")
check("7 · a match brings season, episode, description and full-size art",
      (np["match"], np["season"], np["episode"], np["description"], np["image"]),
      (True, 1, 1, "Two physicists meet Penny.", "https://is1.mzstatic.com/e/1600x900.jpg"))
check("7 · no single show by that exact name → no match", C.now_playing("Big Bang", "Pilot")["match"], False)
# 8 · (register 1038) the wrong artwork: an episode called "Pilot" with no series named matched a FILM called "Pilot"
asked = []
C._get = lambda path, extra: asked.append(path) or {"data": {"x": [{"type": "Movie", "id": "m1", "title": "Pilot"}]}}
check("8 · no series and the Apple TV did not say film → no match, and Apple is not even asked",
      (C.now_playing("", "Pilot")["match"], C.now_playing("", "Pilot", kind="tvshow")["match"], asked), (False, False, []))
check("8 · …a film is looked up only when the Apple TV says a film is playing", C.now_playing("", "Pilot", kind="movie")["match"], True)
C._get = real
# 9 · (register 1038) launching from Search: Apple's "play" link (starts the title) before "open" (only its page)
T3 = {"data": {"channels": {"h": {"name": "HBO Max", "appBundleIds": ["com.wbd.stream"]}},
               "playables": {"1": {"channelId": "h", "punchoutUrls": {"open": "hbomax://open/x", "play": "hbomax://play/x"}}}}}
check("9 · Apple's play link is used where Apple gives one", C.parse_where(T3)[0]["url"], "hbomax://play/x")
C._get = real

# 10 · a series' episodes
RAW = [{"id": "e22", "seasonNumber": 2, "episodeNumber": 2, "title": "B", "duration": 1260, "releaseDate": 1222819200000},
       {"id": "e11", "seasonNumber": 1, "episodeNumber": 1, "title": "Pilot", "duration": 1140, "description": "Two physicists.",
        "images": {"contentImage": {"url": "https://is1.mzstatic.com/e/{w}x{h}.{f}", "width": 3840, "height": 2160}}},
       {"id": "e21", "seasonNumber": 2, "episodeNumber": 1, "title": "A"}, {"seasonNumber": 3, "episodeNumber": 1, "title": "no id"}]
pe = C.parse_episodes(RAW)
check("10 · seasons in order with how many episodes Apple lists for each", pe["seasons"], [{"n": 1, "count": 1}, {"n": 2, "count": 2}])
check("10 · episodes in order, each with its own id (one without an id is left out)", [e["id"] for e in pe["episodes"]], ["e11", "e21", "e22"])
check("10 · …number, title, minutes, year and a 16:9 picture",
      (pe["episodes"][0]["episode"], pe["episodes"][0]["title"], pe["episodes"][0]["minutes"], pe["episodes"][2]["date"], pe["episodes"][0]["image"]),
      (1, "Pilot", 19, 2008, "https://is1.mzstatic.com/e/480x270.jpg"))
pages = []
def _pg(path, extra):
    pages.append(extra.get("nextToken"))
    start = int(extra["nextToken"].split(":")[0])
    return {"data": {"totalEpisodeCount": 150, "episodes": [{"id": "x%d" % k, "seasonNumber": 1, "episodeNumber": k + 1} for k in range(start, min(start + 100, 150))]}}
C._get = _pg
check("10 · every page of a long series is read", (len(C.episodes("show1")["episodes"]), pages), (150, ["0:100", "100:100"]))
# 11 · one episode's links
EP = {"data": {"channels": {"h": {"name": "HBO Max", "appBundleIds": ["com.wbd.stream"]}, "p": {"name": "Prime Video", "appBundleIds": ["com.amazon.aiv.AIVApp"]}},
               "playables": {"1": {"channelId": "h", "punchoutUrls": {"open": "https://play.hbomax.com/page/x", "play": "https://play.hbomax.com/video/watch/x"}},
                             "2": {"channelId": "p", "punchoutUrls": {"open": "aiv://open", "play": "aiv://aiv/watch?x"}},
                             "3": {"channelId": "h", "punchoutUrls": {"play": "https://play.hbomax.com/video/watch/other"}}}}}
C._get = lambda path, extra: EP if path.startswith("/episodes/") else {}
check("11 · an episode's apps once each, with Apple's play link", C.episode("ep1")["where"],
      [{"name": "HBO Max", "bundle": "com.wbd.stream", "url": "https://play.hbomax.com/video/watch/x"}, {"name": "Prime Video", "bundle": "com.amazon.aiv.AIVApp", "url": "aiv://aiv/watch?x"}])
C._get = boom
check("11 · an unreachable catalogue says so, for episodes and for an episode",
      ("error" in C.episodes("show1"), "error" in C.episode("ep1")), (True, True))
C._get = real

SRV = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
ZIP = open(os.path.join(HERE, "..", "zipfiles.txt"), encoding="utf-8").read().split()
check("5 · (wiring) Core serves both routes and ships the module (SPELLING TEST)",
      ('parts in (["appletv", "search"], ["appletv", "title"], ["appletv", "nowplaying"], ["appletv", "episodes"], ["appletv", "episode"])' in SRV, "proos/atvcatalog.py" in ZIP), (True, True))

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

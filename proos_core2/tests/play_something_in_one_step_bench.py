"""'PLAY SOMETHING RELAXING IN THE OFFICE' — ONE STEP, PROVEN PLAYING, ANY SPEAKER — register 735.
Run: python3 tests/play_something_in_one_step_bench.py

Dave, 9 Oct 2026: "I asked it to play something relaxing in the office and it took over 13 steps and was
slow." Read on his box: the platform's recogniser hears it as HassMediaSearchAndPlay {search_query
"something relaxing", area Office} (verbatim below); the music engine's search for "relaxing" returns
playlists Spa, Pure Meditation, Acoustic Chill (names verbatim). Dave, 8:55 pm: "Remember this is to
support anything added not just my products."

DRIVEN: assist.chat() end to end — the platform's recogniser and agent stood in, the engine's search and
the speaker's state stood in, the model booby-trapped.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_music1_")

from proos import assist as A  # noqa: E402
from proos import direct as D  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


A.load_config = lambda: {"provider": "", "api_key": ""}            # no AI key at all: still instant
A._room_contents = lambda *a, **k: None
A.ToolRunner.MUSIC_PROOF_S = 2.0
A.time.sleep = lambda s: None
if hasattr(A, "set_prerender"):
    A.set_prerender(lambda t: None)

HEARD = {"intent": {"name": "HassMediaSearchAndPlay"}, "slots": {"search_query": "something relaxing", "area": "office"},
         "details": {"search_query": {"name": "search_query", "value": "something relaxing", "text": "something relaxing"},
                     "area": {"name": "area", "value": "Office", "text": "office"}},
         "targets": {"media_player.office_2_office_2": {"matched": True}, "media_player.office_office": {"matched": True}},
         "match": True, "sentence_template": "play {search_query} in [<the>] {area}", "unmatched_slots": {}, "source": "builtin"}
FOUND = {"artists": [], "albums": [{"uri": "apple_music://album/1065946325", "name": "Baby Lullaby"}],
         "tracks": [{"uri": "apple_music://track/1293671142", "name": "Relaxing"}],
         "playlists": [{"uri": "apple_music--x://playlist/pl.4f2b", "name": "Spa"},
                       {"uri": "apple_music--x://playlist/pl.e896", "name": "Pure Meditation"}],
         "radio": []}


class MA:
    def __init__(self, res=None, boom=False):
        self.res, self.boom, self.asked = res if res is not None else FOUND, boom, []

    def search(self, q, media_types=None, limit=8):
        self.asked.append(q)
        if self.boom:
            raise ConnectionError("engine timed out")
        return self.res


class Box:
    """Areas, registry and the speaker's state; records every service call."""
    def __init__(self, engine_player=True, plays=True):
        self.calls, self.engine_player, self.plays = [], engine_player, plays
        self.state = {"state": "idle", "attributes": {"media_title": "Beautiful Things"}}

    def area_registry(self):
        return [{"area_id": "office", "name": "Office"}, {"area_id": "family_room", "name": "Family Room"}]

    def device_registry(self):
        return [{"id": "d_sonos", "area_id": "office"}]

    def entity_registry(self):
        e = [{"entity_id": "media_player.office_office", "platform": "sonos", "device_id": "d_sonos"}]
        if self.engine_player:
            e.append({"entity_id": "media_player.office", "platform": "music_assistant", "device_id": "d_sonos"})
        return e

    def snapshot(self, eids):
        return {e: {"state": "idle"} for e in eids}

    def _req(self, method, path, payload=None):
        self.calls.append((method, path, payload))
        if method == "POST" and path.endswith("/music_assistant/play_media") and self.plays:
            self.state = {"state": "playing", "attributes": {"media_title": "Breathe"}}
        if method == "GET" and path.startswith("/api/states/"):
            return dict(self.state)
        return {}


class P:
    def load(self):
        return {"areas": {"office": {"d": 1}, "family_room": {"d": 1}}}


AGENT = []


def ws_for(reply=None):
    def ws(t, **f):
        if t == "conversation/agent/homeassistant/debug":
            return {"results": [HEARD]}
        if t == "conversation/process":
            AGENT.append(f.get("text"))
            return reply or {"response": {"response_type": "error", "data": {"code": "no_valid_targets"},
                                          "speech": {"plain": {"speech": "no"}}}}
        raise RuntimeError(t)
    return ws


def turn(box, ma, ws=None, text="play something relaxing in the office"):
    AGENT[:] = []
    getattr(A.ToolRunner, "_music_inflight", {}).clear()   # each case is its own evening (737)
    A._direct_cache["rooms"] = (0.0, None)
    D._LAST.update({"area": None, "ts": 0.0})
    return A.chat(box, ws or ws_for(), P(), {"id": "u", "is_owner": True}, text, ma=ma, session=text)


box, ma = Box(), MA()
r = turn(box, ma)
plays = [c for c in box.calls if c[1].endswith("/music_assistant/play_media")]
# RE-PINNED WITH CAUSE — DAVE'S RULING, 10 Oct ("I dont want to go back to you writing rules for each
# scenario") and the music design approved 11 Oct (register 753): ProOS no longer rewrites what was said
# ("something relaxing" → "relaxing" was one of those rules). The service is asked in the person's own words;
# the AI, when there is one, chooses or offers better words.
check("1 · ONE step: one search, one play — no model (there isn't even an AI key)", (ma.asked, len(plays), r.get("provider")),
      (["something relaxing"], 1, "direct"))
check("1 · the service is searched in the person's own words — ProOS rewrites nothing", ma.asked, ["something relaxing"])
check("2 · the pick: the engine's top playlist (Spa), on the room's music speaker, replacing the queue",
      plays[0][2], {"entity_id": "media_player.office", "media_id": "apple_music--x://playlist/pl.4f2b", "enqueue": "replace"})
check("3 · said only once the speaker reads back playing", r.get("reply"), "Office, playing Spa.")
check("3 · the act is in the audit, with what was asked and what was picked",
      [(a.get("tool"), a.get("asked"), a.get("picked")) for a in r.get("actions") or []],
      [("music_play", "something relaxing", "Spa")])
# THE CHOICE — RE-PINNED WITH CAUSE, register 757 (Dave 17:35 "go", after 756 on the box: the AI asked to
# choose from the literal words' results took the first playlist every time). The AI now turns the request
# into WHAT TO SEARCH FOR, before the search; the service ranks; a result carrying the name plays, else the
# service's top playlist (Dave's ruling 5). No AI: the person's own words are searched. No ProOS word lists.
R = A.ToolRunner(Box(), None, None, {"id": "u", "is_owner": True})
CAT = {
    "triple m": [{"id": "p1", "title": "Hits", "kind": "playlists", "play": True},
                 {"id": "r1", "title": "Triple M", "kind": "radio", "play": True}],
    "something relaxing": [{"id": "al1", "title": "Something Relaxing", "kind": "albums", "play": True},
                           {"id": "p0", "title": "Something relaxing", "kind": "playlists", "play": True}],
    "chill relaxing": [{"id": "t9", "title": "Calm", "kind": "tracks", "play": True},
                       {"id": "p2", "title": "Peaceful Piano", "kind": "playlists", "play": True}],
    "dinner cooking": [{"id": "p3", "title": "Dinner with Friends", "kind": "playlists", "play": True}],
}
ASKED = []


def SEARCH(words):
    ASKED.append(words)
    return CAT.get(words.lower(), [])


check("2 · no AI: the person's own words are searched, and a result carrying that name plays (a station here)",
      (R.choose_music("triple m", SEARCH), ASKED[-1]), ((CAT["triple m"][1], "name", "triple m"), "triple m"))
check("2 · no AI, NOTHING judges: a result titled the very words plays first (stated, not hidden — this is "
      "why a home should have an AI set up)", R.choose_music("something relaxing", SEARCH)[:2], (CAT["something relaxing"][0], "name"))
check("2 · no AI and no title match: the SERVICE's own top playlist (its ranking, not ProOS's)",
      R.choose_music("chill relaxing", SEARCH)[:2], (CAT["chill relaxing"][1], "service"))
_saved = A.load_config
A.load_config = lambda: {"provider": "claude", "api_key": "k"}
_saved_http = A._http_json
SENT = []


def _ai(answer):
    def h(url, payload, headers):
        SENT.append(payload["messages"][0]["content"])
        return {"content": [{"type": "text", "text": answer}]}
    return h


# RE-PINNED, register 857: a search already made in this bench is KEPT ten minutes (the words say "(kept)"); the AI's
# judgement is asked alongside, so a description still never plays an album merely titled with it.
def fresh():
    A.ToolRunner._music_searches.clear(); A.ToolRunner._ai_words_kept.clear()


A._http_json = _ai("SEARCH: chill relaxing")
fresh()
check("2 · with an AI, a description is turned into what to SEARCH for, and the service's top playlist for that plays",
      R.choose_music("something relaxing", SEARCH), (CAT["chill relaxing"][1], "ai-search", "chill relaxing"))
check("2 · …so an album merely TITLED 'Something Relaxing' is never played for 'something relaxing'", ASKED[-1], "chill relaxing")
check("2 · …asked with the person's words and the playlist ruling", ("something relaxing" in SENT[-1], "fitting playlist" in SENT[-1]), (True, True))
A._http_json = _ai("SEARCH: dinner cooking")
check("2 · 'something to cook to' → searched as the AI's words → a fitting playlist",
      R.choose_music("something to cook to", SEARCH), (CAT["dinner cooking"][0], "ai-search", "dinner cooking"))
A._http_json = _ai("NAME: Triple M")
check("2 · a NAME: the AI returns the name, and the result carrying it plays", R.choose_music("play triple m please", SEARCH)[:2],
      (CAT["triple m"][1], "ai-name"))
A._http_json = _ai("SEARCH: nothing anywhere")
fresh()
check("2 · the AI's words find nothing: the person's own words are searched instead",
      (R.choose_music("dinner cooking", SEARCH)[0], sorted(ASKED[-2:])), (CAT["dinner cooking"][0], ["dinner cooking", "nothing anywhere"]))   # 857: the person's words are searched alongside the AI, so the order is either
A._http_json = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("provider HTTP 500"))
check("2 · an AI that doesn't answer never stops the music: the person's words, the service's ranking",
      R.choose_music("triple m", SEARCH)[0:2][0], CAT["triple m"][1])
check("2 · …and the words say it was the name, kept or fresh", R.choose_music("triple m", SEARCH)[1].startswith("name"), True)
SEEN = []


def _openai(refuse):
    def h(url, payload, headers):
        SEEN.append((payload.get("model"), payload.get("reasoning")))
        if refuse and payload.get("reasoning"):
            raise RuntimeError("provider HTTP 400: Unsupported parameter: 'reasoning.effort'")
        return {"output": [{"content": [{"type": "output_text", "text": "SEARCH: x"}]}]}
    return h


A._QUICK_REFUSED.clear()
A._http_json = _openai(refuse=False)
A._one_answer({"provider": "openai", "api_key": "k", "model": "big", "fast_model": "small"}, "x", quick=True)
check("2 · quick: the installer's fast model, at the lowest reasoning effort", SEEN[-1], ("small", {"effort": "minimal"}))
SEEN[:] = []
A._http_json = _openai(refuse=True)
out = A._one_answer({"provider": "openai", "api_key": "k", "model": "big"}, "x", quick=True)
A._one_answer({"provider": "openai", "api_key": "k", "model": "big"}, "x", quick=True)
check("2 · a provider that refuses the quick setting is asked again without it, and it is remembered",
      (out, SEEN), ("SEARCH: x", [("big", {"effort": "minimal"}), ("big", None), ("big", None)]))
A.load_config, A._http_json = _saved, _saved_http
check("2 · nothing found → nothing played", R.choose_music("x", lambda w: [])[0], None)
check("2 · ProOS's own mood words and pick order are gone", (hasattr(A.ToolRunner, "music_pick"), hasattr(A.ToolRunner, "music_query")), (False, False))
# not playing → said plainly, no claim
box2 = Box(plays=False)
r = turn(box2, MA())
check("4 · the speaker never started: said plainly, no 'playing' claimed",
      (r.get("reply"), [a.get("tool") for a in r.get("actions") or []]),
      ("I couldn't do that — the speaker didn't start playing Spa (it says idle).", ["music_play"]))
# engine down — RE-PINNED, register 857: a search kept from ten minutes ago still serves (the service is only asked
# again for the play); with nothing kept, the engine not answering is said plainly as before.
fresh()
r = turn(Box(), MA(boom=True))
check("4 · the engine not answering: said plainly", r.get("reply"), "I couldn't do that — music isn't answering right now.")
# RE-PINNED, register 879 (14 Oct 2026). Register 735 handed a room with no music-engine player to the platform's own
# search-and-play by RE-SPEAKING the sentence; since 923 the platform matches ProOS's OWN music sentence first, so that
# hand-off came straight back to Core with no room ("Which room?" — seen on the rig). The room's Sonos that did not
# answer IS the answer, said plainly; the sentence is never handed back. (The platform's play intent BY NAME is the
# design for a room whose speaker can't search; it waits on a read of the platform's intent route on the box.)
box3 = Box(engine_player=False)
r = turn(box3, MA(), ws_for())
check("5 · a room whose speaker didn't answer and no music engine: said plainly, the sentence never handed back to the platform",
      (AGENT, r.get("reply")), ([], "I couldn't do that — the Office speaker didn't answer."))
r = turn(Box(), None, ws_for())
check("5 · …and a home with no music engine at all: the same, never a loop into ProOS's own sentence",
      (AGENT, r.get("reply")), ([], "I couldn't do that — the Office speaker didn't answer."))
# no room → Assist (certainty or nothing)
rec = dict(HEARD, slots={"search_query": "jazz"}, details={"search_query": {"name": "search_query", "value": "jazz", "text": "jazz"}})
check("6 · no room said and none certain: not the fast road", D.resolve_platform(rec, "play jazz", None, [("office", "Office")], ()), None)
check("6 · the room the person is certainly in counts",
      D.resolve_platform(rec, "play jazz", {"area_id": "office", "area_name": "Office", "confidence": "certain"},
                         [("office", "Office")], ())["args"], {"area_id": "office", "query": "jazz"})
# REGISTER 876 (Dave 14 Oct 16:20: on the Bedroom page "play Adele" asked which room — since 923's own "play {music}" sentence,
# matched by the platform ahead of its built-in one, was handed to the platform's agent, which has no page): ProOS's own
# music sentence is ProOS's — the words, the room from the words or the certain room, Core's music road.
# the platform's debug recogniser reports a trigger match with NO slots (read on the box 16:50) — the words come from the text
MINE = {"match": True, "source": "trigger", "sentence_template": "(play some|play me|listen to|put on|play) {music}"}
check("6b · ProOS's own 'play {music}' sentence from the Bedroom page: Core's music road, the page's room",
      D.resolve_platform(MINE, "play adele", {"area_id": "bedroom", "area_name": "Bedroom", "confidence": "certain"}, [("office", "Office"), ("bedroom", "Bedroom")], ()),
      {"tool": "music_search_play", "args": {"area_id": "bedroom", "query": "adele"}, "matched": "platform:music", "say": None})
check("6b · the room in the words wins over the page", D.resolve_platform(MINE, "play adele in the office", {"area_id": "bedroom", "confidence": "certain"}, [("office", "Office"), ("bedroom", "Bedroom")], ())["args"],
      {"area_id": "office", "query": "adele"})
check("6b · 'Play some Adele' (as Dave said it, 16:46): the words after the sentence's own verb", D.resolve_platform(MINE, "Play some Adele", {"area_id": "bedroom", "confidence": "certain"}, [("bedroom", "Bedroom")], ())["args"],
      {"area_id": "bedroom", "query": "adele"})
check("6b · no room anywhere: declined — the platform's own door answers (and asks which room)", D.resolve_platform(MINE, "play adele", None, [("office", "Office")], ()), None)

# the AI road gets the one-step tool too
names = [t["name"] for t in A.TOOLS]
check("7 · the AI road is offered the same one step (music_search_play)", "music_search_play" in names)
# RE-PINNED WITH CAUSE, register 753: the one step now plays through the room's OWN speaker first (a Sonos
# home needs no music engine), so it is offered to the AI road in every home; it hands back itself.
check("7 · …in every home — no longer only when there is a music engine", A._TOOL_GATES.get("music_search_play"), None)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

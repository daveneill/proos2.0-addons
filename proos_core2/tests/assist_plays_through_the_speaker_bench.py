"""ASSIST PLAYS THROUGH THE ROOM'S OWN SPEAKER — music design stage 3, register 753.
Run: python3 tests/assist_plays_through_the_speaker_bench.py

Dave approved the music design 11 Oct 2026 (05:55): the room's own speaker with the home's own accounts
first; ProOS Music only where the installer added it; a NAME plays what is named, a DESCRIPTION is the AI's
choice — the best-fitting playlist; no rules per scenario; what is said is what the speaker shows.
DRIVEN: assist.chat() end to end — the platform's recogniser, the speaker-music service (stage 1, proven on
the box in 749/752) and the AI stood in; the model road booby-trapped.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_spk3_")

from proos import assist as A        # noqa: E402
from proos import direct as D        # noqa: E402
from proos import speakermusic as S  # noqa: E402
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


A.load_config = lambda: {"provider": "", "api_key": ""}
A._room_contents = lambda *a, **k: None
A.time.sleep = lambda s: None
# REGISTER 1538: this bench makes sleep a no-op, so the check after a play (a real-clock wait on a stand-in speaker that never
# plays) spins for its whole wait in the background and fills memory with the stand-in's call log. The wait is plumbing; it is
# set short here for the whole bench (it was set to this same value at check 3 only). No check is changed by it.
from proos import voicecheck as _vck_early  # noqa: E402
_vck_early.PLAY_WAIT_S = 0.6
if hasattr(A, "set_prerender"):
    A.set_prerender(lambda t: None)


class Acct:
    def __init__(self, sid, serial, nick="", token=""):
        self.service_id, self.serial_number, self.nickname, self.token = sid, serial, nick, token


ACCTS = [Acct(303, 1), Acct(12, 2, "Dave", "t"), Acct(204, 3, "Dave", "t"), Acct(12, 7, "Ryan", "t")]
NAMES = {303: "Sonos Radio", 12: "Spotify", 204: "Apple Music"}

# ── pick_service, from the speaker's own state ──
check("0 · the service the speaker is PLAYING is searched (its own address: sid=204)",
      S.pick_service(ACCTS, NAMES, "x-sonos-http:song%3a1.mp4?sid=204&flags=8232&sn=3"), (204, 3))
check("0 · nothing playing: the first service with a signed-in first account (Sonos Radio needs none) — Spotify, Dave",
      S.pick_service(ACCTS, NAMES, ""), (12, 2))
check("0 · a home with no service at all: nothing", S.pick_service([], NAMES, ""), None)
check("0 · which speakers the service can talk to is the SERVICE's answer (a fact about its library), not Assist's",
      (S.can_speak({"entity_id": "media_player.office_office", "platform": "sonos"}),
       S.can_speak({"entity_id": "media_player.kitchen", "platform": "apple_tv"}),
       S.can_speak({"entity_id": "sensor.sonos_x", "platform": "sonos"})), (True, False, False))

RESULTS = {
    "pink": [{"category": "artists", "items": [{"id": "art:pink", "title": "P!nk", "open": True, "play": None}]},
             {"category": "playlists", "items": [{"id": "pl:pinkess", "title": "P!nk Essentials", "open": True, "play": None},
                                                {"id": "pl:pinkx", "title": "pink", "open": True, "play": None}]}],
    "something to cook to": [{"category": "tracks", "items": [{"id": "tr:gotye", "title": "Somebody That I Used to Know", "play": True}]},
                             {"category": "playlists", "items": [{"id": "pl:ccr", "title": "Creedence Clearwater Revival Essentials", "play": None},
                                                                 {"id": "pl:cook", "title": "Cooking Jazz", "play": None}]}],
    "triple m": [{"category": "Station", "items": [{"id": "st:r", "title": "Triple R", "play": True},
                                                   {"id": "st:j", "title": "triple j", "play": True},
                                                   {"id": "st:m", "title": "Triple M Radio", "play": True}]}],
    "dinner cooking": [{"category": "playlists", "items": [{"id": "pl:dinner", "title": "Dinner with Friends", "play": None}]}],
}
LOG = {"search": [], "play": [], "connect": 0}
MODE = {"reach": True, "plays": True}


class Sp:
    household_id = "HH"
    player_name = "Office"


def _connect(client, net, eid):
    LOG["connect"] += 1
    if not MODE["reach"]:
        raise S.SpeakerMusicError("the speaker didn't answer")
    return Sp()


S.connect = _connect
S.network_info = lambda: {}
S.accounts_of = lambda sp: (ACCTS, "kept")
S.service_names = lambda sp: NAMES
S.home_time_zone = lambda c: "Australia/Melbourne"
# register 778: Assist searches only a service that ANSWERS — the speaker's measured list, stood in with all of them
_real_list = S.list_services
S.services = lambda sp: {"services": _real_list(ACCTS, NAMES)}
S.search = lambda sp, sid, q, acct=None, tz=None, **k: (LOG["search"].append((sid, q, acct)) or {"results": RESULTS.get(q.lower(), [])})
S.play = lambda sp, sid, item, acct=None, tz=None, **k: (LOG["play"].append((sid, item, acct)) or
                                                        {"ok": MODE["plays"], "state": "PLAYING" if MODE["plays"] else "STOPPED",
                                                         "title": item, "queued": 50, "seconds": 1.5})

_svc = S.services
S.services = lambda sp: {"services": [x for x in _real_list(ACCTS, NAMES) if x["service_id"] != 12]}
check("0b · register 778: a service that doesn't ANSWER (here Spotify) is never the one searched for a spoken request",
      S.assist_service(Sp(), {})[:2], (303, 1))
check("0c · register 862: the services Assist tries, in order — the one playing first, then every other that answers",
      [x[0] for x in S.assist_services(Sp(), {"media_content_id": "x?sid=303&sn=1"})][:2], [303, 12] if 12 in [x["service_id"] for x in S.services(Sp())["services"]] else [303])
S.services = _svc

HEARD = lambda q: {"intent": {"name": "HassMediaSearchAndPlay"}, "slots": {"search_query": q, "area": "office"},  # noqa: E731
                   "details": {"search_query": {"name": "search_query", "value": q, "text": q},
                               "area": {"name": "area", "value": "Office", "text": "office"}},
                   "targets": {}, "match": True, "sentence_template": "play {search_query} in [<the>] {area}",
                   "unmatched_slots": {}, "source": "builtin"}


class Box:
    def __init__(self, engine=False):
        self.calls, self.engine = [], engine

    def area_registry(self):
        return [{"area_id": "office", "name": "Office"}]

    def device_registry(self):
        return [{"id": "d1", "area_id": "office"}]

    def entity_registry(self):
        e = [{"entity_id": "media_player.office_office", "platform": "sonos", "device_id": "d1"}]
        if self.engine:
            e.append({"entity_id": "media_player.office", "platform": "music_assistant", "device_id": "d1"})
        return e

    def snapshot(self, eids):
        return {e: {"state": "idle"} for e in eids}

    def _req(self, m, p, b=None):
        self.calls.append((m, p, b))
        if m == "GET" and p.startswith("/api/states/"):
            return {"state": "idle", "attributes": {}}
        return {}


class P:
    def load(self):
        return {"areas": {"office": {"d": 1}}}


class MA:
    def __init__(self):
        self.asked = []

    def search(self, q, media_types=None, limit=8):
        self.asked.append(q)
        return {"playlists": [{"uri": "apple_music://playlist/spa", "name": "Spa"}]}


def turn(q, box=None, ma=None):
    LOG["search"][:], LOG["play"][:] = [], []
    LOG.pop("svc", None)
    MS.forget(); MS.forget_services()          # register 863: each turn asks the services afresh
    getattr(A.ToolRunner, "_music_inflight", {}).clear()
    A._direct_cache["rooms"] = (0.0, None)
    D._LAST.update({"area": None, "ts": 0.0})

    def ws(t, **f):
        if t == "conversation/agent/homeassistant/debug":
            return {"results": [HEARD(q)]}
        raise RuntimeError(t)
    text = "play %s in the office" % q
    return A.chat(box or Box(), ws, P(), {"id": "u", "is_owner": True}, text, ma=ma, session=text)


# 1 · a NAME: what is named plays, through the speaker, with the home's account — no AI, no model
r = turn("pink")
# RE-PINNED, register 863 (Dave 14 Oct 10:49 "it searches all the added services"): EVERY service of the speaker is asked at once
check("1 · 'play pink' searches EVERY service the room's speaker has, at once, in the person's words (Apple Music isn't signed in here, so it isn't one)",
      sorted(LOG["search"]), sorted([(303, "pink", 1), (12, "pink", 2)]))
check("1 · …and plays the result NAMED exactly that (the playlist 'pink', not the artist 'P!nk')", LOG["play"], [(12, "pl:pinkx", 2)])
# RE-PINNED, register 857 (build 5): the reply is given when the speaker TAKES the music ("Office, pink."), and the
# speaker's own state is checked afterwards (856) — a wrong claim reaches the dashboards (see 3 below).
# RE-PINNED, register 863: what is said names WHERE it plays ("on Spotify") — Dave 10:42 "it does not say … where it's playing it from"
check("1 · said once the speaker takes it, with the service — instant road, no model", (r.get("reply"), r.get("provider")), ("Office, pink on Spotify.", "direct"))
check("1 · the audit says what was asked, what was played, how it was chosen and on which service",
      [(a.get("asked"), a.get("picked"), a.get("chosen_by"), a.get("service")) for a in r.get("actions") or []],
      [("pink", "pink", "said, exact", "Spotify")])   # 872: the words as said hit exactly — the AI was not waited for

# 1a · REGISTER 862 (seen on the box, 14 Oct): speech heard "Beck's top 100" for the Office's favourite Bec's Top 100 —
# a spoken name close to one of the room speaker's favourites IS that favourite, played through the platform, no service.
class FavBox(Box):
    def _req(self, m, p, b=None):
        if m == "GET" and p.endswith("/proos_voice_favourites"):
            return {"variables": {"said": {"office|1": {"say": "Office, Bec’s Top 100.", "area": "office", "entity_id": "media_player.office_office",
                                                         "name": "Bec’s Top 100", "media_content_id": "FV:2/16", "media_content_type": "favorite_item_id", "room": "Office"}}}}
        return super()._req(m, p, b)

    def call_service(self, domain, service, entity_id, data=None):
        LOG.setdefault("svc", []).append((domain, service, entity_id, data))


r = turn("Beck's top 100", box=FavBox())
check("1a · 'play Beck's top 100' (as speech heard it): the service is searched too, finds nothing by that name, so the ONE fit — the favourite Bec's Top 100 — plays through the platform",
      (LOG["search"][0][1], LOG.get("svc", [])[-1:], r.get("reply")),
      ("Beck's top 100", [("media_player", "play_media", "media_player.office_office", {"media_content_id": "FV:2/16", "media_content_type": "favorite_item_id"})], "Office, Bec’s Top 100."))
r = turn("beck", box=FavBox())
check("1a · a short word that merely resembles a favourite is NOT taken for it (searched instead, nothing played)", (LOG["search"] != [], LOG.get("svc", [])[-1:]), (True, []))
# 1a · Dave 10:01: "it needs to differentiate between a Favourite, song, album, playlist or radio — if it doesn't then it should ask"
RESULTS["bec's top 100"] = [{"category": "playlists", "items": [{"id": "pl:bec", "title": "Bec's Top 100", "play": None}]},
                            {"category": "tracks", "items": [{"id": "tr:bec", "title": "Bec's Top 100", "play": True}]}]
A.ToolRunner._music_searches.clear()
r = turn("Bec's top 100", box=FavBox())
check("1a · several fits across kinds: it ASKS — the favourite, the playlist, the song — and plays nothing yet",
      (r.get("reply"), LOG["play"], LOG.get("svc", [])[-1:]),
      ("I found Bec’s Top 100 as a favourite, a song on Spotify or a playlist on Spotify. Which would you like?", [], []))   # 863: the kinds in the design's order — song before playlist. Re-pinned 970yy (24 Oct): one name is said once (Dave: "it suggests the same thing on spotify twice")
r2 = A.chat(FavBox(), lambda t, **f: (_ for _ in ()).throw(RuntimeError(t)), P(), {"id": "u", "is_owner": True}, "the playlist", session="play Bec's top 100 in the office")
check("1a · 'the playlist' answers the question: the playlist plays, no new search", (LOG["play"][-1][1], r2.get("reply"), r2.get("provider")), ("pl:bec", "Office, Bec's Top 100 on Spotify.", "plan"))
r3 = A.chat(FavBox(), lambda t, **f: (_ for _ in ()).throw(RuntimeError(t)), P(), {"id": "u", "is_owner": True}, "the playlist", session="play Bec's top 100 in the office")
check("1a · once answered, the question is gone — the same words are an ordinary turn (here: nothing recognised, no play)", r3.get("provider") != "plan", True)
A.ToolRunner._music_searches.clear()
turn("Bec's top 100", box=FavBox())
r4 = A.chat(FavBox(), lambda t, **f: (_ for _ in ()).throw(RuntimeError(t)), P(), {"id": "u", "is_owner": True}, "the first one", session="play Bec's top 100 in the office")
check("1a · 'the first one' picks by place — the favourite", (r4.get("reply"), LOG.get("svc", [])[-1][3]["media_content_id"]), ("Office, Bec’s Top 100.", "FV:2/16"))
RESULTS.pop("bec's top 100")
# 1a2 · REGISTER 1538 (Dave's box, the Office runs 28 Nov: "Play Triple M 80s" — his own favourite of exactly that name —
# "I found Triple M 80s as a favourite or a station on Triple M. Which would you like?"). A favourite and a STATION of the very
# same name are one thing, not a choice: the favourite plays. A favourite beside a song or a playlist of that name still asks.
RESULTS["bec's top 100"] = [{"category": "Station", "items": [{"id": "st:bec", "title": "Bec's Top 100", "play": True}]}]
A.ToolRunner._music_searches.clear(); LOG.pop("svc", None)
r = turn("Bec's top 100", box=FavBox())
check("1a2 · a favourite and a station of the very same name: the favourite plays — nothing is asked",
      (r.get("reply"), LOG["play"], [x[3]["media_content_id"] for x in LOG.get("svc", [])]), ("Office, Bec’s Top 100.", [], ["FV:2/16"]))
RESULTS.pop("bec's top 100")
LOG.pop("svc", None)
# 1a · register 862: a service that finds nothing hands to the next signed-in service; nothing anywhere is said with the names
_as, _se = S.assist_services, S.search
S.assist_services = lambda sp, attrs: [(303, 1, "Sonos Radio"), (12, 2, "Spotify")]
S.search = lambda sp, sid, q, acct=None, tz=None, **k: (LOG["search"].append((sid, q, acct)) or {"results": RESULTS.get(q.lower(), []) if sid == 12 else []})
A.ToolRunner._music_searches.clear()
r = turn("pink")
# RE-PINNED, register 863: both are asked at once; Spotify has it and plays it
check("1a · Sonos Radio finds nothing for 'pink', Spotify (asked at the same time) has it and plays it", (sorted(x[0] for x in LOG["search"]), LOG["play"][-1][0], r.get("reply")), ([12, 303], 12, "Office, pink on Spotify."))
A.ToolRunner._music_searches.clear()
r = turn("zzqx nothing")
# RE-PINNED, register 863: streaming services are named before radio (the home's order) — and NEVER the top result
check("1a · nothing anywhere: said with the services tried, not 'just then'", r.get("reply"), "I couldn't do that — nothing found for zzqx nothing on Spotify or Sonos Radio.")
RESULTS["zzqx nothing"] = [{"category": "stations", "items": [{"id": "st:csbc", "title": "CSBC Life", "play": True}]}]
A.ToolRunner._music_searches.clear()
r = turn("zzqx nothing")
check("1a · register 863 (seen on the box 14 Oct 10:35: 'Netflix' played CSBC Life): a result that doesn't carry the name is NOT played — nothing is",
      (LOG["play"], r.get("reply")), ([], "I couldn't do that — nothing found for zzqx nothing on Spotify or Sonos Radio."))
RESULTS.pop("zzqx nothing")
S.assist_services, S.search = _as, _se
A.ToolRunner._music_searches.clear()

# 1b · REGISTER 770 (seen on the Marantz, 766): no title IS the name and the first result is the wrong station —
# the result CARRYING the name plays (its title begins with the name's words), not the service's first
r = turn("triple m")
check("1b · 'play triple m': Triple M Radio plays — not Triple R, the service's first result", (LOG["play"], r.get("reply")),
      ([(12, "st:m", 2)], "Office, Triple M Radio on Spotify."))

# 1b2 · REGISTER 872 (seen on the box 14 Oct 14:48: "play triple m" played an obscure Spotify artist called Triple M): the room's
# favourites beginning with the words ("Triple M 80s") make it a station family — an exact STATION wins over the artist.
RESULTS["triple m"] = [{"category": "artists", "items": [{"id": "art:tm", "title": "Triple M", "open": True, "play": None}]},
                       {"category": "Station", "items": [{"id": "st:tm", "title": "Triple M", "play": True}]}]
class TMBox(FavBox):
    def _req(self, m, p, b=None):
        if m == "GET" and p.endswith("/proos_voice_favourites"):
            return {"variables": {"said": {"office|7": {"say": "Office, Triple M 80s.", "area": "office", "entity_id": "media_player.office_office",
                                                         "name": "Triple M 80s", "media_content_id": "FV:2/30", "media_content_type": "favorite_item_id", "room": "Office"}}}}
        return Box._req(self, m, p, b)
r = turn("triple m", box=TMBox())
check("1b2 · 'play triple m' with Triple M 80s among the room's favourites: the STATION Triple M plays, not the artist", (LOG["play"], r.get("reply")), ([(12, "st:tm", 2)], "Office, Triple M on Spotify."))
r = turn("triple m")
check("1b2 · with no such favourite the artist rule stands", LOG["play"], [(12, "art:tm", 2)])
RESULTS["triple m"] = [{"category": "Station", "items": [{"id": "st:r", "title": "Triple R", "play": True}, {"id": "st:j", "title": "triple j", "play": True}, {"id": "st:m", "title": "Triple M Radio", "play": True}]}]

# 1c · REGISTER 863: an ARTIST named exactly plays as the artist (their music on the streaming service), not a station of soundalikes
RESULTS["p!nk"] = [{"category": "artists", "items": [{"id": "art:pink", "title": "P!nk", "open": True, "play": None}]},
                   {"category": "stations", "items": [{"id": "st:pinkradio", "title": "P!nk Radio", "play": True}]}]
r = turn("p!nk")
check("1c · 'play P!nk': the artist P!nk plays (an exact title), not P!nk Radio", (LOG["play"], r.get("reply")), ([(12, "art:pink", 2)], "Office, P!nk on Spotify."))
RESULTS.pop("p!nk")
# 1d · REGISTER 863: a name that is an APP in that room is the app, however the sentence began (apps win over music)
_ain, _tal = A.ToolRunner._app_in_room, A.ToolRunner.t_app_launch
A.ToolRunner._app_in_room = lambda self, area, words: "Netflix" if words.lower() == "netflix" else None
A.ToolRunner.t_app_launch = lambda self, args: (LOG.setdefault("app", []).append(args) or {"ok": True, "launched": "Netflix", "say": "Office, Netflix."})
r = turn("netflix")
check("1d · 'play Netflix in the office': Netflix OPENS in the office — no service is searched", (LOG.get("app"), LOG["search"], r.get("reply")),
      ([{"area_id": "office", "app": "Netflix"}], [], "Office, Netflix."))
A.ToolRunner._app_in_room, A.ToolRunner.t_app_launch = _ain, _tal

# 2 · a DESCRIPTION: the AI turns it into what to search for (register 757); the service ranks; its top playlist plays
A.load_config = lambda: {"provider": "claude", "api_key": "k"}
_h = A._http_json
A._http_json = lambda url, payload, headers: {"content": [{"type": "text", "text": "SEARCH: dinner cooking"}]}
r = turn("something to cook to")
# RE-PINNED, register 857: the AI and the search of the words as said run at the same time, then the AI's words are searched
check("2 · 'something to cook to': the services are searched with the AI's words (alongside the words as said, never instead of the AI)",
      (12, "dinner cooking", 2) in LOG["search"], True)
check("2 · …and its top playlist plays, said from the speaker", (LOG["play"], r.get("reply")),
      ([(12, "pl:dinner", 2)], "Office, Dinner with Friends on Spotify."))
check("2 · the audit carries what was asked AND what was searched",
      [(a.get("asked"), a.get("searched"), a.get("chosen_by")) for a in r.get("actions") or []],
      [("something to cook to", "dinner cooking", "ai-search")])
# 2b · REGISTER 1531 (Dave 28 Nov, the Office run 1520: "Play something relaxing" → "Office, Something Relaxing on Spotify." —
# an artist CALLED that; "some jazz" → Queen's album "Jazz"). The cause was 872's shortcut: an exact title for the words as
# said was played without waiting for the AI's reading. His ruling 14:19 "B": the AI's reading ALWAYS decides, asked of a
# small fast model for that one line only.
RESULTS["something relaxing"] = [{"category": "artists", "items": [{"id": "art:sr", "title": "Something Relaxing", "open": True, "play": None}]},
                                 {"category": "tracks", "items": [{"id": "tr:sr", "title": "Something Relaxing", "play": True}]}]
RESULTS["relaxing chill"] = [{"category": "playlists", "items": [{"id": "pl:chill", "title": "Chill Vibes", "play": None}]}]
ASKED_MODELS = []
A.ToolRunner._ai_words_kept.clear()
A._http_json = lambda url, payload, headers: (ASKED_MODELS.append(payload.get("model")) or
                                              {"content": [{"type": "text", "text": "SEARCH: relaxing chill"}]})
r = turn("something relaxing")
check("2b · 'something relaxing' — a thing CALLED that exists (an artist, a song): the AI's reading still decides; the playlist for the mood plays",
      (LOG["play"], r.get("reply")), ([(12, "pl:chill", 2)], "Office, Chill Vibes on Spotify."))
check("2b · …chosen by the AI's reading, and the audit says so",
      [(a.get("asked"), a.get("searched"), a.get("chosen_by")) for a in r.get("actions") or []],
      [("something relaxing", "relaxing chill", "ai-search")])
check("2b · the one-line reading is asked of the small fast model, not the main one", ASKED_MODELS, ["claude-haiku-5-5"])
A.ToolRunner._ai_words_kept.clear(); ASKED_MODELS[:] = []
A._http_json = lambda url, payload, headers: (ASKED_MODELS.append(payload.get("model")) or
                                              {"content": [{"type": "text", "text": "NAME: Pink"}]})
r = turn("pink")
check("2b · a NAME the AI reads as a name plays what is named — and the services are not searched a second time for the same words",
      (LOG["play"], sorted(LOG["search"])), ([(12, "pl:pinkx", 2)], sorted([(303, "pink", 1), (12, "pink", 2)])))
check("2b · …audited as the AI's name, exact", [a.get("chosen_by") for a in r.get("actions") or []], ["ai-name, exact"])
A.ToolRunner._ai_words_kept.clear(); ASKED_MODELS[:] = []


def _fast_refused(url, payload, headers):
    ASKED_MODELS.append(payload.get("model"))
    if payload.get("model") == "claude-haiku-5-5":
        raise RuntimeError("HTTP 404 model not found")
    return {"content": [{"type": "text", "text": "SEARCH: relaxing chill"}]}


A._http_json = _fast_refused
r = turn("something relaxing")
check("2b · if the fast model is refused, the main model is asked once — the reading is not lost",
      (LOG["play"], ASKED_MODELS[0], len(ASKED_MODELS), ASKED_MODELS[-1] != "claude-haiku-5-5"), ([(12, "pl:chill", 2)], "claude-haiku-5-5", 2, True))
A.ToolRunner._ai_words_kept.clear(); ASKED_MODELS[:] = []
A.load_config = lambda: {"provider": "claude", "api_key": "k", "fast_model": "claude-sonnet-5-5"}
A._http_json = lambda url, payload, headers: (ASKED_MODELS.append(payload.get("model")) or
                                              {"content": [{"type": "text", "text": "SEARCH: relaxing chill"}]})
turn("something relaxing")
check("2b · an installer's own fast model, when one is set in Pro, is the one asked", ASKED_MODELS, ["claude-sonnet-5-5"])
A.ToolRunner._ai_words_kept.clear()
A._http_json, A.load_config = _h, (lambda: {"provider": "", "api_key": ""})

# 2c · REGISTER 1533 (Dave 28 Nov 14:49 "yes go", after the Office re-run 1532): "Play Adele on Spotify" played from Apple Music —
# the service he NAMED was not honoured (the first service that had it played). The home's own service names decide: words that
# end "on <one of this speaker's services>" are searched for without that tail, and only that service's answers count.
r = turn("pink on sonos radio")
check("2c · 'pink on Sonos Radio': the services are asked for 'pink' — not for 'pink on sonos radio'",
      sorted(set(x[1] for x in LOG["search"])), ["pink"])
check("2c · …and it plays from the service that was NAMED, though Spotify (first in the order) has it too",
      (LOG["play"], r.get("reply")), ([(303, "pl:pinkx", 1)], "Office, pink on Sonos Radio."))
r = turn("pink on the moon")
check("2c · words that end 'on <something that is not one of the speaker's services>' are left whole — a title may say 'on'",
      sorted(set(x[1] for x in LOG["search"])), ["pink on the moon"])

# 2d · REGISTER 1533: "something like Fleetwood Mac" and "more like this" found nothing or played a thing CALLED that (1520 R1,
# R4). The AI's one-line reading has a third answer — LIKE: <whose kind of music> — told what the speaker is playing, and the
# services are asked for that artist's Radio.
RESULTS["fleetwood mac radio"] = [{"category": "playlists", "items": [{"id": "pl:fmess", "title": "Fleetwood Mac Essentials", "play": None},
                                                                      {"id": "pl:fmr", "title": "Fleetwood Mac Radio", "play": None}]}]
RESULTS["something like fleetwood mac"] = []
RESULTS["arctic monkeys radio"] = [{"category": "playlists", "items": [{"id": "pl:amr", "title": "Arctic Monkeys Radio", "play": None}]}]
RESULTS["more like this"] = [{"category": "albums", "items": [{"id": "al:mlt", "title": "More Like This", "play": True}]}]
A.load_config = lambda: {"provider": "claude", "api_key": "k"}
PROMPTS = []
A.ToolRunner._ai_words_kept.clear()
A._http_json = lambda url, payload, headers: (PROMPTS.append(payload["messages"][0]["content"]) or
                                              {"content": [{"type": "text", "text": "LIKE: Fleetwood Mac"}]})
r = turn("something like fleetwood mac")
check("2d · 'something like Fleetwood Mac': the services are asked for Fleetwood Mac's Radio, and THAT plays — not the artist's own Essentials",
      (LOG["play"], r.get("reply")), ([(12, "pl:fmr", 2)], "Office, Fleetwood Mac Radio on Spotify."))
check("2d · …audited as the AI's reading", [(a.get("asked"), a.get("chosen_by")) for a in r.get("actions") or []],
      [("something like fleetwood mac", "ai-like")])


class PlayingBox(Box):
    def _req(self, m, p, b=None):
        if m == "GET" and p.startswith("/api/states/"):
            self.calls.append((m, p, b))
            return {"state": "playing", "attributes": {"media_title": "Do I Wanna Know?", "media_artist": "Arctic Monkeys"}}
        return Box._req(self, m, p, b)


A.ToolRunner._ai_words_kept.clear(); PROMPTS[:] = []
A._http_json = lambda url, payload, headers: (PROMPTS.append(payload["messages"][0]["content"]) or
                                              {"content": [{"type": "text", "text": "LIKE: Arctic Monkeys"}]})
r = turn("more like this", box=PlayingBox())
check("2d · 'more like this': the AI is TOLD what the speaker is playing", "Do I Wanna Know?" in PROMPTS[0] and "Arctic Monkeys" in PROMPTS[0], True)
check("2d · …and that artist's Radio plays — not the album called 'More Like This'",
      (LOG["play"], r.get("reply")), ([(12, "pl:amr", 2)], "Office, Arctic Monkeys Radio on Spotify."))
A.ToolRunner._ai_words_kept.clear()
A._http_json, A.load_config = _h, (lambda: {"provider": "", "api_key": ""})

# 2e · REGISTER 1534 (read in Core's log on Dave's box, 28 Nov 14:58, 1.0.1616: "music words: the AI answered in 0.9s ('')" —
# the small model gave NOTHING for "something relaxing", so the words as said stood and the artist called Something Relaxing
# played again). An answer that is not a reading is not an answer: the main model is asked once.
A.ToolRunner._ai_words_kept.clear(); ASKED_MODELS[:] = []
A.load_config = lambda: {"provider": "claude", "api_key": "k"}


def _small_says_nothing(url, payload, headers):
    ASKED_MODELS.append(payload.get("model"))
    return {"content": [{"type": "text", "text": "" if payload.get("model") == "claude-haiku-5-5" else "SEARCH: relaxing chill"}]}


A._http_json = _small_says_nothing
r = turn("something relaxing")
check("2e · the small model answers with nothing → the main model is asked once, and its reading decides",
      (LOG["play"], ASKED_MODELS[0], len(ASKED_MODELS)), ([(12, "pl:chill", 2)], "claude-haiku-5-5", 2))
A.ToolRunner._ai_words_kept.clear(); ASKED_MODELS[:] = []
A._http_json = lambda url, payload, headers: (ASKED_MODELS.append(payload.get("model")) or {"content": [{"type": "text", "text": "I think they want calm music."}]})
r = turn("something relaxing")
check("2e · an answer that is not one of the three readings, from both models: asked twice and no more — then the words as said, as before",
      (len(ASKED_MODELS), LOG["play"]), (2, [(12, "art:sr", 2)]))
# 2g · REGISTER 1541 (Dave 28 Nov 15:49 "1. yes" — his own playlists first; the Office runs: "Play Chill House 2026" played
# Apple Music's playlist of that name, not his own on Spotify). READ ON HIS BOX: Spotify's own tree, Your Music › Playlists (46),
# holds "Chill House 2026 🌴🌊🎧 | Chill Hits, Deep House Covers, Good Vibes Only" — its title BEGINS with the words; the
# catalogue has an album titled exactly the words.
LIB = {12: [{"id": "lib:ch", "title": "Chill House 2026  🌴🌊🎧 | Chill Hits, Deep House Covers", "type": "playlist", "open": True},
            {"id": "lib:leg", "title": "Legendary", "type": "playlist", "open": True},
            {"id": "lib:pf", "title": "Pink Floyd deep cuts", "type": "playlist", "open": True},
            {"id": "lib:fm", "title": "Fleetwood Mac for the car", "type": "playlist", "open": True}]}
LIBCALLS = []
S.library_playlists = lambda sp, sid, acct=None, tz=None, **k: (LIBCALLS.append(sid) or list(LIB.get(int(sid), [])))
MS._library.clear()
RESULTS["chill house 2026"] = [{"category": "albums", "items": [{"id": "al:ch", "title": "Chill House 2026", "play": True}]},
                               {"category": "playlists", "items": [{"id": "pl:ch", "title": "Chill House 2026", "play": None}]}]
RESULTS["legendary"] = [{"category": "tracks", "items": [{"id": "tr:leg", "title": "Legendary", "play": True}]}]
RESULTS["fleetwood mac"] = [{"category": "artists", "items": [{"id": "art:fm", "title": "Fleetwood Mac", "open": True, "play": None}]}]
r = turn("chill house 2026")
check("2g · 'Chill House 2026': HIS OWN playlist that begins with those words plays — ahead of the catalogue's album and playlist titled exactly that, and nothing is asked",
      (LOG["play"], r.get("reply")), ([(12, "lib:ch", 2)], "Office, Chill House 2026  🌴🌊🎧 | Chill Hits, Deep House Covers on Spotify."))
check("2g · …audited as his own", [a.get("chosen_by") for a in r.get("actions") or []][-1:], ["said, own playlist, exact"])
r = turn("legendary")
check("2g · one word that IS one of his playlists exactly: his playlist, not the song", LOG["play"], [(12, "lib:leg", 2)])
r = turn("pink")
check("2g · one word that only BEGINS one of his playlists ('Pink Floyd deep cuts') is NOT taken for it", LOG["play"], [(12, "pl:pinkx", 2)])
r = turn("fleetwood mac")
check("2g · an ARTIST of exactly that name is the artist — his playlist that begins with the name does not take it",
      [x[1] for x in LOG["play"]] and [x[1] for x in LOG["play"]][0] != "lib:fm", True)
n0 = len(LIBCALLS)
turn("legendary")
check("2g · his library is read once and kept — not on every request", len(LIBCALLS), n0)
# 2h · REGISTER 1542 (read on Dave's box 28 Nov 16:19, 1.0.1621, Core's log: "Play Legendary" → the AI read it as a MOOD —
# 'SEARCH: legendary epic anthems' — and "100 of the Most EPIC Songs Ever!!" played; "Play Chill House 2026" → 'SEARCH: chill house
# 2026' → Apple Music's playlist). His own playlist was never looked at, because 1541 looked only when the reading was a NAME.
# His own playlists come first — before the reading is acted on.
RESULTS["legendary epic anthems"] = [{"category": "playlists", "items": [{"id": "pl:epic", "title": "100 of the Most EPIC Songs Ever!!", "play": None}]}]
A.load_config = lambda: {"provider": "claude", "api_key": "k"}
A.ToolRunner._ai_words_kept.clear()
A._http_json = lambda url, payload, headers: {"content": [{"type": "text", "text": "SEARCH: legendary epic anthems"}]}
r = turn("legendary")
check("2h · the AI reads 'legendary' as a mood — his own playlist called Legendary still plays, not the mood's playlist",
      (LOG["play"], r.get("reply")), ([(12, "lib:leg", 2)], "Office, Legendary on Spotify."))
A.ToolRunner._ai_words_kept.clear()
A._http_json = lambda url, payload, headers: {"content": [{"type": "text", "text": "SEARCH: chill house 2026"}]}
r = turn("chill house 2026")
check("2h · …and 'chill house 2026' read as a search is still his own playlist that begins with it", LOG["play"], [(12, "lib:ch", 2)])
A.ToolRunner._ai_words_kept.clear()
A._http_json = lambda url, payload, headers: {"content": [{"type": "text", "text": "SEARCH: relaxing chill"}]}
r = turn("something relaxing")
check("2h · a description that is none of his playlists is untouched — the mood's playlist plays", LOG["play"], [(12, "pl:chill", 2)])
A.ToolRunner._ai_words_kept.clear()
A._http_json = _h                                    # the AI stays set up (as 2e left it) for 2f below
RESULTS.pop("legendary epic anthems")
for k in ("chill house 2026", "legendary", "fleetwood mac"):
    RESULTS.pop(k)
S.library_playlists = lambda sp, sid, acct=None, tz=None, **k: []
MS._library.clear()

# 2f · REGISTER 1536 (Core's log on Dave's box 28 Nov 15:08: for "something else" both models answered with no words). The
# one-line answer is given room for a model that works the question out before it writes.
A.ToolRunner._ai_words_kept.clear()
ROOM = []
A._http_json = lambda url, payload, headers: (ROOM.append(payload.get("max_tokens")) or {"content": [{"type": "text", "text": "SEARCH: relaxing chill"}]})
turn("something relaxing")
check("2f · the one-line reading is asked with room to answer (400 or more), not 40", ROOM and min(ROOM) >= 400, True)
A.ToolRunner._ai_words_kept.clear()
A._http_json, A.load_config = _h, (lambda: {"provider": "", "api_key": ""})

# 3 · RE-PINNED, register 857/856: the speaker took it but never played — the reply was the claim; the check after reads the
# speaker's own state and the dashboards get the correction in the speaker's own words.
import threading as _thr  # noqa: E402
from proos import voicecheck as _vck  # noqa: E402
_vck.PLAY_WAIT_S = 0.6
GOT = []
_done = _thr.Event()
A.CORRECTION_HOOK = lambda w: (GOT.append(w), _done.set())
MODE["plays"] = False
r = turn("pink")
_done.wait(5)
check("3 · the speaker didn't start: the claim went out, and the correction followed in the speaker's own words (the stand-in speaker has no friendly name)",
      (r.get("reply"), GOT), ("Office, pink on Spotify.", ["Office: the media_player.office_office didn't start pink (it is idle)."]))
A.CORRECTION_HOOK = None
MODE["plays"] = True

# 4 · the ladder: speaker unreachable → ProOS Music where added → else the platform
MODE["reach"] = False
ma = MA()
box = Box(engine=True)
r = turn("pink", box, ma)
check("4 · the room's speaker can't be reached and ProOS Music is added: ProOS Music plays it",
      (ma.asked, [c[2].get("media_id") for c in box.calls if c[1].endswith("/music_assistant/play_media")]),
      (["pink"], ["apple_music://playlist/spa"]))
MODE["reach"] = True
ma2 = MA()
box2 = Box(engine=True)
turn("pink", box2, ma2)
check("4 · the room's own speaker comes FIRST — even with ProOS Music added it is not asked", (ma2.asked, LOG["play"]), ([], [(12, "pl:pinkx", 2)]))

# ── REGISTER 881 (read on Dave's Office speaker, 15 Oct 07:20): Spotify's artist shelf is [Adele Radio (program), Top Tracks
# (trackList), the albums…]; the station came first and "play some adele" queued 50 seeded tracks, Harry Styles first ──
class _It:
    def __init__(self, id, title, item_type, can_browse=True):
        self.id, self.title, self.item_type, self.can_browse = id, title, item_type, can_browse


class _Br:
    """The service's own answers, as read from the Office speaker."""
    def get_metadata(self, it, count=100):
        shelves = {"spotify:artist:4dpARuHxo51G3z768sgnrY": [_It("spotify:artistRadio:4dpARuHxo51G3z768sgnrY", "Adele Radio", "program"),
                                                             _It("spotify:artistTopTracks:4dpARuHxo51G3z768sgnrY", "Top Tracks", "trackList"),
                                                             _It("spotify:album:21jF5jlMtzo94wbxmJ18aa", "30", "album")],
                   "spotify:artistRadio:4dpARuHxo51G3z768sgnrY": [_It("spotify:track:5Ohxk2dO5COHF1krpoPigN", "Sign of the Times", "track", False)] * 50,
                   "spotify:artistTopTracks:4dpARuHxo51G3z768sgnrY": [_It("spotify:track:3di5hcvxxciiqwMH1jarhY", "Set Fire to the Rain", "track", False),
                                                                      _It("spotify:track:1", "Hello", "track", False)],
                   "spotify:album:21jF5jlMtzo94wbxmJ18aa": [_It("spotify:track:30a", "Easy On Me", "track", False)],
                   "spotify:artist:onlyradio": [_It("spotify:artistRadio:onlyradio", "X Radio", "program")]}
        return type("R", (), {"items": shelves.get(it.id, [])})()


tr = S.tracks_inside(_Br(), _It("spotify:artist:4dpARuHxo51G3z768sgnrY", "Adele", "artist"))
check("6 · an artist's station shelf (the service's own type: program) is passed over — the first list of the ARTIST'S tracks plays",
      [t.title for t in tr], ["Set Fire to the Rain", "Hello"])
check("6 · an artist with only a station shelf: nothing to play directly (never the soundalikes)", S.tracks_inside(_Br(), _It("spotify:artist:onlyradio", "X", "artist")), [])
check("6 · a container with tracks of its own plays them as before", [t.title for t in S.tracks_inside(_Br(), _It("spotify:album:21jF5jlMtzo94wbxmJ18aa", "30", "album"))], ["Easy On Me"])

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

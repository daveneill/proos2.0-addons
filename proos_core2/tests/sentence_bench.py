"""
Core sentence-engine bench — run: python3 tests/sentence_bench.py

ONE speaker (3 Aug): the sentence rules lived in two PWAs by mid-morning;
Core now computes the words once and publishes them on the verdict.
Mirrors the dashboard JS bench (dashboard_word_summary_bench.js) so the
served words can never drift from the pinned ones.
"""
# RE-PINNED 30 Oct (register 1081, Dave 07:33 "it should just say Apple TV not watch Apple TV" and 08:21 the dashboard
# and Pro disagreeing): the room's words name WHERE it is — "Apple TV", "7plus", "Live TV" — not "Watching …". The home
# line's clause still renders "Watching Apple TV in the Bedroom" from the fact (unchanged).
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from proos.sentence import area_sentence, home_word, playing_info  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


TV = "media_player.family_room_tv"
SHD = "media_player.family_room_shield_2"
POD = "media_player.office_homepod"
RN = "Family Room"

# commanded activity reads as a sentence
check("commanded -> Watching X",
      area_sentence("watch_apple_tv", "Watch Apple TV", False, {}, {}, RN),
      "Apple TV")

# CONTENT WORDING (Dave, 7 Aug — reverses the 3 Aug 'never concatenate'): a
# device reporting a real app/station names it in the phrase ("Stranger Things
# on Netflix"); a bare-title source folds in the activity's source ("Ted Lasso
# on Apple TV"); a source reporting nothing falls to the commanded activity word.
cdevs = {"media_player.family_room_atv": {"role": "source",
                                          "state": "playing"}}
csnap = {"media_player.family_room_atv": {"state": "playing", "attributes": {
    "app_name": "Netflix", "media_title": "Stranger Things"}}}
check("commanded + content with a real app -> 'title on app'",
      area_sentence("watch_apple_tv", "Watch Apple TV", False, cdevs, csnap,
                    RN),
      "Stranger Things on Netflix")
check("commanded + bare-title source -> folds in the activity source",
      area_sentence("watch_apple_tv", "Watch Apple TV", False, cdevs,
                    {"media_player.family_room_atv": {"state": "playing",
                     "attributes": {"media_title": "Ted Lasso"}}}, RN),
      "Ted Lasso on Apple TV")
check("commanded, source reports nothing -> the activity alone",
      area_sentence("watch_apple_tv", "Watch Apple TV", False, cdevs,
                    {"media_player.family_room_atv": {"state": "playing",
                                                      "attributes": {}}}, RN),
      "Apple TV")

# ── INPUT ECHO is not content (Dave, 3 Aug: Bedroom summary read "TV" —
#    the Sonos relaying TV audio titles itself "TV"; a Samsung says
#    "HDMI 2"). Metadata equal to / extending the device's own source
#    name never renders; real info through a relay still speaks. ─────────
edevs = {"media_player.bedroom_tv": {"role": "display", "state": "on"},
         "media_player.bedroom_sonos": {"role": "audio", "state": "playing"},
         "media_player.bedroom_atv": {"role": "source", "state": "paused"}}
esnap2 = {"media_player.bedroom_tv": {"state": "on", "attributes": {
              "friendly_name": "Bedroom TV"}},
          "media_player.bedroom_sonos": {"state": "playing", "attributes": {
              "source": "TV", "media_title": "TV"}},
          "media_player.bedroom_atv": {"state": "paused", "attributes": {
              "app_name": "Music", "media_title": "Not Over U"}}}
check("relay echoing its input -> commanded activity speaks, not 'TV'",
      area_sentence("watch_bedroom_atv", "Watch Apple TV", False, edevs,
                    esnap2, "Bedroom"),
      "Apple TV")
esnap2["media_player.bedroom_sonos"]["attributes"]["media_title"] = "TV Audio"
check("'TV Audio' (source-extended echo) filtered the same",
      area_sentence("watch_bedroom_atv", "Watch Apple TV", False, edevs,
                    esnap2, "Bedroom"),
      "Apple TV")
esnap2["media_player.bedroom_sonos"]["attributes"]["media_channel"] = \
    "Triple M 80s"
check("real info through the same relay still speaks",
      area_sentence("watch_bedroom_atv", "Watch Apple TV", False, edevs,
                    esnap2, "Bedroom"),
      "Triple M 80s")
check("home line stays content-free for commanded rooms",
      home_word("watch_apple_tv", "Watch Apple TV", False, cdevs, csnap, RN),
      "Apple TV")

# uncommanded lit room names its devices
devs = {TV: {"role": "display", "state": "on"},
        SHD: {"role": "source", "state": "playing"}}
snap = {TV: {"state": "on", "attributes": {"friendly_name": "Family Room TV"}},
        SHD: {"state": "on", "attributes": {"friendly_name": "Family Room Shield"}}}
check("uncommanded lit -> named-devices sentence",
      area_sentence("on", "On", False, devs, snap, RN),
      "The TV and Shield are on")

# content playing -> JUST the info (station/app — title — artist)
snap[SHD] = {"state": "playing", "attributes": {
    "friendly_name": "Family Room Shield", "app_name": "Netflix",
    "media_title": "Stranger Things"}}
check("playing -> the info, no state words",
      area_sentence("on", "On", False, devs, snap, RN),
      "Stranger Things on Netflix")

# the station leads (media_channel)
pdevs = {POD: {"role": "audio", "state": "playing"}}
psnap = {POD: {"state": "playing", "attributes": {
    "media_channel": "Triple M 80s", "media_title": "Wild Horses",
    "media_artist": "Gino Vannelli"}}}
check("title by artist on station, from a SPEAKER",
      area_sentence("playing", "Playing", False, pdevs, psnap, "Office"),
      "Wild Horses by Gino Vannelli on Triple M 80s")

# package-shaped strings never render
psnap[POD]["attributes"] = {"app_name": "com.spotify.music",
                            "media_title": "Wild Horses"}
check("package app filtered, title remains",
      playing_info(pdevs, psnap), "Wild Horses")

# a PAUSED / idle music room must NOT claim "Music is playing" (Office, 6 Aug —
# both speakers paused, the room read "Music is playing"). Only real playback does.
_pausedD = {POD: {"role": "audio", "state": "paused"}}
_pausedS = {POD: {"state": "paused", "attributes": {}}}
check("paused/idle music -> SILENT (the media card holds it, the words don't)",
      area_sentence("idle", "Idle", False, _pausedD, _pausedS, "Office"),
      None)
check("playing music with no readable content -> 'Music is playing'",
      area_sentence("playing", "Playing", False,
                    {POD: {"role": "audio", "state": "playing"}},
                    {POD: {"state": "playing", "attributes": {}}}, "Office"),
      "Music is playing")

# off / provisional / unknown
check("off -> Off", area_sentence("off", "Off", False, {}, {}, RN), "Off")
check("provisional -> Not commissioned yet",
      area_sentence("on", "On", True, {}, {}, RN), "Not commissioned yet")
check("unknown -> None", area_sentence("", None, False, {}, {}, RN), None)

# home words are content-free: WHERE, never what track
check("home: music room -> Music",
      home_word("playing", "Playing", False, pdevs, psnap, "Office"), "Music")
check("home: lit room -> named sentence (no track)",
      home_word("on", "On", False, devs, snap, RN), "The TV and Shield are on")
check("home: commanded -> Watching X",
      home_word("watch_shield_2", "Watch Shield", False, {}, {}, RN),
      "Shield")
check("home: off -> None (off rooms don't speak on the home line)",
      home_word("off", "Off", False, {}, {}, RN), None)

# ── assigned devices speak even when the commanded state is off ────────────
# (Dave, 3 Aug, Bedroom: music playing on an assigned speaker while the
# room's AV was off — the summary said only "2 lights on")
adevs = {"media_player.bedroom_homepod": {"role": "assigned",
                                          "state": "playing"}}
asnap = {"media_player.bedroom_homepod": {"state": "playing", "attributes": {
    "media_title": "Wild Horses", "media_artist": "Gino Vannelli"}}}
check("off room + assigned speaker playing -> the info speaks",
      area_sentence("off", "Off", False, adevs, asnap, "Bedroom"),
      "Wild Horses by Gino Vannelli")
check("off room + assigned device merely lit -> named fact",
      area_sentence("off", "Off", False,
                    {"media_player.bedroom_tv": {"role": "assigned",
                                                 "state": "on"}},
                    {"media_player.bedroom_tv": {"state": "on", "attributes": {
                        "friendly_name": "Bedroom TV"}}}, "Bedroom"),
      "The TV is on")
check("off room, nothing assigned lit -> Off",
      area_sentence("off", "Off", False, {}, {}, "Bedroom"), "Off")
check("home: off room + assigned playing -> Music",
      home_word("off", "Off", False, adevs, asnap, "Bedroom"), "Music")

# ── summaries CLEAR with the media page's rules (Dave, 3 Aug) ──────────────
# paused never claims: the Bedroom speaker held "Deep of You" for hours
pdevs2 = {"media_player.bedroom_homepod": {"role": "assigned",
                                           "state": "paused"}}
psnap2 = {"media_player.bedroom_homepod": {"state": "paused", "attributes": {
    "media_title": "Deep of You", "media_artist": "Astrality"}}}
check("paused stale speaker never claims the summary (off room -> Off)",
      area_sentence("off", "Off", False, pdevs2, psnap2, "Bedroom"), "Off")
check("paused never names a room on for the home line",
      home_word("off", "Off", False, pdevs2, psnap2, "Bedroom"), None)

# the TV-relay phantom: AVR on its TV input claims playing forever —
# silent unless a display in the room is lit (#40 rule, now in Core)
phdevs = {"media_player.family_room_avr": {"role": "audio",
                                           "state": "playing"}}
phsnap = {"media_player.family_room_avr": {"state": "playing", "attributes": {
    "source": "TV", "media_channel": "Triple M 80s",
    "media_title": "Triple M 80s"}}}
check("TV-relay phantom: no lit display -> the phantom never speaks",
      area_sentence("off", "Off", False, phdevs, phsnap, "Family Room"),
      "Off")
phdevs2 = dict(phdevs)
phdevs2["media_player.family_room_tv"] = {"role": "display", "state": "on"}
phsnap2 = dict(phsnap)
phsnap2["media_player.family_room_tv"] = {"state": "on", "attributes": {
    "friendly_name": "Family Room TV"}}
check("  display lit -> the relay may speak, duplicates collapsed",
      area_sentence("on", "On", False, phdevs2, phsnap2, "Family Room"),
      "Triple M 80s")

# ── ad-break junk never renders (Dave, 3 Aug: "Asset Stop 00:00
#    2026-08-03T02:20:08.371Z" as title AND artist during radio ads) ────────
addevs = {"media_player.office_office": {"role": "audio",
                                         "state": "playing"}}
adsnap = {"media_player.office_office": {"state": "playing", "attributes": {
    "media_channel": "Triple M 80s",
    "media_title": "Asset Stop 00:00 2026-08-03T02:20:08.371Z",
    "media_artist": "Asset Stop 00:00 2026-08-03T02:20:08.371Z"}}}
check("ad-scheduler junk filtered -> station alone",
      area_sentence("playing", "Playing", False, addevs, adsnap, "Office"),
      "Triple M 80s")
check("bare timecode filtered",
      area_sentence("playing", "Playing", False, addevs,
                    {"media_player.office_office": {"state": "playing",
                     "attributes": {"media_channel": "Triple M 80s",
                                    "media_title": "00:00"}}}, "Office"),
      "Triple M 80s")
check("real songs still render in full",
      area_sentence("playing", "Playing", False, addevs,
                    {"media_player.office_office": {"state": "playing",
                     "attributes": {"media_channel": "Triple M 80s",
                                    "media_title": "Maneater",
                                    "media_artist": "Hall & Oates"}}},
                    "Office"),
      "Maneater by Hall & Oates on Triple M 80s")

# ── EVERY playing device speaks (Dave, 3 Aug: Office station + HomePod
#    both playing, only the first showed) ────────────────────────────────────
twodevs = {"media_player.office_office": {"role": "audio",
                                          "state": "playing"},
           "media_player.office_homepod": {"role": "audio",
                                           "state": "playing"}}
twosnap = {"media_player.office_office": {"state": "playing", "attributes": {
    "media_channel": "Triple M 80s", "media_title": "Maneater"}},
    "media_player.office_homepod": {"state": "playing", "attributes": {
        "media_title": "Come Away With Me", "media_artist": "Norah Jones"}}}
check("two playing devices -> both speak",
      area_sentence("playing", "Playing", False, twodevs, twosnap, "Office"),
      "Maneater on Triple M 80s · Come Away With Me by Norah Jones")
twosnap2 = {"media_player.office_office": {"state": "playing", "attributes": {
    "media_channel": "Triple M 80s", "media_title": "Maneater"}},
    "media_player.office_homepod": {"state": "playing", "attributes": {
        "media_channel": "Triple M 80s", "media_title": "Maneater"}}}
check("grouped speakers playing the SAME thing read once",
      area_sentence("playing", "Playing", False, twodevs, twosnap2, "Office"),
      "Maneater on Triple M 80s")

# ── env_line: the area's environment from its ASSIGNED devices ─────────────
from proos.sentence import env_line                            # noqa: E402

esnap = {"light.office_1": {"state": "on", "attributes": {}},
         "light.office_2": {"state": "off", "attributes": {}},
         "climate.office": {"state": "heat",
                            "attributes": {"current_temperature": 21.3}},
         "weather.home": {"state": "partlycloudy",
                          "attributes": {"temperature": 11.2}}}
# LIGHTS LEFT THE WORDS at the source (register 327; Dave's 9 Aug rule):
# the environment line is climate and weather, whatever the lights do.
check("env: thermostat + weather, worded — lit lights say nothing",
      env_line(["light.office_1", "light.office_2", "climate.office",
                "weather.home"], esnap),
      "21.3\u00b0 inside \u00b7 11.2\u00b0 and partly cloudy outside")
check("env: thermostat only",
      env_line(["light.office_2", "climate.office"], esnap),
      "21.3\u00b0 inside")
check("env: weather words humanized", env_line(["weather.home"], esnap),
      "11.2\u00b0 and partly cloudy outside")
check("env: no assigned devices -> empty", env_line([], esnap), "")
check("env: lights alone -> empty (327)",
      env_line(["light.office_1", "light.office_1b"],
               {"light.office_1": {"state": "on", "attributes": {}},
                "light.office_1b": {"state": "on", "attributes": {}}}),
      "")
_es = open(os.path.join(os.path.dirname(__file__), "..", "proos", "sentence.py"), encoding="utf-8").read()
_ef = _es[_es.find("def env_line("):_es.find("\ndef ", _es.find("def env_line(") + 1)]
_efcode = "\n".join(l for l in _ef.split('"""')[2].split("\n") if not l.strip().startswith("#")) if _ef.count('"""') >= 2 else "x light x"
check("  …pinned at the source: env_line's code never counts lights", "light" not in _efcode, True)

# ── HOME CLAUSES (Dave, 3 Aug: "reads like Assist talking to the home
#    owner, not 'On in Family Room'") — finished phrases, served verbatim ──
from proos.sentence import home_clause                        # noqa: E402

check("clause: commanded", home_clause("watch_apple_tv", "Watch Apple TV",
      False, {}, {}, "Bedroom"), "Watching Apple TV in the Bedroom")
check("clause: music", home_clause("playing", "Playing", False, pdevs, psnap,
      "Office"), "Music in the Office")
check("clause: named devices lead with the room",
      home_clause("on", "On", False, devs, snap, "Family Room"),
      "The Family Room TV and Shield are on")
check("clause: lit room, no names", home_clause("on", "On", False, {}, {},
      "Study"), "The Study is on")
check("clause: possessive room takes no article",
      home_clause("playing", "Playing", False, pdevs, psnap, "Bec\u2019s Office"),
      "Music in Bec\u2019s Office")
check("clause: 'Ryans Room' (apostrophe-free possessive) too",
      home_clause("on", "On", False, {}, {}, "Ryans Room"),
      "Ryans Room is on")
check("clause: off room says nothing", home_clause("off", "Off", False, {},
      {}, "Bedroom"), None)
check("clause: off room + assigned playing -> Music in the room",
      home_clause("off", "Off", False, adevs, asnap, "Bedroom"),
      "Music in the Bedroom")

# ── LIVE TV vs a BUILT-IN APP (Dave, 2 Aug: "Live TV and Samsung TV are 2
#    different things — all TVs have a tuner input; the panel's platform is
#    not a tuner, it's like an app"). Lost when the wording moved to Core on
#    3 Aug; restored 4 Aug. The app names itself; the tuner reads Live TV. ──
check("built-in app names itself on the area line",
      area_sentence("watch_tv", "Watch TV", False, {}, {}, RN,
                    media_app="7plus"),
      "7plus")
check("tuner reads Live TV",
      area_sentence("watch_tv", "Watch TV", False, {}, {}, RN,
                    content="live_tv"),
      "Live TV")
check("no self-content -> the activity label stands",
      area_sentence("watch_tv", "Watch TV", False, {}, {}, RN),
      "TV")
check("home word carries the app",
      home_word("watch_tv", "Watch TV", False, {}, {}, RN, media_app="7plus"),
      "7plus")
check("home clause carries the tuner",
      home_clause("watch_tv", "Watch TV", False, {}, {}, RN,
                  content="live_tv"),
      "Watching Live TV in the Family Room")
check("package-shaped app id never renders as the app",
      area_sentence("watch_tv", "Watch TV", False, {}, {}, RN,
                    media_app="com.samsung.tv.app"),
      "TV")
check("an external source is unaffected by self-content",
      area_sentence("watch_apple_tv", "Watch Apple TV", False, {}, {}, RN),
      "Apple TV")

# ── NEVER VERB A NON-NAME (Dave, 4 Aug, on screen: "Watching On in the
#    Family Room"). A manually-lit room carries the label "On", not an
#    activity name. Today's Live-TV/app change started prefixing "Watching "
#    to whatever the label said. A label that isn't an activity name means
#    we don't know what is being watched — so say what is ON. ────────────
mdevs = {"media_player.family_room_tv": {"state": "on", "role": "display"},
         "media_player.family_room_shield": {"state": "on", "role": "source"}}
msnap = {"media_player.family_room_tv": {"state": "on", "attributes": {
             "friendly_name": "Family Room TV"}},
         "media_player.family_room_shield": {"state": "on", "attributes": {
             "friendly_name": "Family Room Shield"}}}
check("manual-on room never reads 'Watching On'",
      area_sentence("watch_shield", "On", False, mdevs, msnap, RN),
      "The TV and Shield are on")
check("home clause never reads 'Watching On in the Family Room'",
      home_clause("watch_shield", "On", False, mdevs, msnap, RN),
      "The Family Room TV and Shield are on")
check("…and never 'The TV is on in the Family Room' either",
      " in the " in (home_clause("watch_shield", "On", False, mdevs, msnap,
                                 RN) or ""), False)
check("a real activity label still verbs correctly",
      area_sentence("watch_apple_tv", "Watch Apple TV", False, mdevs, msnap,
                    RN),
      "Apple TV")
check("an already-'Watching' label is not doubled",
      area_sentence("watch_tv", "TV", False, {}, {}, RN),
      "TV")
check("a bad label with nothing lit falls back honestly",
      area_sentence("watch_x", "On", False, {}, {}, RN), "The room is on")
check("built-in app still wins over a bad label",
      area_sentence("watch_tv", "On", False, {}, {}, RN, media_app="7plus"),
      "7plus")

# ── THE SENDING APP IS NOT THE CONTENT (Dave, 14 Aug, register 137) ────────
# "HomePods seem to say AirMusic — this is not required. Needs to just be like
# Sonos: just the media info." A HomePod fed by AirPlay reports app_name
# 'AirMusic' — the name of the phone app doing the SENDING. That is plumbing,
# not content, and a Sonos never says it. The rule is by ROLE, not by brand:
# on a video SOURCE the app IS the service worth naming ("Stranger Things on
# Netflix"); on a SPEAKER it is only the sender, so it speaks solely when it
# is the only thing we have to say.
_spk = {"media_player.office_homepod": {"role": "audio", "state": "playing"}}
_spk_snap = {"media_player.office_homepod": {"state": "playing", "attributes": {
    "media_title": "In Your Eyes", "media_artist": "Nora En Pure",
    "app_name": "AirMusic"}}}
check("a speaker names the music, never the sending app",
      area_sentence("playing", "Playing", False, _spk, _spk_snap, "Office"),
      "In Your Eyes by Nora En Pure")

_spk_bare = {"media_player.office_homepod": {"state": "playing", "attributes": {
    "app_name": "AirMusic"}}}
check("  …but with nothing else to say, the app is better than silence",
      area_sentence("playing", "Playing", False, _spk, _spk_bare, "Office"),
      "AirMusic")

_spk_radio = {"media_player.office_homepod": {"state": "playing", "attributes": {
    "media_title": "Wild Horses", "media_artist": "Gino Vannelli",
    "media_channel": "Triple M 80s", "app_name": "AirMusic"}}}
check("  …and a REAL station still speaks — media_channel is content",
      area_sentence("playing", "Playing", False, _spk, _spk_radio, "Office"),
      "Wild Horses by Gino Vannelli on Triple M 80s")

_srcdev = {"media_player.family_room_atv": {"role": "source", "state": "playing"}}
_srcsnap = {"media_player.family_room_atv": {"state": "playing", "attributes": {
    "media_title": "Stranger Things", "app_name": "Netflix"}}}
check("a video SOURCE still names its service — the app IS the destination",
      area_sentence("watch_apple_tv", "Watch Apple TV", False, _srcdev,
                    _srcsnap, RN),
      "Stranger Things on Netflix")

# THE HOME LINE IS ONE SENTENCE (5 Sep 2026, register 316), BUILT FROM FACTS
# (register 318 — Dave: "Are you just writing patching or rules again for
# each scenario?"). A room publishes ONE fact {kind, what, where}; its own
# clause and the whole-home sentence are both RENDERED from facts. Nothing
# is parsed back from a sentence any more.
from proos.sentence import (home_sentence, home_fact, lighting_fact, render_fact,  # noqa: E402
                            home_clause, lighting_clause, KINDS)

def F(kind, what, where):
    return {"kind": kind, "what": what, "where": where}

check("the kinds are exactly watch / music / lights / on", tuple(KINDS), ("watch", "music", "lights", "on"))
# facts from states
check("watching -> a watch fact with the source and the room",
      home_fact("watch_apple_tv", "Watch Apple TV", False, {}, {}, "Bedroom"), F("watch", "Apple TV", "the Bedroom"))
check("playing -> a music fact", home_fact("playing", "Music", False, {}, {}, "Office"), F("music", None, "the Office"))
check("paused says nothing on the home line (Dave, 6 Aug)", home_fact("paused", "Music", False, {}, {}, "Office"), None)
check("provisional says nothing", home_fact("watch_x", "Watch X", True, {}, {}, "Den"), None)
check("a possessive room takes no article", lighting_fact(True, "Jarrod's Room"), F("lights", None, "Jarrod's Room"))
check("unlit lights are not news", lighting_fact(False, "Jarrod's Room"), None)
# facts to words: one template per kind
check("render: watch", render_fact(F("watch", "Apple TV", "the Bedroom")), "Watching Apple TV in the Bedroom")
check("render: music", render_fact(F("music", None, "the Office")), "Music in the Office")
check("render: lights", render_fact(F("lights", None, "Jarrod's Room")), "The lights are on in Jarrod's Room")
check("render: on, one device", render_fact(F("on", ["TV"], "the Family Room")), "The Family Room TV is on")
check("render: on, two devices", render_fact(F("on", ["TV", "Shield"], "the Family Room")), "The Family Room TV and Shield are on")
check("render: on, no device names = the room", render_fact(F("on", [], "the Study")), "The Study is on")
check("render: not a fact", render_fact("Music in the Office"), None)
check("the room's clause IS the rendered fact (watch)",
      home_clause("watch_apple_tv", "Watch Apple TV", False, {}, {}, "Bedroom"), "Watching Apple TV in the Bedroom")
check("the room's clause IS the rendered fact (lighting)", lighting_clause(True, "Jarrod's Room"), "The lights are on in Jarrod's Room")
# the sentence, from facts — AV ONLY (register 321: Dave, "change back to the
# old rule that it only shows AV summaries of the rooms … too long, mobile").
# 317's lights-in-every-room is reversed on his word; lights facts are not
# spoken on the home line.
from proos.sentence import home_segments  # noqa: E402
check("the three facts from Dave's screenshot: lights are not spoken; watching first, then music",
      home_sentence([F("watch", "YouTube", "the Family Room"), F("lights", None, "Jarrod's Room"), F("music", None, "the Office")]),
      "Watching YouTube in the Family Room and music in the Office.")
check("one room, one sentence — 'Music in the Office', never 'There's' (register 317)",
      home_sentence([F("music", None, "the Office")]), "Music in the Office.")
check("like is grouped with like — three music rooms in name order, no serial comma inside the list",
      home_sentence([F("music", None, "the Study"), F("music", None, "the Office"), F("music", None, "Bec's Office")]),
      "Music in Bec's Office, the Office and the Study.")
check("two watching rooms fold into one 'watching'",
      home_sentence([F("watch", "Apple TV", "the Bedroom"), F("watch", "YouTube", "the Family Room")]),
      "Watching Apple TV in the Bedroom and YouTube in the Family Room.")
check("three parts take the serial comma; an on-fact keeps its own words, lower-cased mid-sentence",
      home_sentence([F("on", ["TV"], "the Family Room"), F("watch", "Apple TV", "the Bedroom"), F("music", None, "the Office")]),
      "Watching Apple TV in the Bedroom, music in the Office, and the Family Room TV is on.")
check("a possessive room keeps its capital mid-sentence",
      home_sentence([F("watch", "Shield", "the Living Room"), F("on", [], "Bec's Office")]),
      "Watching Shield in the Living Room and Bec's Office is on.")
check("a room-on fact alone", home_sentence([F("on", [], "the Study")]), "The Study is on.")
check("lights alone -> no sentence (the nav's light icon carries them; the quiet-home line stays)",
      home_sentence([F("lights", None, "Jarrod's Room"), F("lights", None, "the Office")]), None)
check("nothing happening -> no sentence", home_sentence([]), None)
check("blanks, junk and repeats are ignored",
      home_sentence([None, "", 3, F("music", None, "the Office"), F("music", None, "the Office"), F("watch", "", "the Den")]),
      "Music in the Office.")
check("an old Core's clause (a bare string) rides along as-is, lower-cased mid-sentence",
      home_sentence([F("music", None, "the Office"), "The Den TV is on"]), "Music in the Office and the Den TV is on.")
# THE SEGMENTS (321): the same sentence in tappable pieces, each room's words
# carrying its area_id, the joins carrying none; their join IS the sentence.
def FA(kind, what, where, aid):
    return dict(F(kind, what, where), area_id=aid)
_facts = [FA("watch", "YouTube", "the Family Room", "family_room"), FA("music", None, "the Office", "office"),
          FA("music", None, "the Study", "study"), FA("on", [], "Bec's Office", "becs_office"), FA("lights", None, "the Den", "den")]
_segs = home_segments(_facts)
check("the segments join to exactly the sentence", "".join(x["t"] for x in _segs), home_sentence(_facts))
check("  …each room's words carry its area and kind; the joins carry none",
      [(x["t"], x["a"], x["k"]) for x in _segs],
      [("Watching ", None, None), ("YouTube in the Family Room", "family_room", "watch"), (", ", None, None),
       ("music in ", None, None), ("the Office", "office", "music"), (" and ", None, None), ("the Study", "study", "music"),
       (", and ", None, None), ("Bec's Office is on", "becs_office", "on"), (".", None, None)])
check("  …nothing happening -> no segments", home_segments([F("lights", None, "x")]), [])
check("  …a fact without an area still speaks, untappable", home_segments([F("music", None, "the Office")])[1], {"t": "the Office", "a": None, "k": "music"})
_src = open(os.path.join(os.path.dirname(__file__), "..", "proos", "sentence.py"), encoding="utf-8").read()
check("no sentence is parsed back into a kind anywhere (no clause regexes)",
      "_WATCH = re.compile" not in _src and "_MUSIC = re.compile" not in _src and "_LIGHTS = re.compile" not in _src, True)
# ctlbridge wiring
_ctl = open(os.path.join(os.path.dirname(__file__), "..", "proos", "ctlbridge.py"), encoding="utf-8").read()
check("Core publishes the sentence AND its segments on the home summary sensor every sweep",
      '"home_sentence": _hs' in _ctl and '"home_segments": _hsegs' in _ctl and "_sent.home_segments(_hf_all)" in _ctl
      and '_hs = "".join(x["t"] for x in _hsegs) if _hsegs else None' in _ctl and '"sensor.proos_home_summary"' in _ctl, True)
check("every publisher serves the FACT, stamped with the room's area_id, and renders its clause from it",
      _ctl.count('attrs["home_clause"] = _sent.render_fact(_hf)') == 3 and _ctl.count('_hf["area_id"] = area_slug') == 3
      and "area_id=area_slug) if on else None" in _ctl and _ctl.count("_sent.home_fact(") == 3 and "_sent.home_clause(" not in _ctl, True)
_hfc = _ctl[_ctl.find("def _home_facts("):_ctl.find("def _ghost_sensors(")]
check("  …the sentence reads each room's served fact, newest truth first, an old Core's clause as fallback",
      'f = attrs.get("home_fact")' in _hfc and 'c = attrs.get("home_clause")' in _hfc
      and _hfc.find('"home_fact"') < _hfc.find('"home_clause"'), True)
check("  …317's per-room lights table is gone (321: the line is AV only)", "_room_lights" not in _ctl, True)
check("  …and the sensor is published even when the home has no 'Home' area",
      _ctl.find("_hsegs = _sent.home_segments(") > _ctl.find("if _home:") and
      "if _home:\n                _hel = _sent.env_line(" in _ctl, True)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

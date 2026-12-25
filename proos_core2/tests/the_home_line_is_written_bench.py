#!/usr/bin/env python3
"""REGISTER 1545 (Dave 28 Nov 2026 17:05, two pictures — the Office's room tile "Main · Playing · letters never sent" beside
the Home page's "Music in the Office": "Why is the playing info on these room tiles different to whats said on the home page
summary words I have alwyas not been happy with the word summary on the home page as to what is going on in the rest of the
home can this be better or handled by assist AI as to write an actual summary". 17:13, to the two ways put to him: "yes go with
2 with 1 as the words underneath and lights not included".

  1 — the words underneath: Core's own line now carries WHAT is on, the same words the room says.
  2 — over them: the AI writes the line from Core's facts alone. Its words are shown only if they name every room that has
      something on and no room that hasn't; otherwise the words underneath stand. Asked again only when the facts change.
"""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import homesummary as H

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "\n        got  %r\n        want %r" % (got, want))


OFFICE = {"fact": {"kind": "music", "what": None, "where": "the Office", "area_id": "office"},
          "sentence": "letters never sent by Her Name is Sage", "room": "Office"}
FAMILY = {"fact": {"kind": "watch", "what": "Netflix", "where": "the Family Room", "area_id": "family_room"},
          "sentence": "Stranger Things on Netflix", "room": "Family Room"}
BED = {"fact": {"kind": "watch", "what": "Apple TV", "where": "the Bedroom", "area_id": "bedroom"},
       "sentence": "Apple TV", "room": "Bedroom"}
GARAGE = {"fact": {"kind": "music", "what": None, "where": "the Garage", "area_id": "garage"},
          "sentence": "Music is playing", "room": "Garage"}
JARROD = {"fact": {"kind": "lights", "what": None, "where": "Jarrod's Room", "area_id": "jarrods_room"},
          "sentence": "Lights on", "room": "Jarrod's Room"}
STUDY = {"fact": {"kind": "on", "what": ["TV"], "where": "the Study", "area_id": "study"}, "sentence": "The TV is on", "room": "Study"}
ALL = ["Family Room", "Bedroom", "Study", "Bec's Office", "Office", "Ryans Room", "Jarrod's Room", "Living Room", "Games Room",
       "Garage", "Alfresco", "Kitchen"]

# ── 1 · the words underneath ──
check("1 · music says WHAT is playing and where — the room tile's own words", H.rule_words([OFFICE]),
      "Letters never sent by Her Name is Sage in the Office.")
check("1 · watching says what is on and where", H.rule_words([FAMILY]), "Stranger Things on Netflix in the Family Room.")
check("1 · a source with nothing to name keeps 'Watching <source>'", H.rule_words([BED]), "Watching Apple TV in the Bedroom.")
check("1 · a speaker that names no track keeps 'Music in'", H.rule_words([GARAGE]), "Music in the Garage.")
check("1 · lights are NOT in the line (Dave 17:13: 'lights not included')", H.rule_words([JARROD]), None)
check("1 · several rooms: watching first, then music, then what else is on — one sentence each",
      H.rule_words([OFFICE, JARROD, STUDY, FAMILY]),
      "Stranger Things on Netflix in the Family Room. Letters never sent by Her Name is Sage in the Office. The Study TV is on.")
check("1 · nothing on: no words (the weather line stands, 1504)", H.rule_words([]), None)

# ── 2 · the AI's words over them ──
asked = []


def ai(words):
    def _ask(prompt):
        asked.append(prompt)
        return words
    return _ask


def wait(rooms, part="evening"):
    for _ in range(100):
        w = H.written(rooms, part=part, all_rooms=ALL)
        if w is not None or not H.busy():
            return H.written(rooms, part=part, all_rooms=ALL)
        time.sleep(0.01)
    return None


H.forget(); H.MIN_GAP_S = 0
H.ASK = ai("A quiet evening — Her Name is Sage is playing in the Office and the Family Room is on Netflix.")
first = H.written([OFFICE, FAMILY], part="evening", all_rooms=ALL)
check("2 · the first reading does not wait for the AI — its words are not there yet", first, None)
got = wait([OFFICE, FAMILY])
check("2 · then the AI's words are the line", got, "A quiet evening — Her Name is Sage is playing in the Office and the Family Room is on Netflix.")
p = asked[0] if asked else ""
check("2 · the AI is given Core's facts, the time of day, and told to add nothing",
      ("letters never sent by Her Name is Sage" in p, "Family Room" in p, "evening" in p, "only" in p.lower(), "light" in p.lower()),
      (True, True, True, True, False))
n = len(asked)
for _ in range(5):
    H.written([OFFICE, FAMILY], part="evening", all_rooms=ALL)
check("2 · the same facts are never asked twice", len(asked), n)
H.ASK = ai("Music in the Office.")
check("2 · the facts change (the next track): the old words are NOT shown for the new facts",
      H.written([dict(OFFICE, sentence="Another Song by Someone"), FAMILY], part="evening", all_rooms=ALL), None)

# what the AI wrote is checked against the facts before it is shown
H.forget(); H.ASK = ai("Music is playing in the Office and the Garage.")
check("2 · words naming a room with NOTHING on are not shown — the words underneath stand", wait([OFFICE]), None)
H.forget(); H.ASK = ai("Music is playing in the Office.")
check("2 · words that LEAVE OUT a room with something on are not shown", wait([OFFICE, FAMILY]), None)
H.forget(); H.ASK = ai("Home Assistant reports music in the Office.")
check("2 · words carrying the platform's name are not shown", wait([OFFICE]), None)
H.forget(); H.ASK = ai("Music in the Office. " + "And so on and so on. " * 20)
check("2 · words too long for the line are not shown", wait([OFFICE]), None)
H.forget(); H.ASK = ai("  \"Her Name is Sage is on in the Office.\"\n")
check("2 · quotes and spaces round the AI's line are taken off", wait([OFFICE]), "Her Name is Sage is on in the Office.")


def boom(prompt):
    raise RuntimeError("no answer")


H.forget(); H.ASK = boom
check("2 · the AI doesn't answer: no words, nothing raised", wait([OFFICE]), None)
H.forget(); H.ASK = None
check("2 · no AI set up: no words, nothing asked", H.written([OFFICE], part="evening", all_rooms=ALL), None)
H.forget(); asked[:] = []; H.ASK = ai("x")
check("2 · nothing on: the AI is not asked at all", (H.written([], part="evening", all_rooms=ALL), H.written([JARROD], part="evening", all_rooms=ALL), len(asked)), (None, None, 0))

# ── REGISTER 1547 (Dave 28 Nov 17:31: "it is maxed at a certain length as when a lot on on. the home you dont want lines of
# summary") — the line has ONE length, whoever wrote it ──
def music(room, track):
    return {"fact": {"kind": "music", "what": None, "where": ("the " + room) if "'" not in room else room, "area_id": room.lower()},
            "sentence": track, "room": room}


BUSY = [FAMILY, dict(BED, sentence="The Great British Bake Off on Apple TV"),
        music("Office", "letters never sent by Her Name is Sage on Spotify"), music("Garage", "Wild Horses by Gino Vannelli on Triple M 80s"),
        music("Kitchen", "Forever Now - 2011 Remaster by Cold Chisel"), music("Alfresco", "Flame Trees by Cold Chisel")]
w = H.rule_words(BUSY)
check("1547 · a busy home: the plain words fit the line", len(w) <= H.MAX_CHARS, True)
check("1547 · …by dropping the titles and keeping the rooms",
      w, "Watching in the Family Room and the Bedroom. Music in the Office, the Garage, the Kitchen and the Alfresco.")
HUGE = [music(r, "x") for r in ["Bedroom One", "Bedroom Two", "Bedroom Three", "Bedroom Four", "Bedroom Five", "Guest Bedroom", "Rumpus Room",
                                "Home Theatre", "Pool House", "Wine Cellar", "Upstairs Lounge", "Downstairs Lounge"]] + [FAMILY, BED, STUDY]
w2 = H.rule_words(HUGE)
check("1547 · a very busy home: counted, not listed", w2, "Watching in 2 rooms. Music in 12 rooms. 1 more room on.")
check("1547 · a quiet home's words are unchanged by this", H.rule_words([OFFICE]), "Letters never sent by Her Name is Sage in the Office.")
H.forget(); asked[:] = []; H.ASK = ai("A lively evening — TV in the Family Room and Bedroom, and music playing through four more rooms.")
got = wait(BUSY)
check("1547 · with more than three rooms on, the AI may group them — still no room that has nothing on, still one line",
      (got, "group" in (asked[0] if asked else "").lower()),
      ("A lively evening — TV in the Family Room and Bedroom, and music playing through four more rooms.", True))
H.forget(); H.ASK = ai("TV in the Family Room and Study, and music playing through four more rooms.")
check("1547 · …a grouped line that names a room with nothing on is still not shown", wait(BUSY), None)

# REGISTER 1550 (read on Dave's picture, 28 Nov 17:46: the line read 'Playing "Not Yet" by ZOYA in the Office on this evening')
H.forget(); asked[:] = []; H.ASK = ai("Music in the Office."); wait([OFFICE])
check("1550 · the time of day is given for tone only — the AI is told it need not say it, and never to bolt it on the end",
      ("need not" in (asked[0] if asked else "") and "It is the evening" in (asked[0] if asked else "")), True)

# REGISTER 1572 (Dave 29 Nov 11:07: the summary "max 2 lines like everywhere else" on a phone) — the AI is asked for a line that
# fits two lines of a phone, and one longer than that is not shown
H.forget(); asked[:] = []; H.ASK = ai("Music in the Office."); wait([OFFICE])
check("1572 · the AI is asked for under 95 characters, and told to drop a title rather than run over",
      ("under 95 characters" in (asked[0] if asked else ""), "rather than run over" in (asked[0] if asked else "")), (True, True))
H.forget(); H.ASK = ai("Gym Class Heroes' \"The Fighter (feat. Ryan Tedder)\" is playing in Jarrod's Room, and Triple M 80s is on in the Office")
J = {"fact": {"kind": "music", "what": None, "where": "Jarrod's Room", "area_id": "jarrods_room"}, "sentence": "The Fighter (feat. Ryan Tedder) by Gym Class Heroes", "room": "Jarrod's Room"}
check("1572 · his own line of 11:07 — 117 characters, three lines on his phone — is over the limit (110) and is not shown now",
      (H.AI_MAX_CHARS, wait([J, dict(OFFICE, sentence="Triple M 80s")])), (110, None))
H.forget(); H.ASK = ai("The Fighter is playing in Jarrod's Room and Triple M 80s is on in the Office.")
check("1572 · the same evening said short is shown", wait([J, dict(OFFICE, sentence="Triple M 80s")]),
      "The Fighter is playing in Jarrod's Room and Triple M 80s is on in the Office.")
H.forget(); H.ASK = ai("Music is playing in the Office, " + "and it has been a long and pleasant evening of it " * 2)
check("1572 · a line over 110 characters is not shown — the plain words stand", wait([OFFICE]), None)

# ── Core publishes both, and the page reads them in order ──
CB = open(os.path.join(HERE, "..", "proos", "ctlbridge.py"), encoding="utf-8").read()
SRV = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
check("3 · Core publishes the words underneath and the written line on the home's own sensor",
      ('"home_summary":' in CB and '"home_summary_written":' in CB and "_hsum.rule_words(" in CB and "_hsum.written(" in CB), True)
check("3 · the AI is the installer's fast model, else the supplier's small one — one short question",
      ("_hsum.ASK" in SRV and "WORDS_MODELS" in SRV[SRV.index("_hsum.ASK"):SRV.index("_hsum.ASK") + 900] if "_hsum.ASK" in SRV else False), True)
DASH = open(os.path.join(HERE, "..", "..", "deploy", "dashboard.html"), encoding="utf-8").read()
i = DASH.find("var _ln=[]; try{ var _hsn=")
_d = DASH[i:i + 400]
check("3 · the Home page shows the written line, else the words underneath, else the old sentence — in that order",
      (i > 0 and -1 < _d.find("'home_summary_written'") < _d.find("'home_summary')") < _d.find("'home_sentence'")), True)
j = DASH.find("var sig=JSON.stringify([(empty||waiting)")
check("3 · …and redraws when either of the two new lines changes (it watched the old sentence alone)",
      ("'home_summary_written'" in DASH[j:j + 600], "'home_summary')" in DASH[j:j + 600]), (True, True))
k = DASH.find(".nxh-sum{")
check("1547 · the page holds the Home line to two lines whatever arrives",
      (k > 0 and "-webkit-line-clamp:2" in DASH[k:k + 200] and 'class="nxr-line nxh-sum"' in DASH), True)

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

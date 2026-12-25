"""THE SPEAKER'S OWN INPUT DECIDES — run: python3 tests/the_speaker_s_input_decides_bench.py

Register 563, 22 Sep 2026. Beta build 4. Read off Dave's box (21 Sep, his two
screenshots; 22 Sep, three days of history): the Family Room Sonos carried the
television — state playing, source TV, content x-sonos-htastream — while its
engine twin, assigned to the room but not committed, reported playing with the
last station it streamed ("HOT 102.7 FM", "Triple M 80s"). Core's word engine
already kept the Sonos quiet on its TV input; the twin is not on a TV input —
it says "Radio" — so Core let it speak. The room row and Pro's mirror read
"Family Room · HOT 102.7 FM" with the room Off.

THE RULE: an engine twin is silent while its speaker is on an external input.
Attributes only, no brand: the twin is the engine's entity (mass_player_type),
assigned; it lists the speaker's input in its own source_list (same box); the
speaker's source is one of its own inputs.

The snapshot below is the box's real attribute shapes for the two entities.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from proos.sentence import (_relay_twin, area_sentence, home_word,  # noqa: E402
                            playing_info)

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


SON = "media_player.family_room_family_room"     # the committed speaker
TWIN = "media_player.family_room"                # the engine twin (assigned)
TV = "media_player.family_room_tv"
ATV = "media_player.family_room_family_room_apple_tv"
RN = "Family Room"


def sonos(state, source, title, cid):
    a = {"source_list": ["Line-in", "TV"], "media_title": title,
         "media_content_id": cid, "device_class": "speaker",
         "friendly_name": "Family Room"}
    if source:
        a["source"] = source
    if title and not source:
        a["media_channel"] = title
    return {"state": state, "attributes": a}


def twin(state, source, title):
    return {"state": state, "attributes": {
        "source_list": ["Line-in", "TV", "Music Assistant Queue"],
        "media_title": title, "media_channel": title, "source": source,
        "app_id": "music_assistant", "mass_player_type": "player",
        "active_queue": "RINCON_38420B269D1101400",
        "device_class": "speaker", "friendly_name": "Family Room"}}


def devs(son_state, twin_state, tv="on", atv="playing"):
    return {TV: {"role": "display", "state": tv},
            SON: {"role": "audio", "state": son_state},
            ATV: {"role": "source", "state": atv},
            TWIN: {"role": "assigned", "state": twin_state}}


# ── 1 · THE CASE FROM THE BOX: Sonos on TV, twin claims a station ──────────
snap = {SON: sonos("playing", "TV", "TV", "x-sonos-htastream:RINCON_38420B269D1101400:spdif"),
        TWIN: twin("playing", "Radio", "HOT 102.7 FM"),
        TV: {"state": "on", "attributes": {"source": "HDMI 1"}},
        ATV: {"state": "playing", "attributes": {"media_title": "Slow Horses", "app_name": "Apple TV+"}}}
d = devs("playing", "playing")
check("the twin is a relay twin while the Sonos is on TV", _relay_twin(TWIN, d, snap), True)
check("the Sonos itself is not a relay twin", _relay_twin(SON, d, snap), False)
info = playing_info(d, snap)
check("playing_info speaks the Apple TV, never the station", info, "Slow Horses on Apple TV+")
check("the station never appears in the words", "HOT 102.7" in (info or ""), False)
sent = area_sentence("watch_family_room_family_room_apple_tv", "Watch Apple TV", False, d, snap, RN)
check("the room sentence is the television", "HOT 102.7" in (sent or ""), False)

# ── 2 · THE OTHER STATION SEEN (22 Sep 10:14:45, twin 'Radio · Triple M 80s') ─
snap2 = dict(snap); snap2[TWIN] = twin("playing", "Radio", "Triple M 80s")
check("Triple M 80s is silent the same way", "Triple M" in (playing_info(d, snap2) or ""), False)

# ── 3 · TV OFF, VERDICT OFF, twin still claiming — the row Dave photographed ─
snap3 = dict(snap); snap3[TV] = {"state": "off", "attributes": {}}
snap3[ATV] = {"state": "off", "attributes": {}}
d3 = devs("playing", "playing", tv="off", atv="off")
check("room off + Sonos on TV + twin claiming: nothing speaks", playing_info(d3, snap3), None)
check("home_word says nothing for that room", home_word("off", "Off", False, d3, snap3, RN), None)

# ── 4 · THE TWIN ACTUALLY STREAMING — it speaks, the rule does not trip ──────
snap4 = {SON: sonos("playing", None, "Triple M 80s", "http://192.168.8.240:8097/single/x.flac"),
         TWIN: twin("playing", "Music Assistant Queue", "Triple M 80s"),
         TV: {"state": "off", "attributes": {}}, ATV: {"state": "off", "attributes": {}}}
d4 = devs("playing", "playing", tv="off", atv="off")
check("Sonos source empty (engine streaming): twin is NOT a relay twin", _relay_twin(TWIN, d4, snap4), False)
check("the station speaks when it is really playing", "Triple M 80s" in (playing_info(d4, snap4) or ""), True)

# ── 5 · NO TWIN IN THE ROOM — untouched ─────────────────────────────────────
d5 = {TV: {"role": "display", "state": "on"}, SON: {"role": "audio", "state": "playing"},
      ATV: {"role": "source", "state": "playing"}}
check("a room with no twin reads exactly as before", playing_info(d5, snap), "Slow Horses on Apple TV+")

# ── 6 · LINE-IN IS AN EXTERNAL INPUT TOO ────────────────────────────────────
snap6 = dict(snap); snap6[SON] = sonos("playing", "Line-in", "Line-in", "x-rincon-stream:RINCON")
check("Line-in silences the twin the same way", _relay_twin(TWIN, devs("playing", "playing"), snap6), True)

# ── 7 · A TWIN THAT DOES NOT SHARE THE INPUT IS NOT THAT SPEAKER ────────────
snap7 = dict(snap)
snap7[TWIN] = {"state": "playing", "attributes": {"source_list": ["Music Assistant Queue"],
               "mass_player_type": "player", "media_title": "HOT 102.7 FM", "source": "Radio"}}
check("a twin listing none of the speaker's inputs is left alone", _relay_twin(TWIN, d, snap7), False)

# ── 8 · A COMMITTED (not assigned) player is never judged a twin ────────────
d8 = dict(d); d8[TWIN] = {"role": "audio", "state": "playing"}
check("only an ASSIGNED player can be a relay twin", _relay_twin(TWIN, d8, snap), False)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
if FAIL:
    for f in FAIL:
        print("  · " + f)
    sys.exit(1)

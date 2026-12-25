"""
Assist PLACE bench — run: python3 tests/assist_place_bench.py

Stage 1 of docs/ProOS_Assist_Architecture_And_Plan_2026-08-12.md.

WHAT THIS IS FOR. `_where_prompt()` has been finished and correct in Core for
some time, and NEITHER PWA HAS EVER SENT `area_id` — so "turn the lights off in
here" could not work. Not a missing feature: a missing parameter.

WHY IT NEEDED A CHANGE BEFORE IT COULD BE WIRED. The prompt was written for a
MICROPHONE, where the room is certain by definition. It says "act on X without
asking which room". In an app the room is NOT certain — a phone can be anywhere —
so sending a guess would turn a guess into a confident action in the wrong room.

THE LAW (Dave, 12 Aug, now first in CLAUDE.md):
    "It always needs to use the confirm, don't assume. So if it can't confirm
     then it asks — which then confirms and provides consent."

So `where` now carries CONFIDENCE:
  - certain  (the room whose page you are on, or a panel pinned at install)
             -> "act without asking"
  - probable (presence, or a stale sticky choice)
             -> name the room, but CONFIRM FIRST
  - absent   -> say nothing at all; Assist asks which room, as it does today

THIS IS A BEHAVIOUR BENCH, NOT A SPELLING TEST. It calls `_where_prompt` and
asserts what the returned string does and does not permit. The one thing it
cannot test is whether the MODEL obeys — that is a manual gate, named as such at
the foot of this file rather than faked with a substring check.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import assist                                          # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


W = assist._where_prompt

# ── absent: unchanged from today, and that matters ────────────────────────
# Every existing caller sends nothing. If this regressed, every conversation in
# the product would change at once.
check("no room at all -> empty string", W({}) == "")
check("  …and None is safe", W(None) == "")
check("  …and an area_id of '' is treated as absent", W({"area_id": ""}) == "")

# ── certain: the mic case, and the app case when the room is known ────────
cert = W({"area_id": "bedroom", "area_name": "Bedroom", "confidence": "certain"})
check("a CERTAIN room names the room", "Bedroom" in cert)
check("  …and carries the area_id for the model to act on", "bedroom" in cert)
check("  …and permits acting without asking", "without asking" in cert)
check("  …and still yields to a room named out loud", "different room" in cert)

# ── probable: the app case when the room is a GUESS ───────────────────────
# This is the whole point of the stage. A guessed room must inform, never permit.
prob = W({"area_id": "bedroom", "area_name": "Bedroom", "confidence": "probable"})
check("a PROBABLE room still names the room", "Bedroom" in prob)
check("  …and MUST NOT permit acting without asking",
      "without asking" not in prob)
check("  …and must ask before acting",
      ("confirm" in prob.lower()) or ("check" in prob.lower()))
check("  …and says out loud that it is a guess",
      ("might" in prob.lower()) or ("probably" in prob.lower())
      or ("not certain" in prob.lower()))

# ── the default must be the SAFE one ──────────────────────────────────────
# A caller that forgets to say how sure it is must not get the permissive form.
# This is the failure mode that would actually happen in a hurry.
dflt = W({"area_id": "bedroom", "area_name": "Bedroom"})
check("an UNSTATED confidence defaults to the cautious form",
      "without asking" not in dflt)
check("  …and an unrecognised confidence value does too",
      "without asking" not in W({"area_id": "bedroom", "area_name": "Bedroom",
                                 "confidence": "sort-of"}))

# ── the certain form is the only one that can permit ──────────────────────
check("only 'certain' ever permits acting unasked",
      ("without asking" in cert)
      and all("without asking" not in W({"area_id": "b", "area_name": "B",
                                         "confidence": c})
              for c in ("probable", "", "unknown", "guess", None)))

# ── falls back to the id when no name was resolved ────────────────────────
noname = W({"area_id": "becs_office", "confidence": "certain"})
check("with no area_name it still names something", "becs_office" in noname)


# ── THE ROOM'S CONTENTS TRAVEL WITH THE ROOM (register 106) ────────────────
# The Office bug: Assist reported lights turned off in a room with no lights.
# Not a missing rule — a missing FACT. The model now sees what is in the room,
# so it confirms against truth instead of assuming, for ANY device type,
# with no scenario code.
w_full = {"area_id": "office", "area_name": "Office", "confidence": "certain",
          "contents": [{"domain": "media_player", "name": "Office HomePod"},
                       {"domain": "media_player", "name": "Office Sonos"}]}
inv = W(w_full)
check("the room's contents are spoken to the model",
      "Office HomePod" in inv and "media_player" in inv)
# PIN REWRITTEN (register 108) — the original asserted the list was declared
# COMPLETE, and that very wording caused the Bedroom bug: it instructed the
# model to skip its own verification, so it obeyed a false premise. Injected
# context is a hint to verify, never gospel. The pin now holds the opposite:
# absence must be VERIFIED with a named tool before it is asserted.
check("  …and absence must be VERIFIED, never inferred from the list",
      "VERIFY" in inv and "rooms_overview" in inv
      and "NOT in this room, say so" not in inv)

w_empty = dict(w_full, contents=[])
check("an EMPTY room is a fact, said plainly",
      "NO CONTROLLABLE DEVICES" in W(w_empty))

w_unknown = {"area_id": "office", "area_name": "Office", "confidence": "certain"}
u = W(w_unknown)
check("a FAILED lookup claims nothing — unknown is not zero",
      "IN THIS ROOM" not in u and "NO CONTROLLABLE" not in u)

check("contents ride along in the cautious form too",
      "Office HomePod" in W(dict(w_full, confidence="probable")))

# many devices: the line must not explode the prompt
w_big = dict(w_full, contents=[{"domain": "light", "name": "L%d" % i} for i in range(20)])
b = W(w_big)
# RE-PINNED 1136: was "+14 more" (six listed). Measured on Dave's box (1135), a device left off the list is a device
# the model looks up — three cloud rounds, ~9 s. Twelve of a kind are now listed; a big room is STILL summarised.
check("a big room is summarised, not dumped (+N more)",
      "+8 more" in b and b.count("L1,") <= 1 and "L12" not in b)


# ── THE INVENTORY MUST INCLUDE THE ROOM'S AV (register 108) ────────────────
# The Bedroom bug, hours after the Office fix: "The Bedroom doesn't have a
# Netflix-capable device" — in a room whose RECORD holds a TV, an Apple TV and
# a Shield. roomdevices.available() deliberately excludes media_player ("AV is
# the committed activity's job"), and I declared that partial list COMPLETE.
# The model then reasoned correctly from a false fact. Same fault as the
# phantom registry acts: a surface claiming a completeness it does not have.
# The contents builder now merges BOTH halves: the record's AV (with roles)
# plus the non-AV list.
class _Cl:
    def snapshot(self, ids):
        return {i: {"attributes": {"friendly_name":
                    i.split(".")[-1].replace("_", " ").title()}} for i in ids}

class _Pj:
    @staticmethod
    def load():
        return {"areas": {"bedroom": {
            "area_id": "bedroom",
            "display": "media_player.bedroom_tv",
            "sources": ["media_player.bedroom_apple_tv", "media_player.bedroom_shield"],
            "speakers": ["media_player.bedroom_sonos"],
            "audio": [], "tvaudio": []}}}

from proos import roomdevices as _rd                              # noqa: E402
_orig_avail = _rd.available

_rd.available = lambda client, aid: []          # the Bedroom case: NO non-AV
c = assist._room_contents(_Cl(), _Pj, "bedroom")
check("a room with AV but no non-AV devices is NOT reported empty",
      c is not None and len(c) >= 4)
check("  the display, sources and speakers are all present",
      any("Tv" in (d.get("name") or "") for d in c)
      and sum(1 for d in c if d.get("role") == "source") == 2)
check("  and each carries its role so the model knows what it is",
      any(d.get("role") == "display" for d in c)
      and any(d.get("role") == "speaker" for d in c))
w_av = {"area_id": "bedroom", "area_name": "Bedroom", "confidence": "certain",
        "contents": c}
inv_av = W(w_av)
check("  the prompt shows the sources by name",
      "Bedroom Apple Tv" in inv_av and "Bedroom Shield" in inv_av)
check("  and the role rides with the name",
      "(source)" in inv_av and "(display)" in inv_av)

_rd.available = lambda client, aid: [{"entity_id": "light.bedroom_lamp",
                                      "domain": "light", "name": "Bedroom Lamp"}]
c2 = assist._room_contents(_Cl(), _Pj, "bedroom")
check("both halves merge — AV from the record, the rest from roomdevices",
      any(d.get("role") == "display" for d in c2)
      and any(d.get("domain") == "light" for d in c2))

_rd.available = lambda client, aid: None
c3 = assist._room_contents(_Cl(), _Pj, "bedroom")
check("roomdevices unavailable still yields the record's AV",
      c3 is not None and any(d.get("role") == "display" for d in c3))

class _PjNone:
    @staticmethod
    def load():
        return {"areas": {}}
c4 = assist._room_contents(_Cl(), _PjNone, "bedroom")
check("no record AND no roomdevices -> None, so nothing false is claimed",
      c4 is None)

_rd.available = _orig_avail

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
print("""
MANUAL GATE — not testable here, and not faked with a string check:
  1. Open Assist from a room page in Pro and say "turn the lights off in here".
     The right room's lights go off, and it does not ask.
  2. Open Assist from the Health page (no room) and say the same.
     It asks WHICH room, and that answer is the consent — it then acts.
  3. Set the room chip to a room you are not in, and say it again.
     It acts on the chip's room, because you told it. That is correct.
""")
sys.exit(1 if FAIL else 0)

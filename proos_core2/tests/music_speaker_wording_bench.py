"""The word "speaker" is reserved for the COMMISSIONED members — the
music engine's handle is served under its own name and demotes nobody.
Run: python3 tests/music_speaker_wording_bench.py

23 Aug 2026, registers 262 → 263. Found by DAVE'S OWN ACCEPTANCE PRESS on
C2 slice 1 (Core 1.0.507 live, verified): asked "what speakers are in the
office", Assist answered that the Office has ONE committed speaker and
the HomePod "is not currently committed" — THE RECORD COMMITS BOTH, read
from his box at that moment. The tool result listed both as members; the
model said one.

The cause was a NAME: the room's data also carried a SINGULAR field
called `music_speaker` — actually the music ENGINE's handle on the room
(the same physical box as a committed speaker, reached through the
engine). A singular field wearing the word "speaker" reads as "the
room's one real speaker", and the model trusted the name over the list
beside it.

1.0.508 hung a caption off the bad name. Dave challenged it — "are we
back to writing rules to make it answer the way we want?" — and he was
right: a caption is words the model can skip. 1.0.509 fixes the NAME
instead (his lexicon law, applied to what the MODEL reads): the field is
served as `music_engine_player`; nothing singular wears "speaker" any
more; the member list is the only answer to "who are the room's
speakers".

DRIVEN — the real t_rooms_overview with the engine linked:
 1. the engine's handle is served as music_engine_player — and NO field
    named music_speaker is served at all
 2. BOTH committed speakers still ride as members with role "speaker" —
    the handle never eats the list (fixture split across audio[] and the
    legacy speakers[], so losing EITHER harvest loses a speaker and the
    check can fail)
WORDING PIN (a spelling test, named as one — the note is served words):
 3. the note calls it the engine's own handle, not an extra speaker
"""
import os
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import assist                                        # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


# Dave's Office as his box held it at the acceptance press: BOTH
# committed — one carried in audio[], one only in the legacy speakers[].
OFFICE = {"area_id": "office", "name": "Office", "kind": "music",
          "committed": True, "display": None, "sources": [], "tvaudio": None,
          "audio": ["media_player.office_office"],
          "speakers": ["media_player.office_2_office_2"], "meta": {}}


class Project:
    def load(self):
        return {"areas": {"office": OFFICE}}


class Client:
    def area_registry(self):
        return [{"area_id": "office", "name": "Office"}]

    def entity_registry(self):
        return []

    def device_registry(self):
        return []

    def snapshot(self, ids):
        return {e: {"attributes": {"friendly_name": "X"}} for e in ids}


r = object.__new__(assist.ToolRunner)
r.client = Client()
r.project = Project()
r.user = {"id": "h"}
r.ma = object()                       # engine linked
r._room_ma_speaker = lambda aid: "media_player.office_ma_handle"

out = r.t_rooms_overview({})
office = next(x for x in out["rooms"] if x["area_id"] == "office")

# ── 1 · the handle wears its own name — never "speaker" ────────────────────
check("the engine's handle is served as music_engine_player",
      office.get("music_engine_player"), "media_player.office_ma_handle")
check("NO field named music_speaker is served any more",
      "music_speaker" not in office)

# ── 2 · the handle never eats the member list ──────────────────────────────
check("BOTH committed speakers still ride as members with role 'speaker'",
      sorted(m["entity_id"] for m in office["members"]
             if m.get("role") == "speaker"),
      ["media_player.office_2_office_2", "media_player.office_office"])

# ── 3 · the note says what it is, in one clause ─────────────────────────────
note = out.get("note") or ""
check("the note calls it the engine's own handle, not an extra speaker",
      "music engine's own handle" in note
      and "not an extra speaker" in note)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

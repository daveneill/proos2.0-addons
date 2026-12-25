"""
Assist rooms_overview bench — run: python3 tests/assist_overview_bench.py

B4 (trust audit remainder, closed 3 Aug): Assist grounds itself on
rooms_overview, so it must see the SAME truth the dashboards see.

RULES PINNED
------------
1. Members include speakers[] (legacy split) and tvaudio — the A2/A3
   gaps room_devices() fixed must not survive here.
2. First role wins on duplicates (a display also listed as a source
   stays display) — the A1 rule.
3. The room's verdict carries external and devices{} — Assist must know
   a lit room is externally driven and which devices are lit, or its
   diagnosis contradicts the panel.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from proos.assist import ToolRunner                            # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(f"{name}: wanted {want!r} got {got!r}")
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


TV = "media_player.family_room_tv"
ATV = "media_player.family_room_atv"
SON = "media_player.family_room_sonos"
BAR = "media_player.family_room_soundbar"

REC = {"area_id": "family_room", "name": "Family Room", "kind": "av",
       "committed": True, "display": TV, "tvaudio": BAR,
       "sources": [TV, ATV], "audio": [], "speakers": [SON],
       "activities": []}

VATTRS = {"label": "On", "verified": True, "external": True,
          "sentence": "TV and Shield are on", "env_line": "2 lights on",
          "devices": {TV: {"role": "display", "state": "on"},
                      ATV: {"role": "source", "state": "playing"}}}


class FakeProject:
    def load(self):
        return {"areas": {"family_room": REC}}


class FakeClient:
    def area_registry(self):
        return [{"area_id": "family_room", "name": "Family Room"}]

    def snapshot(self, ents):
        out = {e: {"state": "on", "attributes": {}} for e in ents}
        out["sensor.proos_activity_family_room"] = {
            "state": "on", "attributes": VATTRS}
        return out


eng = ToolRunner.__new__(ToolRunner)
eng.project = FakeProject()
eng.client = FakeClient()
eng.ma = None            # music tools unlinked in this bench

out = eng.t_rooms_overview({})
room = out["rooms"][0] if isinstance(out, dict) else out[0]
roles = {m["entity_id"]: m["role"] for m in room["members"]}

check("speakers[] members present (A2)", SON in roles, True)
check("  with role speaker", roles.get(SON), "speaker")
check("tvaudio member present (A3)", BAR in roles, True)
check("first role wins: display also a source stays display (A1)",
      roles.get(TV), "display")
check("verdict carries external", room.get("verdict", {}).get("external"),
      True)
# TOKEN BUDGET (Dave, 4 Aug — 429 rate limits): devices{} is NOT repeated on
# the verdict; members[] already carries every committed device's live state
# and the served sentence says what it means. This payload is resent on every
# tool round, so the duplicate cost ~8× per conversation.
check("verdict does NOT repeat devices{} (members[] carries the truth)",
      room.get("verdict", {}).get("devices"), None)
check("…and members[] still carries the device states",
      bool(room.get("members")) and all("state" in m for m in room["members"]),
      True)
check("verdict carries the SERVED sentence (Assist says what the glass shows)",
      room.get("verdict", {}).get("sentence"), "TV and Shield are on")
check("verdict carries the served env_line",
      room.get("verdict", {}).get("env_line"), "2 lights on")

# ── VERIFY, DON'T RELAY (Dave, 4 Aug: Assist reported a Marantz offline
#    while it was working, then agreed with him, then hedged) ──────────────
from proos import assist as _a                                # noqa: E402
_P = _a._system_prompt({"name": "Dave", "role": "owner"}, "Home", None)
# ── RE-ANCHORED BY THE CUT (19 Aug 2026, register 227) ──────────────────
# The doctrine was 3,216 words. Everything TOPIC-specific in it — true
# only when that subject arises — moved to the knowledge store (register
# 226), read when relevant instead of recited before every question. The
# rulings did not change and were not dropped: the pin follows the
# content. Delete one from the store and these fail.
from proos import knowledge as _kstore                            # noqa: E402

STORE = " ".join(" ".join(d["body"].lower().split())
                 for d in _kstore.shipped())

check("verify-don't-relay is written down (store)",
      "verify, don't relay" in STORE, True)
check("…an incident is a report, not the truth",
      "not the truth" in STORE, True)
check("…live state must be read before calling anything offline",
      "read its live state" in STORE, True)
check("…a user contradiction is treated as EVIDENCE, not politeness",
      ("that is evidence" in STORE and "never agree politely" in STORE), True)
check("…hedging is banned", "never hedge" in STORE, True)
check("…a powered-off device is not a fault", "off is off" in STORE, True)
check("…and the PROMPT still forbids claiming what wasn't read",
      "nothing is claimed that was not read" in _P.lower(), True)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

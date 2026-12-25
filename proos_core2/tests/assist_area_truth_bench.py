"""
Assist area-truth bench — run: python3 tests/assist_area_truth_bench.py

THE DEFECT THIS EXISTS FOR — Dave, 12 Aug, standing in his office:

    "I went to the office and asked to turn lights off and it responded with
     'The lights in the office are now turned off' — so great, it knew I was in
     the office, but I DON'T HAVE ANY LIGHTS IN THE OFFICE. It should know that
     if it's confirming before acting!"

WHAT ACTUALLY HAPPENED. `t_area_control` posted `light.turn_off` with
`area_id: office` and returned `{"ok": True}` — because that is what the HTTP
call returned. Home Assistant answers 200 for a service call that matches ZERO
entities; it is a successful no-op. The tool relayed the HTTP result and the
model faithfully reported it as done.

**The tool told the truth about the API call and a lie about the house.**

That is precisely the doctrine the audit found was PROMPT-ONLY:
"before you report a state, read it" · "verify, don't relay" · and the first law,
"never assume — if it cannot confirm, it asks". A prompt cannot save a tool that
reports success it did not earn. So this is enforced in CODE.

THE RULE THIS BENCH HOLDS:
  An acting tool must report WHAT IT AFFECTED, never that the call returned 200.
  Nothing to act on is not a success — it is an answer: "there are no lights in
  the Office."

ONE MECHANISM. The count comes from `roomdevices.available()`, the same source
`t_area_entities` already uses. A second way to ask "what is in this room" is
the fault the product's own law names as the cause of most defects here.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import assist                                        # noqa: E402
from proos import roomdevices                                   # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


_AREAS = [{"area_id": "office", "name": "Office"},
          {"area_id": "lounge", "name": "Lounge"}]


class _Client:
    def __init__(self):
        self.posts = []                        # every _req, in order

    def area_registry(self):
        return _AREAS

    def snapshot(self, ids):
        return {}

    def _req(self, method, path, payload=None):
        self.posts.append((method, path, payload or {}))
        return {"ok": True}                    # HA says 200 even for a no-op

    def call_service(self, domain, service, entity_id, data=None):
        self.posts.append(("SVC", domain + "." + service, entity_id))
        return {"ok": True}


class _Proj:
    def load(self):
        return {"areas": {}}


# The office has audio and nothing else — Dave's actual room.
OFFICE = [{"entity_id": "media_player.office_homepod", "domain": "media_player",
           "name": "Office HomePod", "state": "idle"},
          {"entity_id": "media_player.office_sonos", "domain": "media_player",
           "name": "Office Sonos", "state": "idle"}]
LOUNGE = [{"entity_id": "light.lounge_lamp", "domain": "light",
           "name": "Lounge Lamp", "state": "on"},
          {"entity_id": "light.lounge_downlights", "domain": "light",
           "name": "Lounge Downlights", "state": "on"},
          {"entity_id": "switch.lounge_fan", "domain": "switch",
           "name": "Lounge Fan", "state": "off"}]
_ROOMS = {"office": OFFICE, "lounge": LOUNGE}

_real_available = roomdevices.available
roomdevices.available = lambda client, aid: _ROOMS.get(aid, [])


def _runner():
    c = _Client()
    return assist.ToolRunner(c, None, _Proj(), {}), c


# ── THE REPORTED BUG ───────────────────────────────────────────────────────
r, c = _runner()
out = r.t_area_control({"area_id": "office", "domain": "light", "action": "turn_off"})
check("a room with no lights does NOT report success",
      not out.get("ok"))
check("  …and makes NO service call at all",
      len([p for p in c.posts if p[0] == "POST"]) == 0)
check("  …and says so in words that name the room and the thing",
      "office" in str(out).lower() and "light" in str(out).lower())
check("  …and reports zero affected, so the model cannot claim otherwise",
      out.get("affected") == 0)

# ── AND THE OPPOSITE: a room that DOES have them still works ───────────────
r, c = _runner()
out = r.t_area_control({"area_id": "lounge", "domain": "light", "action": "turn_off"})
check("a room WITH lights still acts",
      out.get("ok") is True)
check("  …makes exactly one service call",
      len([p for p in c.posts if p[0] == "POST"]) == 1)
# RE-PINNED 1143: was "targets the area, not a sprayed entity list". Read on Dave's box 1 Nov: the platform's area call
# takes EVERY entity of that domain in the room — a TV's own Power switch, anything hidden from Assist. It is still ONE
# call (not sprayed), now naming exactly the devices it counted; only an unreadable room falls back to the area.
check("  …ONE call naming exactly the devices it counted, not the whole area",
      "area_id" not in c.posts[0][2] and sorted(c.posts[0][2].get("entity_id") or []) == sorted(out.get("target_ids") or [])
      and len(c.posts[0][2].get("entity_id") or []) == 2)
check("  …and reports HOW MANY it affected, not just that it was called",
      out.get("affected") == 2)

# ── the count must be per DOMAIN, not per room ─────────────────────────────
r, c = _runner()
out = r.t_area_control({"area_id": "lounge", "domain": "switch", "action": "turn_on"})
check("the count is domain-specific (1 switch, not 3 devices)",
      out.get("ok") is True and out.get("affected") == 1)

r, c = _runner()
out = r.t_area_control({"area_id": "lounge", "domain": "fan", "action": "turn_on"})
check("a domain the room lacks is refused even in a busy room",
      (not out.get("ok")) and out.get("affected") == 0
      and len([p for p in c.posts if p[0] == "POST"]) == 0)

# ── ONE MECHANISM ──────────────────────────────────────────────────────────
# The room's contents must come from the SAME place `area_entities` reads.
src = assist.ToolRunner.t_area_control.__doc__ or ""
import inspect                                                   # noqa: E402
body = inspect.getsource(assist.ToolRunner.t_area_control)
check("it asks roomdevices, the one source for what is in a room",
      "roomdevices" in body)
check("  …and does not invent a second way to ask",
      "device_registry" not in body and "entity_registry" not in body)

# ── the existing rails still hold ──────────────────────────────────────────
r, c = _runner()
out = r.t_area_control({"area_id": "lounge", "domain": "lock", "action": "unlock"})
check("a domain outside the whitelist is still refused",
      bool(out.get("error")) and len([p for p in c.posts if p[0] == "POST"]) == 0)
r, c = _runner()
out = r.t_area_control({"area_id": "lounge", "domain": "light", "action": "explode"})
check("an action outside the whitelist is still refused",
      bool(out.get("error")) and len([p for p in c.posts if p[0] == "POST"]) == 0)

roomdevices.available = _real_available
print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
print("""
MANUAL GATE — the sentence that started this:
  Stand in the Office and say "turn the lights off".
  It must answer that there are no lights in the Office — NOT that it did it.
""")
sys.exit(1 if FAIL else 0)

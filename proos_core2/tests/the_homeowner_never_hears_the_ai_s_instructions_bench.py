"""THE HOMEOWNER NEVER HEARS THE AI'S INSTRUCTIONS.
Run: python3 tests/the_homeowner_never_hears_the_ai_s_instructions_bench.py

Register 933b, 18 Oct 2026. Read on the G-Flip through a real turn (/assist/chat, Office, "turn the
office lights on", 51 ms on the fast road), spoken on the Office speaker:

    "I couldn't do that — there are no lights in the Office, so there was nothing to turn on —
     tell them that rather than reporting it done."

area_control's "error" was written TO THE AI. On the fast road no AI rewrites a tool's error: it
is spoken as "I couldn't do that — <error>." So "error" holds the homeowner's words only, and the
instruction for the AI rides in "note" -- as the other tools here already do. Dave, 06:37: "yes go".

DRIVEN: the real ToolRunner.t_area_control with a stand-in room. READ (named so): no "error" string
literal in assist.py carries an instruction meant for the AI.
"""
import os
import re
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


class _Client:
    def __init__(self):
        self.posts = []

    def area_registry(self):
        return [{"area_id": "office", "name": "Office"}]

    def snapshot(self, ids):
        return {}

    def _req(self, method, path, payload=None):
        self.posts.append((method, path, payload or {}))
        return {"ok": True}

    def call_service(self, domain, service, entity_id, data=None):
        self.posts.append(("SVC", domain + "." + service, entity_id))
        return {"ok": True}


class _Proj:
    def load(self):
        return {"areas": {}}


roomdevices.available = lambda client, aid: [{"entity_id": "media_player.office_office", "domain": "media_player",
                                              "name": "Office", "state": "idle"}]
r = assist.ToolRunner(_Client(), None, _Proj(), {})
out = r.t_area_control({"area_id": "office", "domain": "light", "action": "turn_on"})
spoken = "I couldn't do that — %s." % str(out.get("error")).rstrip(".")      # the fast road's own words
check("a room with no lights: what the homeowner hears is the true thing, in a person's words",
      spoken == "I couldn't do that — there are no lights in the Office, so there was nothing to turn on.")
check("  …with no instruction for the AI in it", not re.search(r"tell them|tell the user|rather than", spoken, re.I))
check("  …the AI still gets its instruction, in note", out.get("note") == "tell them that rather than reporting it done")
check("  …and still nothing was claimed or sent", (out.get("ok"), out.get("affected"), r.client.posts) == (False, 0, []))

SRC = open(os.path.join(os.path.dirname(__file__), "..", "proos", "assist.py"), encoding="utf-8").read()
leaks = []
for m in re.finditer(r'"error":\s*((?:"(?:[^"\\]|\\.)*"\s*)+)', SRC):
    if re.search(r"tell (them|the user)|rather than reporting|offer flag_for_pro", m.group(1), re.I):
        leaks.append(SRC.count("\n", 0, m.start()) + 1)
check("READ: no \"error\" literal in assist.py carries an instruction for the AI (lines: %s)" % (leaks or "none"),
      not leaks)

print("\n%d checks passed, %d failed%s" % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

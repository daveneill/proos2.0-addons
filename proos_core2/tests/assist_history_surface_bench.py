"""THE CONVERSATION, READ BACK — the turns were always kept; now they are
served.
Run: python3 tests/assist_history_surface_bench.py

15 Sep 2026, register 464. Dave read a conversation on the Dashboard that
"was giving far too much information" and asked me to look at it. I could
not: Core writes every turn, one line per login, to its own store, and
NOTHING served it — a route for what Assist remembers, a route for its action
audit, and none for the conversation itself. Assist's own history_search is
the only reader, and it is scoped to the login that had the chat, so a Pro
session signed in as Developer cannot reach the Home login's.

THE DOOR IS THE ONE ALREADY RULED (register 428, for Memory): your own
always; somebody else's for the installer who is asked "why does it keep
doing X". Read only — forgetting stays the person's own act in their own app.

RULES DRIVEN (the real module; the store faked):
 1. history_view serves WHOLE turns, newest first — memory_view's taste is
    clipped on purpose, this is the transcript
 2. it pages: a limit, a `before` cursor, and it says whether there is more
 3. it can be searched, so "what did we say about the office" is answerable
 4. history_logins lists which logins have one, with how many turns and when
 5. the route's door: own always, another login installer-and-above, the
    login list installer-and-above
 6. nothing here writes, deletes or forgets
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
TD = tempfile.mkdtemp(prefix="proos_hs_")
os.environ["PROOS_DATA_DIR"] = TD

from proos import assist  # noqa: E402

PASS = 0
FAIL = []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  %s  wanted %r got %r" % (name, want, got))


# a store with two logins and a long turn
assist._HIST_DIR = os.path.join(TD, "assist_history")
os.makedirs(assist._HIST_DIR, exist_ok=True)
LONG_Q = "why does the office light keep " + ("turning itself off " * 30)
LONG_A = "Because " + ("the automation runs at dusk " * 40)
now = time.time()
with open(os.path.join(assist._HIST_DIR, "home.jsonl"), "w", encoding="utf-8") as fh:
    for i in range(5):
        fh.write(json.dumps({"ts": now - (5 - i) * 3600, "session": "s1",
                             "user": "turn %d" % i, "assistant": "reply %d" % i}) + "\n")
    fh.write(json.dumps({"ts": now, "session": "s1", "user": LONG_Q,
                         "assistant": LONG_A, "where": "Office"}) + "\n")
with open(os.path.join(assist._HIST_DIR, "dave.jsonl"), "w", encoding="utf-8") as fh:
    fh.write(json.dumps({"ts": now - 86400, "session": "s2",
                         "user": "commission the study", "assistant": "done"}) + "\n")

# 1 · whole turns, newest first
v = assist.history_view("home")
check("the turns come back newest first", [t["you"] for t in v["turns"]][:2],
      [LONG_Q, "turn 4"])
check("  …WHOLE — neither side is clipped",
      (v["turns"][0]["you"] == LONG_Q, v["turns"][0]["assistant"] == LONG_A), (True, True))
check("  …with the day and the time said, and the room when it was known",
      (bool(v["turns"][0]["when"]), bool(v["turns"][0]["day"]),
       v["turns"][0].get("where")), (True, True, "Office"))
check("  …and the total is stated", v["total"], 6)
check("memory_view still serves the short taste, unchanged",
      len(assist.memory_view("home")["recent"][0]["assistant"]) <= 300, True)

# 2 · it pages
p1 = assist.history_view("home", limit=2)
check("a page is the size asked for", len(p1["turns"]), 2)
check("  …and says there is more", p1["more"], True)
p2 = assist.history_view("home", limit=2, before=p1["next_before"])
check("  …the next page carries on from the cursor, no overlap",
      [t["you"] for t in p2["turns"]], ["turn 3", "turn 2"])
check("  …and the last page says there is no more",
      assist.history_view("home", limit=200)["more"], False)

# 3 · it can be searched
s = assist.history_view("home", query="office light")
check("a search finds the turn by what was said", len(s["turns"]), 1)
check("  …and looks at the reply too",
      len(assist.history_view("home", query="automation runs at dusk")["turns"]), 1)

# 4 · which logins have one
ls = assist.history_logins()
check("both logins are listed, busiest-last-spoken first",
      [r["id"] for r in ls], ["home", "dave"])
check("  …with the turn count and when they last spoke",
      (ls[0]["turns"], bool(ls[0]["last"])), (6, True))
check("  …and a login with no file is not invented",
      any(r["id"] == "nobody" for r in ls), False)

# 5 · the route's door
SRV = open(os.path.join(ROOT, "server.py"), encoding="utf-8").read()
i = SRV.index('if parts == ["assist", "history"]:')
route = SRV[i:i + 1800]
check("the route exists and is served by the assist module",
      "_assist.history_view(" in route and "_assist.history_logins()" in route)
check("  …signed in, always", '"sign in required"' in route)
check("  …another login needs installer and above",
      'who != u.get("id")' in route and "installer access required" in route)
check("  …and so does the login list", "logins" in route and route.count("installer access required") >= 2)

# 6 · it is a reading, not a door to change anything
check("the module gained no writer", hasattr(assist, "history_delete"), False)
check("  …and the route is a GET, with no POST twin",
      'if parts == ["assist", "history"]:' in SRV
      and SRV.count('if parts == ["assist", "history"]:') == 1)

print("\n%d checks passed, %d failed%s" % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

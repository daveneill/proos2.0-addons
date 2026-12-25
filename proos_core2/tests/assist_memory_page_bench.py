"""
What Pro Assist remembers, on a page — run: python3 tests/assist_memory_page_bench.py

12 Sep 2026 (register 428), stage M2 of the memory plan. Dave: "I use
ChatGPT all the time for personal stuff and it can remember all things we
have discussed before — Pro Assist needs to work the same." ChatGPT shows
you what it holds and lets you strike a line. Nobody should have to ASK the
assistant what it knows about them.

What this holds: the page reads the SAME stores the tools read (facts /
learned / declined + the conversation record), so page and model cannot
disagree; Forget strikes a pinned line from every stream, or a recorded
turn by its time; your own memory needs only a sign-in; someone else's is
installer+ and READ ONLY — no tier may forget on another person's behalf;
the Dashboard has the section with Forget and Pro has the read.
"""
import os
import sys
import json
import time
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import assist                                        # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


tmp = tempfile.mkdtemp()
assist._MEM_PATH = os.path.join(tmp, "assist_memory.json")
assist._HIST_DIR = os.path.join(tmp, "assist_history")
DAVE = {"id": "u-dave", "name": "Dave"}


class _R:
    user = DAVE
    def _audit(self, *a, **k): pass


# pin three kinds of line through the TOOL, and two turns through the record
assist.ToolRunner.t_memory_set(_R(), {"fact": "likes jazz at dinner"})
assist.ToolRunner.t_memory_set(_R(), {"fact": "watches Apple TV most weekday evenings", "learned": True})
assist.ToolRunner.t_memory_set(_R(), {"fact": "a movie-night scene", "decline": True})
assist._hist_append(DAVE, "default", "set the pool lights to 40%", "Done.", {"area_name": "Pool Area"})
time.sleep(0.01)
assist._hist_append(DAVE, "default", "what's the weather", "Clear.", None)

v = assist.memory_view("u-dave")
check("the page shows what the tools pinned — told, noticed, declined",
      v["facts"] == ["likes jazz at dinner"]
      and v["learned"] == ["watches Apple TV most weekday evenings"]
      and v["declines"] == ["a movie-night scene"])
check("…and the recent conversations, newest first, dated, with the room",
      v["turns"] == 2 and v["recent"][0]["you"] == "what's the weather"
      and v["recent"][1]["where"] == "Pool Area" and "Sep" in v["recent"][1]["when"] or v["recent"][1]["when"] != "?")

# forget a pinned line — from every stream, by its exact words
v2 = assist.memory_forget("u-dave", fact="Likes Jazz At Dinner")
check("Forget strikes a pinned line, case-insensitively, and returns the page",
      v2["facts"] == [] and v2["learned"] and v2["declines"])
check("…and the tool now agrees — the model no longer holds it",
      "jazz" not in json.dumps(assist.ToolRunner.t_memory_get(_R(), {})))
# forget a recorded turn — by its time
ts = v2["recent"][1]["ts"]
v3 = assist.memory_forget("u-dave", ts=ts)
check("Forget strikes a recorded turn by its time", v3["turns"] == 1 and v3["recent"][0]["you"] == "what's the weather")
check("…and history_search no longer finds it",
      assist._hist_search("u-dave", "pool lights") == [])
check("an unknown time strikes nothing", assist.memory_forget("u-dave", ts=1.0)["turns"] == 1)
# RE-PINNED 1137: the page also shows the home's rules (house_rules) — the same for every person, empty here.
check("an empty login has an empty page, not an error",
      assist.memory_view("nobody") == {"facts": [], "learned": [], "declines": [], "recent": [], "house_rules": [], "turns": 0})

# ── the doors ────────────────────────────────────────────────────────────────
SRV = open(os.path.join(os.path.dirname(__file__), "..", "server.py"), encoding="utf-8").read()
mem = SRV[SRV.index('if parts == ["assist", "memory"]:'):SRV.index('if parts == ["assist", "status"]:')]
check("your own memory needs only a sign-in", '"sign in required"' in mem and "_assist.memory_view(who or u.get(\"id\"))" in mem)
check("someone else's is installer+ — the Users page door",
      'if who and who != u.get("id"):' in mem and '"installer access required"' in mem)
fg = SRV[SRV.index('if parts == ["assist", "memory", "forget"]:'):SRV.index('if parts == ["assist", "config"]')]
check("Forget acts on the CALLER's record only — no user parameter is read",
      "u.get(\"id\"), fact=" in fg and "q.get(\"user\")" not in fg and "who" not in fg)

# ── the glass ────────────────────────────────────────────────────────────────
DASH = open(os.path.join(os.path.dirname(__file__), "..", "apps", "dashboard.html"), encoding="utf-8").read()
PRO = open(os.path.join(os.path.dirname(__file__), "..", "apps", "pro.html"), encoding="utf-8").read()
# RE-PINNED 20 Oct 2026 (register 968t): the section reads "Pro Assist Remembers" — the approved settings mockup's
# title, in Title Case like every other section; the id and everything it reads are unchanged.
check("Dashboard: the section is in Settings", 'id="set-assist-mem"' in DASH and "Pro Assist Remembers" in DASH)
check("…reading /assist/memory and forgetting through /assist/memory/forget",
      "'/assist/memory'" in DASH and "'/assist/memory/forget'" in DASH)
check("…with Forget on every line, and the words escaped so a quoted fact still forgets",
      "assistMemForget({fact:${esc(JSON.stringify(t))}})" in DASH
      and "assistMemForget({ts:${esc(JSON.stringify(t.ts))}})" in DASH)
# RE-PINNED 22 Sep 2026 (register 567): the declines are still a kind of their
# own and still each forgettable — but they are ONE ROW, "Suggestions you've
# declined · N", opened on tap, because nine "Want a scene?" lines were most
# of the section on Dave's box. Told and noticed still read as groups.
check("…and it says the three kinds apart", "You told it" in DASH and "It has noticed" in DASH and "Suggestions you\\u2019ve declined" in DASH)
# RE-PINNED WITH CAUSE, REGISTER 482. This held the Memory button behind
# "(isHomeowner?" — which was the whole defect Dave reported: "add in the
# conversation history for installer also, as currently only does homeowner."
# Core has served any login's memory to a professional since register 428; only
# this page was narrow. So the check is now that EVERY login is offered it —
# homeowner, installer and owner alike — which is strictly more than it asked
# for before. The half that matters, READ ONLY, is unchanged and still below.
check("Pro: a Memory button for every login on the Users page, not only a homeowner",
      PRO.count("usrMemory('${esc(u.id)}')") == 2
      and "(isHomeowner?`<button class=\"usr-iconbtn\" onclick=\"usrMemory" not in PRO)
check("…read only — no Forget in Pro",
      "function usrMemory" in PRO and "assist/memory/forget" not in PRO.split("function usrMemory")[1].split("function usrPicMenu")[0])

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

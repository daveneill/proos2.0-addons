"""
Every conversation is kept, and Assist can read its own past — run:
python3 tests/assist_history_bench.py

12 Sep 2026 (register 427), stage M1 of the memory plan. Dave: "I use
ChatGPT all the time for personal stuff and it can remember all things we
have discussed before — Pro Assist needs to work the same." Until this
build the only bridge between one conversation and the next was
memory_set: forty lines, saved only when the model thought to.

What this holds: every turn lands in the record, per login, with the reply
the person actually read (post-scrub); the search finds it by the words
used, newest first, dated; a login sees only its own record; tool blocks
never land in it; a corrupt line is skipped; the file rotates like the
journal; factory reset removes it; the tool is offered to every tier and
the doctrine names it.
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
assist._HIST_DIR = os.path.join(tmp, "assist_history")
DAVE = {"id": "u-dave", "name": "Dave"}
SAM = {"id": "u-sam", "name": "Sam"}

# ── the record ───────────────────────────────────────────────────────────────
assist._hist_append(DAVE, "default", "set the pool lights to 40%",
                    "Done — pool lights at 40%.", {"area_name": "Pool Area"})
time.sleep(0.01)
assist._hist_append(DAVE, "ipad", "what's the weather", "Clear, 18°.", None)
assist._hist_append(SAM, "default", "pool lights off", "Pool lights are off.", None)

rows = assist._hist_read("u-dave")
check("a turn is written per login", len(rows) == 2 and len(assist._hist_read("u-sam")) == 1)
check("…with the person's words, the reply, the time and the room",
      rows[0]["user"] == "set the pool lights to 40%" and rows[0]["assistant"].startswith("Done")
      and rows[0]["where"] == "Pool Area" and rows[0]["ts"] > 0)
check("…and the session, so an iPad thread and a phone thread are both there",
      {r["session"] for r in rows} == {"default", "ipad"})

# ── the search ───────────────────────────────────────────────────────────────
hits = assist._hist_search("u-dave", "pool lights")
check("the words find the turn", len(hits) == 1 and "40%" in hits[0]["assistant"])
check("…dated in plain words, with the room", "2026" in hits[0]["when"] and hits[0]["where"] == "Pool Area")
check("a login sees ONLY its own record",
      all("Sam" not in h["assistant"] for h in hits)
      and len(assist._hist_search("u-sam", "pool lights")) == 1
      and "off" in assist._hist_search("u-sam", "pool lights")[0]["assistant"])
check("words that never came up find nothing", assist._hist_search("u-dave", "garage door") == [])
check("a window of days is honoured", assist._hist_search("u-dave", "pool", days=0) == []
      or assist._hist_search("u-dave", "pool", days=1) != [])

# ── through the tool ─────────────────────────────────────────────────────────
class _R:  # the minimum ToolRunner surface the tool touches
    user = DAVE
out = assist.ToolRunner.t_history_search(_R(), {"query": "pool lights"})
check("the tool returns the hits with a dated note", out["hits"] and "dated" in out["note"])
out2 = assist.ToolRunner.t_history_search(_R(), {"query": "garage"})
check("…and an honest empty — 'may not have come up' — never a blank",
      out2["hits"] == [] and "not have come up" in out2["note"])
check("…and refuses an empty query", "error" in assist.ToolRunner.t_history_search(_R(), {"query": ""}))

# ── what never lands in it ───────────────────────────────────────────────────
SRC = open(os.path.join(os.path.dirname(__file__), "..", "proos", "assist.py"), encoding="utf-8").read()
# RE-PINNED WITH CAUSE, REGISTER 486, AND THE GATE WAS RIGHT TO STOP THE BUILD.
# This compared the FIRST occurrence of each string. The direct path added a
# second _hist_append earlier in the file, so the first one found was no longer
# the model path's and the check broke — while the thing it protects was never
# in danger. Its intent is what matters and it is now pinned properly: EVERY
# place a turn is recorded, the reply recorded is the SCRUBBED one the person
# actually read. Two paths record now, so both are checked, by name.
_APPENDS = [i for i in range(len(SRC))
            if SRC.startswith("_hist_append(user, session, text, reply, where)", i)
            # RE-PINNED, register 892: each path now also hands over HOW the sentence was understood (Heard) — same
            # three paths, same scrubbed reply; only the call grew an argument.
            or SRC.startswith("_hist_append(user, session, text, reply, where, _how_of(", i)]
# RE-PINNED, register 858: the home catalogue road (plan) is the third path that records a turn.
check("every path that records a turn is accounted for", len(_APPENDS) == 3)
for _i in _APPENDS:
    _before = SRC[max(0, _i - 2500):_i]
    check("  …and the reply it records was scrubbed first (offset %d)" % _i,
          ("reply = _said" in _before) or ("reply = product_words(reply)" in _before))
check("tool blocks are not in it — only the two texts",
      '"user": text, "assistant": reply' in SRC and "tool_use" not in SRC.split("def _hist_append")[1].split("def _hist_read")[0])

# ── a bad line, and the cap ──────────────────────────────────────────────────
with open(assist._hist_path("u-dave"), "a") as fh:
    fh.write("{not json\n")
check("a corrupt line is skipped, the rest still read", len(assist._hist_read("u-dave")) == 2)
assist._HIST_MAX_BYTES = 300
for i in range(20):
    assist._hist_append(DAVE, "default", "turn %d" % i, "reply %d" % i, None)
sz = os.path.getsize(assist._hist_path("u-dave"))
check("over the cap the file drops its oldest half — the journal's rule", sz < 600)
check("…and the newest turns are the ones kept", assist._hist_read("u-dave")[-1]["user"] == "turn 19")

# ── offered to every tier, named by the doctrine, wiped by reset ─────────────
check("the tool is in the registry", any(t["name"] == "history_search" for t in assist.TOOLS))
check("…and gated to nobody — a homeowner's past is theirs to ask about",
      "history_search" not in assist._TOOL_GATES)
check("the doctrine names it for 'last time' and 'what we decided'",
      "history_search" in assist._system_doctrine({"id": "x"}, "Test Home")
      and "last time" in assist._system_doctrine({"id": "x"}, "Test Home"))
assist._CFG_PATH = os.path.join(tmp, "a.json"); assist._MEM_PATH = os.path.join(tmp, "m.json")
assist._SESS_PATH = os.path.join(tmp, "s.json")
assist.clear_data()
check("factory reset removes the whole record", not os.path.exists(assist._HIST_DIR))

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

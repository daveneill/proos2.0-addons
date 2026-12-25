"""
Assist memory-that-grows bench — run: python3 tests/assist_memory_learn_bench.py

Pro-Assistant habit layer, H3 (ProOS_Assist_Pro_Assistant_Design_2026-08-07):
memory grows from TOLD facts to LEARNED preferences. A learned item is pinned
separately, per person, marked soft — the person's own preferences that Assist
picked up, distinct from what they explicitly stated, and surfaced in the prompt
with a 'confirm before relying' caveat. Told memory is unchanged (backward
compatible). Learning is per PERSON and never mixes between people.
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import assist                                         # noqa: E402

# isolate the memory store to a temp file so the bench never touches real data
assist._MEM_PATH = os.path.join(tempfile.mkdtemp(), "mem.json")

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


def runner(uid, name):
    return assist.ToolRunner(object(), None, object(), {"id": uid, "name": name})


sam = runner("sam", "Sam")

# 1. a TOLD fact behaves exactly as before (backward compatible)
sam.t_memory_set({"fact": "kids' bedtime is 8pm"})
g = sam.t_memory_get({})
check("told fact lands in facts", "kids' bedtime is 8pm" in g.get("facts", []))
check("told fact is NOT in learned",
      all("bedtime" not in (l.get("text", "")) for l in g.get("learned", [])))

# 2. a LEARNED preference is pinned separately, marked learned
sam.t_memory_set({"fact": "prefers the kitchen HomePod for music", "learned": True})
g = sam.t_memory_get({})
learned_txt = [l.get("text") for l in g.get("learned", [])]
check("learned pref lands in learned", "prefers the kitchen HomePod for music" in learned_txt)
check("learned pref is NOT in facts",
      "prefers the kitchen HomePod for music" not in g.get("facts", []))
check("learned item carries a timestamp",
      all(isinstance(l.get("ts"), (int, float)) for l in g.get("learned", [])))

# 3. memory_get returns BOTH streams
check("memory_get returns facts and learned",
      "facts" in g and "learned" in g)

# 4. per-PERSON: Pat's learning never mixes with Sam's
pat = runner("pat", "Pat")
pat.t_memory_set({"fact": "likes the lounge dimmed for films", "learned": True})
gs, gp = sam.t_memory_get({}), pat.t_memory_get({})
check("Sam doesn't see Pat's learned pref",
      all("lounge" not in (l.get("text", "")) for l in gs.get("learned", [])))
check("Pat doesn't see Sam's learned pref",
      all("HomePod" not in (l.get("text", "")) for l in gp.get("learned", [])))

# 5. forget removes from BOTH streams (told and learned)
sam.t_memory_set({"fact": "HomePod", "forget": True})
g = sam.t_memory_get({})
check("forget clears the matching learned item",
      all("HomePod" not in (l.get("text", "")) for l in g.get("learned", [])))

# 6. the system prompt surfaces told AND learned, learned marked soft
sam.t_memory_set({"fact": "watches Apple TV most weekday evenings", "learned": True})
p = assist._system_context({"id": "sam", "name": "Sam"})
check("prompt surfaces told memory", "kids' bedtime is 8pm" in p)
check("prompt surfaces learned memory", "Apple TV most weekday evenings" in p)
check("prompt marks learned memory as soft / confirm-first",
      "learned" in p.lower() and ("confirm" in p.lower() or "soft" in p.lower()))

# 7. learned list is capped like facts (no unbounded growth)
for i in range(assist._MEM_MAX + 10):
    sam.t_memory_set({"fact": "pref number %d" % i, "learned": True})
check("learned list is capped at _MEM_MAX",
      len(sam.t_memory_get({}).get("learned", [])) <= assist._MEM_MAX)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

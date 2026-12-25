"""
Assist proactive-personalisation bench — run: python3 tests/assist_proactive_bench.py

Pro-Assistant habit layer, H5 (ProOS_Assist_Pro_Assistant_Design_2026-08-07): the
'how did it know that' moments — offering the right thing at the right moment and
routing to the device a person prefers — done with RESTRAINT. The engineering
core is that a DECLINE STICKS: when someone waves a suggestion off, it's
remembered so Assist never nags again. Suggestions are opt-in and consent-gated;
nothing here ever acts on its own.
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import assist                                         # noqa: E402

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

# 1. a DECLINE is remembered, in its own stream — separate from told/learned
sam.t_memory_set({"fact": "movie lighting suggestion", "decline": True})
g = sam.t_memory_get({})
dtxt = [d.get("text") for d in g.get("declines", [])]
check("decline is recorded in declines", "movie lighting suggestion" in dtxt)
check("decline is NOT a told fact", "movie lighting suggestion" not in g.get("facts", []))
check("decline is NOT a learned pref",
      all("movie lighting" not in (l.get("text", "")) for l in g.get("learned", [])))
check("declines carry a timestamp",
      all(isinstance(d.get("ts"), (int, float)) for d in g.get("declines", [])))

# 2. memory_get returns all three streams
check("memory_get returns facts, learned AND declines",
      all(k in g for k in ("facts", "learned", "declines")))

# 3. the decline surfaces in the prompt as 'do not re-offer'
sam.t_memory_set({"fact": "kitchen HomePod for music", "learned": True})
p = assist._system_context({"id": "sam", "name": "Sam"})
check("prompt surfaces declines as do-not-re-offer",
      "movie lighting suggestion" in p
      and ("re-offer" in p.lower() or "declined" in p.lower()))
check("prompt still surfaces learned preference for routing",
      "kitchen HomePod" in p)

# 4. per person — one person's decline never silences a suggestion for another
pat = runner("pat", "Pat")
gp = pat.t_memory_get({})
check("Pat has no inherited declines",
      all("movie lighting" not in (d.get("text", "")) for d in gp.get("declines", [])))

# 5. forget clears a decline (they change their mind)
sam.t_memory_set({"fact": "movie lighting", "forget": True})
check("forget clears the decline",
      all("movie lighting" not in (d.get("text", "")) for d in sam.t_memory_get({}).get("declines", [])))

# 6. declines are capped like the other streams
for i in range(assist._MEM_MAX + 8):
    sam.t_memory_set({"fact": "declined thing %d" % i, "decline": True})
check("declines list is capped at _MEM_MAX",
      len(sam.t_memory_get({}).get("declines", [])) <= assist._MEM_MAX)

# ── RE-ANCHORED BY THE CUT (19 Aug 2026, register 227) ──────────────────
# The doctrine was 3,216 words. Everything TOPIC-specific in it — true
# only when that subject arises — moved to the knowledge store (register
# 226), read when relevant instead of recited before every question. The
# rulings did not change and were not dropped: the pin follows the
# content. Delete one from the store and these fail.
from proos import knowledge as _kstore                            # noqa: E402

STORE = " ".join(" ".join(d["body"].lower().split())
                 for d in _kstore.shipped())

# ── doctrine: proactive, restrained, consent-gated, decline-aware ─────────────
doc = assist._system_prompt({"id": "x", "name": "Ana"}, "Home").lower()
check("doctrine: offer ONE suggestion (not a list/pitch)", "one suggestion" in doc)
check("opt-in, offered not done (store)", "opt-in" in STORE)
check("a decline STICKS in the prompt", "a decline sticks" in doc.lower())
check("  …and don't re-offer it (store)", "re-offer" in STORE)
check("record a decline, decline=true (store)", "decline=true" in STORE)
check("route ambiguous requests to what they like (store)",
      "route" in STORE and ("prefer" in STORE or "like" in STORE))
check("doctrine: never act without the yes", "never act without the yes" in doc)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

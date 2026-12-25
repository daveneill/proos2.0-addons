"""The knowledge store — what the product and the house have learned,
where Assist can read it. Run: python3 tests/knowledge_store_bench.py

DAVE'S RULING (19 Aug 2026): "I basically need THIS chat within Pro …
with the exception of having all this project documentation and
claude.md etc here, that should be the only difference into how assist
works in ProOS."

Measured that day: a Developer session holds the project's documents;
Assist held none. So every fact the product had learned lived in its
INSTRUCTIONS — 3,216 words standing in front of every question. This
store is where that knowledge goes instead: read when it is relevant,
not recited before every answer.

DRIVEN — the real module, a real temp data dir:
 1. the product's knowledge SHIPS with the build and is found
 2. a site note is written, read back, and survives a reload
 3. search finds a document by its words and returns the DOCUMENT'S own
    words as the snippet — never a summary of ours
 4. TIER: a homeowner reads the product's knowledge; the site's notes
    are the professional's record and are not offered to them
 5. the shipped layer is READ-ONLY on the box — a note cannot overwrite
    the product's own knowledge
 6. a missing document returns nothing, and says nothing about why
 7. the facts the doctrine used to carry are ACTUALLY IN the shipped
    knowledge (this is the pin that stops the cut from losing them)
"""
import importlib
import os
import sys
import tempfile

_DATA = tempfile.mkdtemp(prefix="proos_kn_")
os.environ["PROOS_DATA_DIR"] = _DATA
HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import knowledge as K                                # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


# 1 · the product's knowledge ships with the build
sh = K.shipped()
check("the product's own knowledge ships with the build", len(sh) >= 5, True)
check("  …every document has a path, a title and a body",
      all(d.get("path") and d.get("title") and d.get("body") for d in sh), True)
check("  …and is marked as the PRODUCT's layer, not the site's",
      sorted({d["layer"] for d in sh}), ["product"])

# 2 · a site note is written and read back
rec = K.write("Office Sonos plays a stream id",
              "The Office speaker's source_list is only Line-in and TV. "
              "Triple M 80s is a content id, not a source.", author="Dave")
check("a site note is written and keyed by a slug",
      rec["path"], "office_sonos_plays_a_stream_id")
importlib.reload(K)
os.environ["PROOS_DATA_DIR"] = _DATA
check("  …and survives a reload (it is on the box, not in memory)",
      [n["title"] for n in K.site()], ["Office Sonos plays a stream id"])

# 3 · search returns the DOCUMENT'S words
hits = K.search("source_list content id", pro=True)
check("search finds the site note by its words",
      hits[0]["path"], "office_sonos_plays_a_stream_id")
check("  …and the snippet is the document's own words",
      "Line-in" in hits[0]["snippet"], True)
hits2 = K.search("remote connectivity power", pro=True)
check("search finds the product's knowledge too",
      any(h["path"] == "signals" for h in hits2), True)
check("a search that matches nothing returns nothing, not a guess",
      K.search("xyzzy plugh", pro=True), [])

# 4 · the tier line
check("a homeowner is offered the product's knowledge",
      len(K.docs(pro=False)) >= 5, True)
check("  …but not the professional's site notes",
      [d for d in K.docs(pro=False) if d.get("layer") == "site"], [])
check("  …and cannot reach one by name either",
      K.read("office_sonos_plays_a_stream_id", pro=False), None)
check("an installer CAN read it",
      (K.read("office_sonos_plays_a_stream_id", pro=True) or {}).get("title"),
      "Office Sonos plays a stream id")

# 5 · the shipped layer is read-only on the box
try:
    K.write("Signals", "an impostor", path="signals")
    check("a note cannot overwrite the product's own knowledge", False)
except ValueError as e:
    check("a note cannot overwrite the product's own knowledge",
          "product's own knowledge" in str(e), True)
check("  …and the real document is untouched",
      "connectivity" in (K.read("signals", pro=True)
                         or {}).get("body", "").lower(), True)

# 6 · a missing document
check("a document that isn't there returns nothing",
      K.read("no_such_note", pro=True), None)

# 7 · THE PIN THAT PROTECTS THE CUT — the facts the doctrine carried are
# here now. If a later build deletes them from the prompt, they must
# still be findable, or the product has lost what it learned.
# Whitespace-normalised: these documents are wrapped for reading, so a
# phrase can fall across a line break. The FACT is what is pinned, not
# the typography. (First draft missed "friendly names" for exactly this.)
BODY = " ".join(" ".join(d["body"].lower().split()) for d in K.shipped())
for fact, words in (
        ("the remote is connectivity, not power",
         ("connectivity", "not power")),
        ("standby is a resting state, not a fault", ("standby",)),
        ("a missing entity is not a broken device", ("no such entity",)),
        ("silence must be earned — coverage, not a bare all-clear",
         ("silence must be earned", "confirmed")),
        ("a failure is as earned as a success; the verdict wins",
         ("as earned as a success", "verdict wins")),
        ("verify, don't relay a stale report", ("verify, don't relay",)),
        ("read the record before diagnosing", ("health incidents",)),
        ("build it by hand: read, run, read back, fix, run again",
         ("read the devices back", "run it again", "is not tested")),
        ("speak the home's words, never ids", ("friendly names",)),
        ("confirm and consent are one exchange", ("one exchange",)),
        ("a decline sticks", ("decline",))):
    check("KNOWN: " + fact, all(w in BODY for w in words), True)

# 8 · ASSIST HOLDS IT — the store is worth nothing if it isn't in reach
from proos import assist as A                                    # noqa: E402


def runner(user):
    r = object.__new__(A.ToolRunner)
    r.user, r.ma, r.project = user, None, None
    r.actions, r.trace = [], []
    r.home_domains = lambda: set()
    r._mcp_list = lambda: []
    r._audit = lambda *a, **k: None
    return r


DEV = {"id": "o", "name": "Dev", "is_owner": True, "is_admin": True}
HOME = {"id": "h"}
def _offered(u):
    r = runner(u)
    # RE-PINNED WITH CAUSE, REGISTER 489. The tool list is handed over in TWO
    # TIERS now: the everyday surface always, the specialist sets (including
    # the platform mirror, the biggest block of all) one ask away via
    # more_tools. THE TIER RULES THIS BENCH EXISTS FOR ARE UNTOUCHED -- a tier
    # gate is about PERMISSION and deferring is about SPEED -- so every set is
    # opened before the question is asked, which is exactly the state the model
    # is in the moment it asks for them. That the sets are NOT carried up front
    # is pinned on its own, in assist_tools_two_tiers_bench.
    if hasattr(A, "_TOOL_GROUPS"):
        r.opened_tools = set(A._TOOL_GROUPS)
    return [t["name"] for t in A._active_tools(r)]


dev_tools = _offered(DEV)
home_tools = _offered(HOME)
check("Assist is offered the store",
      sorted(t for t in dev_tools if t.startswith("knowledge")),
      ["knowledge_read", "knowledge_search", "knowledge_write"])
check("a homeowner may READ what the product knows, not write the "
      "installer's record",
      sorted(t for t in home_tools if t.startswith("knowledge")),
      ["knowledge_read", "knowledge_search"])

out = runner(DEV).run("knowledge_search", {"query": "remote connectivity power"})
check("a search through Assist answers from the product's knowledge",
      (out.get("hits") or [{}])[0].get("path"), "signals")
out = runner(DEV).run("knowledge_read", {"path": "signals"})
check("  …and the document reads back whole",
      "media_player" in (out.get("body") or ""), True)
out = runner(HOME).run("knowledge_read",
                       {"path": "office_sonos_plays_a_stream_id"})
check("a homeowner asking for a site note is refused, not served",
      "error" in out, True)

# A note written through Assist is AUDITED like any other act
rw = runner(DEV)
seen = []
rw._audit = lambda *a, **k: seen.append(a[0] if a else None)
out = rw.run("knowledge_write", {"title": "Lounge amp needs 6s",
                                 "body": "Read 18 Aug: the Marantz reports "
                                         "its input ~6s after power on."})
check("a note written through Assist lands and is audited",
      (out.get("ok"), seen), (True, ["knowledge_write"]))

# 9 · the doctrine POINTS at the store — a tool nobody is told about is
# a tool nobody uses
doc = A._system_doctrine(DEV, "Home")
check("the doctrine sends the model to the store before it concludes",
      ("knowledge_search" in doc
       and "learned" in doc.lower()), True)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

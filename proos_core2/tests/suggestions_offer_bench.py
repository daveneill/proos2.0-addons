"""
Suggestions: offered, never done — run: python3 tests/suggestions_offer_bench.py

12 Sep 2026 (register 431), stage H2 of the memory plan. Dave: "I want it
to learn habits from all the logs etc and suggest automations and scenes."
The nightly habits file (register 430) now becomes OFFERS: a scene for a
room's recurring activity, an automation when that activity is usually
started from outside ProOS. The Dashboard shows one at a time with
Yes / Not now / Never; Pro shows them all with the evidence.

What this holds: the offer speaks the home's words (the verdict's label,
never a slug); "on" alone earns nothing; two keys for one thing collapse to
one offer; the automation needs the external share; Yes and Never hide an
offer for good, Not now for a week; Never lands in the person's declines —
the store the model reads — and a forget on the memory page brings the
offer back; the module never calls a service, never imports the engine;
Core serves the two routes and factory reset clears the store; a habit
earns an offer, never an act.
"""
import os
import sys
import time
import tempfile

_TMP = tempfile.mkdtemp()
os.environ["PROOS_DATA_DIR"] = _TMP
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import suggestions as sg, usage, habits                # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


DAY = 86400
NOW = time.time()


def _hab(activity, days, count, ext=0.0, label=None, pod="evening", dt="weekdays"):
    return {"activity": activity, "label": label, "count": count, "days": days,
            "part_of_day": pod, "day_type": dt, "external_share": ext,
            "last_seen": NOW - 3600, "habit": True, "source": None}


HAB = {"computed_ts": NOW, "min_days": 3, "rooms_seen": 3, "rooms_with_habits": 3,
       "rooms": {
           "family_room": {"habits": [
               _hab("watch_family_room_family_room_apple_tv", 6, 14, 0.6, "Apple TV"),
               _hab("watch_apple_tv", 4, 5, 0.0, "Apple TV"),
               _hab("on", 8, 30)], "observed_days": 9},
           "office": {"habits": [_hab("playing", 5, 20, 0.0, None, "early morning", "any day")],
                      "observed_days": 6},
           "study": {"habits": [_hab("on", 4, 4)], "observed_days": 4},
       }}
NAMES = {"family_room": "Family Room", "office": "Office"}

# ── derive ──────────────────────────────────────────────────────────────────
rows = sg.derive(HAB, NAMES)
kinds = [(r["room"], r["kind"]) for r in rows]
check("'on' alone earns no offer (study has none; family room's 'on' ignored)",
      not any(r["room"] == "study" for r in rows)
      and not any(r["activity"] == "on" for r in rows))
fr = [r for r in rows if r["room"] == "family_room"]
check("two keys for one thing collapse to ONE scene offer",
      sum(1 for r in fr if r["kind"] == "scene") == 1)
check("the stronger evidence wins the collapse (6 days, not 4)",
      next(r for r in fr if r["kind"] == "scene")["evidence"]["days"] == 6)
check("an automation is offered when the activity is usually started outside ProOS",
      any(r["kind"] == "automation" for r in fr))
check("no automation for the Office (never started externally)",
      not any(r["kind"] == "automation" for r in rows if r["room"] == "office"))
sc = next(r for r in fr if r["kind"] == "scene")
check("the offer speaks the home's words — the label, never the key",
      "Apple TV" in sc["text"] and "watch_" not in sc["text"] and "family_room" not in sc["text"])
check("the room is named as the home names it", "Family Room" in sc["text"])
check("the offer says when (day type + part of day)", "weekday evening" in sc["text"])
check("music with no label is called Music",
      any("Music" in r["text"] for r in rows if r["room"] == "office"))
check("every offer is a question, not a promise", all(r["text"].rstrip().endswith("?") for r in rows))
check("every offer carries the ask the app hands to Pro Assist",
      all(r["ask"].startswith("Yes") for r in rows))
check("the ask never tells Assist to run anything on its own",
      all(" run " not in r["ask"] and "turn on" not in r["ask"] for r in rows))
check("strongest first", [r["evidence"]["days"] for r in rows] == sorted(
      [r["evidence"]["days"] for r in rows], reverse=True))
check("evidence carries days, count, last_seen for Pro",
      all({"days", "count", "last_seen"} <= set(r["evidence"]) for r in rows))
check("ids are stable across calls", [r["id"] for r in sg.derive(HAB, NAMES)] == [r["id"] for r in rows])
check("a room with no name still reads as words", "Study" == sg._room_name("study", {}))

# ── a room that is somebody's takes no "the" (register 436) ─────────────────
HAB2 = {"rooms": {"ryan_s_room": {"habits": [_hab("playing", 4, 9, 0.6, None)], "observed_days": 5}}}
r2 = sg.derive(HAB2, {"ryan_s_room": "Ryan's Room"})
check("'Ryan's Room is used for Music…' — no 'The' before a possessive",
      any(r["text"].startswith("Ryan's Room is used for Music") for r in r2)
      and not any("The Ryan's" in r["text"] or "the Ryan's" in r["text"] for r in r2))
check("…and the automation reads 'Music in Ryan's Room'",
      any(r["kind"] == "automation" and r["text"].startswith("Music in Ryan's Room") for r in r2))
check("…and the ask says 'sets Ryan's Room up', never 'the Ryan's Room'",
      all("the Ryan's" not in r["ask"] for r in r2))
check("the scene name is untouched", any("‘Ryan's Room Music’" in r["text"] for r in r2))
check("an ordinary room keeps its 'the'", "The Office is used" in next(r["text"] for r in rows if r["room"] == "office")
      and "in the Family Room" in next(r["text"] for r in rows if r["kind"] == "automation"))
check("a curly apostrophe counts too", sg._the("Bec\u2019s Office") == "Bec\u2019s Office")

# ── the label rides through usage.patterns ──────────────────────────────────
evs = [{"ts": NOW - DAY * i, "type": "verdict",
        "data": {"to": "watch_x", "label": "Shield"}} for i in range(3)]
check("usage.patterns carries the verdict's label", usage.patterns(evs)[0].get("label") == "Shield")

# ── answers ─────────────────────────────────────────────────────────────────
open_ids = [r["id"] for r in sg.pending(HAB, NAMES)]
check("all offers pending before any answer", open_ids == [r["id"] for r in rows])
check("a bad answer is refused", "error" in sg.answer(sc["id"], "maybe"))
check("an empty id is refused", "error" in sg.answer("", "yes"))
sg.answer(sc["id"], "yes", by="Dave", text=sc["text"])
check("Yes hides the offer for good", sc["id"] not in [r["id"] for r in sg.pending(HAB, NAMES)])
auto = next(r for r in fr if r["kind"] == "automation")
sg.answer(auto["id"], "later", by="Dave", text=auto["text"])
check("Not now hides it for a week", auto["id"] not in [r["id"] for r in sg.pending(HAB, NAMES)])
check("…and it is back after the week",
      auto["id"] in [r["id"] for r in sg.pending(HAB, NAMES, now=NOW + 8 * DAY)])
off = next(r for r in rows if r["room"] == "office")
sg.answer(off["id"], "never", by="Bec", text=off["text"])
check("Never hides it for good", off["id"] not in [r["id"] for r in sg.pending(HAB, NAMES, now=NOW + 400 * DAY)])
ans = sg.answered(HAB, NAMES)
check("Pro's answered list carries who said what",
      {(a["id"], a["answer"], a["by"]) for a in ans}
      >= {(sc["id"], "yes", "Dave"), (off["id"], "never", "Bec")})
check("a decline by its words hides an offer too (the model's store)",
      auto["id"] not in [r["id"] for r in sg.pending(HAB, NAMES, declines=[auto["text"]],
                                                       now=NOW + 8 * DAY)])
check("a forget by its words brings the Never back", sg.forget_text(off["text"]) == 1
      and off["id"] in [r["id"] for r in sg.pending(HAB, NAMES)])
sg.clear()
check("clear removes the store", not os.path.exists(sg.STORE))
check("the store lives under the data dir", sg.STORE.startswith(_TMP))

# ── Never reaches the person's declines through assist ──────────────────────
from proos import assist                                          # noqa: E402
assist._MEM_PATH = os.path.join(_TMP, "assist_memory.json")
sg.answer(off["id"], "never", by="Bec", text=off["text"])
assist.memory_decline("u1", off["text"])
check("memory_decline lands in the same declines the model reads",
      off["text"] in assist.memory_view("u1").get("declines", []))
check("a second Never does not double the line",
      assist.memory_decline("u1", off["text"])["declines"].count(off["text"]) == 1)
assist.memory_forget("u1", fact=off["text"])
check("forget on the memory page strikes the decline AND the card's Never",
      off["text"] not in assist.memory_view("u1").get("declines", [])
      and off["id"] in [r["id"] for r in sg.pending(HAB, NAMES)])

# ── never acts ──────────────────────────────────────────────────────────────
HERE = os.path.dirname(__file__)
src = open(os.path.join(HERE, "..", "proos", "suggestions.py"), encoding="utf-8").read()
check("suggestions.py calls no service", "call_service" not in src and "_req(" not in src)
_imports = [l for l in src.splitlines() if l.startswith(("import ", "from "))]
check("suggestions.py imports no engine, journal or habit layer",
      not any(w in l for l in _imports for w in ("ctlbridge", "cmdstate", "journal", "usage", "habits")))
check("suggestions.py says the law", "never an act" in src)
srv = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
check("Core serves GET /assist/suggestions", '["assist", "suggestions"]' in srv)
check("Core serves POST /assist/suggestions/answer", '["assist", "suggestions", "answer"]' in srv)
check("Never on the route writes the person's declines", "memory_decline(" in srv)
check("the answer route builds nothing (no chat call inside it)",
      "_assist.chat(" not in srv.split('["assist", "suggestions", "answer"]')[1].split("if parts ==")[0])
check("factory reset clears the store", "_sugg_mod.clear()" in srv)
check("the habits file is what it reads", "_hb.load()" in srv)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

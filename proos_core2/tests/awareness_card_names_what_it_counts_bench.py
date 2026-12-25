"""THE AWARENESS CARD NAMES WHAT IT COUNTS — register 914 (17 Oct 2026).
Run: python3 tests/awareness_card_names_what_it_counts_bench.py

Dave, 05:34: "card advises 2 thing need attention but then you click on it and everything reads normal so misleading".
Read on the box: hero "3 Things Need Attention" (three open incidents) over 29 watched devices all normal. DRIVEN
through server._one_answer with the incident store stood in:
  1  the hero carries `things` — each open incident's own title, the same list the count is made of
  2  nothing open → `things` is empty (the calm card names nothing)
  3  an unreadable incident list → no `things` at all (nothing claimed), and the watcher's words stand
  4  a homeowner's hero names only what a homeowner is shown
"""
import importlib.util
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_awcard_")
_spec = importlib.util.spec_from_file_location("proserver_awcard", os.path.join(HERE, "..", "server.py"))
srv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(srv)

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


class HM:
    AUD_HOME = "home"

    def __init__(self, incs):
        self.incs = incs

    def incidents(self):
        if isinstance(self.incs, Exception):
            raise self.incs
        return self.incs

    def for_audience(self, incs, aud):
        return [i for i in incs if i.get("audience") == "home"]


CALM = {"items": [{"entity": "x"}], "hero": {"headline": "All Systems Normal", "tone": "calm",
                                             "sub": "29 devices watched · 15 confirmed two ways · 14 on state alone"}}
BOX = [{"title": "Network gear offline — US 24 PoE 250W", "audience": "installer"},
       {"title": "Phone Alerts Aren't Getting Through", "audience": "installer"},
       {"title": "Sweep — Alerts to phones", "audience": "home"}]

srv._healthmon_mod = HM(BOX)
h = srv._one_answer(CALM)["hero"]
check("1 · the hero names each open thing, by its own title", h.get("things"), [b["title"] for b in BOX])
check("1 · …and the count is the same list", (h["headline"], len(h["things"])), ("3 Things Need Attention", 3))
srv._healthmon_mod = HM([])
h = srv._one_answer(CALM)["hero"]
check("2 · nothing open: things is empty and the calm stands", (h.get("things"), h["headline"]), ([], "All Systems Normal"))
srv._healthmon_mod = HM(RuntimeError("store unreadable"))
h = srv._one_answer(CALM)["hero"]
check("3 · an unreadable incident list claims nothing", ("things" in h, h["headline"]), (False, "All Systems Normal"))
srv._healthmon_mod = HM(BOX)
h = srv._one_answer(CALM, home_only=True)["hero"]
check("4 · a homeowner's hero names only what a homeowner is shown", h.get("things"), ["Sweep — Alerts to phones"])

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

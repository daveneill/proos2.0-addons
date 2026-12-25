"""STAGE 7 — ASSIST ARRANGES A PAGE ON THE SCREEN THAT ASKED (register 1388).
Run: python3 tests/assist_arranges_this_screens_page_bench.py

A homeowner's layout lives on each screen, so Core never writes it: page_widget RECORDS the act (op, widget, room) in
the turn's actions for the asking screen to apply. DRIVEN: the real tool on a ToolRunner — a known widget is recorded
as an act for the screen; an unknown widget or op is refused with the reason and nothing is recorded. SOURCE: the tool
is offered (schema, its group, kept for platform-first logins), and the dashboard applies it from the reply.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_pagewidget_")

from proos import assist as A  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


class Box:
    def entity_registry(self):
        return []


r = A.ToolRunner(Box(), None, None, {"id": "u", "is_owner": True})
out = r.t_page_widget({"op": "add", "widget": "lights", "area_id": "kitchen"})
check("1 · add lights to the Kitchen page: ok, done on this screen", (out.get("ok"), out.get("done_on")), (True, "this screen"))
rec = [a for a in r.actions if a.get("tool") == "page_widget"]
check("  …recorded for the screen: op, widget, room, an act", (len(rec), rec[0].get("op"), rec[0].get("widget"), rec[0].get("area_id"), rec[0].get("screen"), rec[0].get("kind")),
      (1, "add", "lights", "kitchen", True, "act"))
n = len(r.actions)
bad = r.t_page_widget({"op": "add", "widget": "rocket"})
check("2 · an unknown widget is refused with the list", "no widget called rocket" in (bad.get("error") or ""), True)
bad2 = r.t_page_widget({"op": "paint", "widget": "lights"})
check("  …an unknown op is refused", bool(bad2.get("error")), True)
check("  …and nothing was recorded for either", len(r.actions), n)
src = open(os.path.join(HERE, "..", "proos", "assist.py"), encoding="utf-8").read()
check("3 · SOURCE · the tool is offered (its schema) in its own group",
      ('"name": "page_widget"' in src) and ('"tools": {"page_widget"}' in src), True)
keep = src[src.index("_PLATFORM_FIRST_KEEP = {"):src.index("}", src.index("_PLATFORM_FIRST_KEEP = {"))]
check("  …and NOT in the platform-first set — that set is Dave's ruling (1267/1273/1279); it waits for his yes", "page_widget" in keep, False)
dash = open(os.path.join(HERE, "..", "apps", "dashboard.html"), encoding="utf-8").read()
check("  …the dashboard applies it from the reply, on the asking screen's page",
      ("_nxScreenOps(d)" in dash) and ("a.tool==='page_widget'&&a.screen" in dash) and ("addWidget(a.widget)" in dash), True)
print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

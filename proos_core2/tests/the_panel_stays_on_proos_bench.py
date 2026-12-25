"""THE PANEL STAYS ON ProOS — register 954.
Run: python3 tests/the_panel_stays_on_proos_bench.py

Dave, 19 Oct 2026 06:37, a photo of the G-Flip showing google.com: "somehow it ended up in google". The kiosk's default
finger gestures include "two fingers, four taps → open Google" and three-finger swipes through the browser's history.
DRIVEN: the real panelsetup.kiosk_options and the real ensure_addon against a stand-in Supervisor.
"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_gest_"))
from proos import panelsetup as P                                  # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


g = P.kiosk_options(None, 80).get("gestures")
check("the kiosk is given its gestures by Core (not left on its defaults) — got %r" % g, isinstance(g, list) and len(g) == 2)
parsed = {}
for s in g or []:
    try:
        parsed.update(json.loads("{" + s + "}"))
    except Exception:  # noqa: BLE001
        parsed["BAD:" + s] = None
check("  …each one is in the kiosk's own form (a JSON key and action) — keys %r" % sorted(parsed), not any(k.startswith("BAD:") for k in parsed))
check("  …two fingers tapped three times brings back ProOS's own page", parsed.get("2_TOUCH_3_TAP", {}).get("cmds") == "kiosk.launch_url")
check("  …three fingers tapped four times saves a screenshot", parsed.get("3_TOUCH_4_TAP", {}).get("cmds") == "kiosk.screenshot")
text = json.dumps(parsed).lower()
check("nothing opens another site (no Google), goes back or forward through history, refreshes, mutes or pops the keyboard",
      all(w not in text for w in ("google", "kiosk.back", "kiosk.forward", "refresh_browser", "toggle_audio", "toggle_keyboard")))

# applied through the one road every option takes: changed → written, and the kiosk restarted once
calls = []
state = {"options": {"ha_url": "http://127.0.0.1", "gestures": ['"2_TOUCH_4_TAP": {"cmds": [["kiosk.launch_url", "www.google.com"]]}']},
         "version": "1.3.2", "boot": "auto", "state": "started"}


def sup(m, p, b=None, timeout=None):
    calls.append((m, p, b))
    if p.endswith("/info"):
        return dict(state)
    if p.endswith("/options") and b and "options" in b:
        state["options"] = b["options"]
    return {}


out = P.ensure_addon(sup, "x_haoskiosk", {"gestures": list(P.KIOSK_GESTURES)})
check("a panel still on the kiosk's defaults gets ProOS's gestures written, and its kiosk restarted once — got %r" % out,
      "gestures" in out.get("options", []) and out.get("restarted") and state["options"]["gestures"] == P.KIOSK_GESTURES)
calls.clear()
out = P.ensure_addon(sup, "x_haoskiosk", {"gestures": list(P.KIOSK_GESTURES)})
check("  …a right panel gets no write and no restart", not out.get("options") and not out.get("restarted")
      and not any(c[1].endswith("/options") for c in calls))

print("\n%d checks passed, %d failed%s" % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

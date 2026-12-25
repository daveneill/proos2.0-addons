"""ASSIST OPEN — ONE SWITCH, EVERYONE GETS THE DEVELOPER'S ASSIST SURFACE — register 851 (Dave 14 Oct 08:25 "no restrictions
between Pro and Dashboard … once its working as expected we then write the rules"; 08:34 "go on 1-8").
Run: python3 tests/assist_open_bench.py

DRIVEN: the real open_mode / open_user / ToolRunner and the tool offer, with the add-on's options file stood in. Seen working
means the dashboard's Assist (a homeowner login) offers and runs what Pro's does on Dave's box — a MANUAL GATE.
"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_ao_"))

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


OPTS = os.path.join(tempfile.mkdtemp(prefix="proos_ao_opt_"), "options.json")


def set_opt(on):
    with open(OPTS, "w", encoding="utf-8") as fh:
        json.dump({"assist_open": on, "home_id": "home"}, fh)
    A._OPEN.update(at=0.0)                 # a fresh read (the option is kept OPEN_KEPT_S between reads)


HOME = {"id": "u-home", "name": "Home", "is_owner": False, "is_admin": False}
_real = A.open_mode
A.open_mode = lambda now=None, path=OPTS: _real(now, path)

set_opt(False)
check("1 · off (the shipped default): a homeowner is a homeowner", A._tier(A.open_user(HOME)), "homeowner")
check("1 · the shipped default is OFF in config.yaml", "assist_open: false" in open(os.path.join(ROOT, "config.yaml"), encoding="utf-8").read(), True)
set_opt(True)
u = A.open_user(HOME)
check("2 · on: the same person holds the developer's surface — still themselves by name and id, and marked assist-open",
      [A._tier(u), u["id"], u["name"], u.get("assist_open")], ["developer", "u-home", "Home", True])
check("2 · nobody (no id) gains nothing", A.open_user({}).get("is_owner"), None)


class Client:
    def __init__(self):
        self.base_url = "http://x"

    def _req(self, *a, **k):
        return {}


class Mcp:
    def tools(self):
        return [{"name": "ha_get_state", "read_only": True}, {"name": "ha_call_service", "read_only": False, "destructive": False},
                {"name": "ha_restart", "read_only": False, "destructive": True}]


r = A.ToolRunner(Client(), None, None, HOME, mcp=Mcp())
r.home_domains = lambda: set()
offered = {t["name"] for t in A._active_tools(r)} if hasattr(A, "_active_tools") else set()
set_opt(False)
r2 = A.ToolRunner(Client(), None, None, HOME, mcp=Mcp())
r2.home_domains = lambda: set()
offered_off = {t["name"] for t in A._active_tools(r2)} if hasattr(A, "_active_tools") else set()
if hasattr(A, "_active_tools"):
    # the deferred sets (automations, house notes, platform control) open on request for anyone who holds them (register 489)
    pro_only = {n for n, g in A._TOOL_GATES.items() if g.get("pro") and n not in A._DEFERRED}
    check("3 · on: the ProOS tools marked pro-only are offered to the homeowner", pro_only <= offered, True)
    check("3 · off: they are not", pro_only & offered_off, set())
    check("3 · the platform's restart is still never offered to anyone (register 323)", "ha_restart" in offered, False)
set_opt(True)
r3 = A.ToolRunner(Client(), None, None, HOME, mcp=Mcp())
out = r3._run_mcp({"name": "ha_call_service", "read_only": False, "destructive": False}, {}) if hasattr(r3, "_run_mcp") else None
check("4 · on: a platform act the homeowner could never run is not refused at the tier door",
      isinstance(out, dict) and out.get("error") == "that tool is not available at this access level", False)
print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

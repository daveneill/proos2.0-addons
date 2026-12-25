"""THE RISKY DIRECTION HAS ONE DOOR, AND THE DOOR ASKS — Dave's consent
ruling on locks and alarms, driven end to end.
Run: python3 tests/guarded_acts_bench.py

23 Aug 2026, register 266. Dave challenged the old "never" hold: "I don't
see why anyone can't arm/disarm or control a lock — if you are logged in
then it's secure." Shown why a login proves WHO but not that a model's
guess matches INTENT (voice in earshot of a signed-in panel; words
arriving inside served data; a misread request; a disarm that would
bypass the panel's own code), he ruled the middle path, his own consent
law: **anyone logged in may unlock or disarm, but the tool refuses to
run without the user's explicit yes in that conversation — and disarm
passes the PANEL'S OWN code through, so the panel's credential keeps its
job.** Lock and arm (the safe direction) stay open as before. And the
TECH tier is granted the platform's acts (installer unchanged) — with
the guarded classes refused at the mirror too, so the grant and the
guard ship together: the risky direction has exactly ONE door, ProOS's
own, and that door carries consent as a parameter, never a sentence in
a prompt.

DRIVEN — the real tools and the real mirror dispatch:
 1. unlock WITHOUT confirmed -> asks, and NOTHING fires — every tier,
    the Developer included
 2. unlock WITH confirmed -> fires, every tier — the homeowner "never"
    is gone at Dave's word
 3. lock (safe direction) never asks
 4. disarm WITHOUT confirmed -> asks, nothing fires
 5. disarm WITH confirmed -> fires alarm_disarm; a given code rides
    VERBATIM; no code given -> none invented (the panel decides)
 6. arm home/away never asks, never disarms by accident
 7. the MIRROR refuses the risky services for everyone — both arg
    shapes (domain+service and dotted service) and the bulk tool — and
    names the guarded door; the safe direction passes
 8. the TECH tier is offered the platform's ACTS; the installer stays
    reads/non-destructive; both hold the guarded doors
"""
import os
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import assist                                        # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


class Client:
    def __init__(self):
        self.reqs = []

    def _req(self, method, path, body):
        self.reqs.append((method, path, body))
        return {}


class Mcp:
    def __init__(self):
        self.calls = []

    def call(self, name, args):
        self.calls.append((name, args))
        return {"ok": True}

    def tools(self):
        return list(WHOLE)


WHOLE = [
    {"name": "ha_search", "description": "find", "input_schema": {},
     "read_only": True, "destructive": False},
    {"name": "ha_call_service", "description": "act", "input_schema": {},
     "read_only": False, "destructive": True},
    {"name": "ha_bulk_control", "description": "act", "input_schema": {},
     "read_only": False, "destructive": True},
]

DEV = {"id": "o", "is_owner": True, "is_admin": True}
TECH = {"id": "t", "tech": True, "is_admin": True}
INSTALLER = {"id": "i", "is_admin": True}
HOME = {"id": "h"}


def runner(user):
    r = object.__new__(assist.ToolRunner)
    r.user = user
    r.client = Client()
    r.mcp = Mcp()
    r._mcp_cache = None
    r.ma = None
    r.actions, r.trace = [], []
    r.project = None
    r.home_domains = lambda: {"lock", "alarm_control_panel", "light"}
    return r


# ── 1-2 · unlock asks first, then fires — every tier ───────────────────────
for who, u in (("a homeowner", HOME), ("the Developer", DEV)):
    r = runner(u)
    out = r.t_lock_control({"entity_id": "lock.front", "action": "unlock"})
    check("unlock without confirmed ASKS (%s)" % who,
          bool(out.get("needs_confirmation")) and r.client.reqs == [])
    # 5 Oct 2026: the yes is now PROVEN by Core (the previous turn asked, this one is a
    # yes) — consent_ok is that proof; the flag alone is refused (security_rulings_bench).
    r.consent_ok = True
    out = r.t_lock_control({"entity_id": "lock.front", "action": "unlock",
                            "confirmed": True})
    check("  ...and WITH confirmed it fires (%s)" % who,
          out.get("ok") is True and r.client.reqs[-1][1].endswith("/lock/unlock"))

# ── 3 · the safe direction never asks ──────────────────────────────────────
r = runner(HOME)
out = r.t_lock_control({"entity_id": "lock.front", "action": "lock"})
check("locking never asks", out.get("ok") is True
      and "needs_confirmation" not in out)

# ── 4-5 · disarm asks, then the panel's own code rides verbatim ────────────
r = runner(HOME)
out = r.t_security_arm({"entity_id": "alarm_control_panel.h",
                        "mode": "disarm"})
check("disarm without confirmed ASKS, nothing fires",
      bool(out.get("needs_confirmation")) and r.client.reqs == [])
r.consent_ok = True    # the proven yes (5 Oct 2026)
out = r.t_security_arm({"entity_id": "alarm_control_panel.h",
                        "mode": "disarm", "confirmed": True,
                        "code": "4321"})
check("disarm with confirmed fires alarm_disarm",
      r.client.reqs and r.client.reqs[-1][1].endswith("/alarm_disarm"))
check("  ...and the panel's code rides VERBATIM — the panel's credential "
      "keeps its job", r.client.reqs[-1][2].get("code"), "4321")
r = runner(HOME)
r.consent_ok = True    # the proven yes (5 Oct 2026)
r.t_security_arm({"entity_id": "alarm_control_panel.h", "mode": "disarm",
                  "confirmed": True})
check("no code given -> none invented (the panel decides)",
      "code" not in (r.client.reqs[-1][2] or {}))

# ── 6 · arming never asks and never disarms ────────────────────────────────
r = runner(HOME)
out = r.t_security_arm({"entity_id": "alarm_control_panel.h", "mode": "home"})
check("arming never asks", out.get("ok") is True
      and r.client.reqs[-1][1].endswith("/alarm_arm_home"))

# ── 7 · the mirror refuses the risky direction, both shapes ────────────────
CALL = {"name": "ha_call_service", "read_only": False, "destructive": True}
r = runner(TECH)
out = r._run_mcp(CALL, {"domain": "lock", "service": "unlock",
                        "entity_id": "lock.front"})
check("mirror lock.unlock (domain+service) is refused and names the "
      "guarded door",
      "lock_control" in (out.get("error") or "") and r.mcp.calls == [])
out = r._run_mcp(CALL, {"service": "lock.unlock", "entity_id": "lock.front"})
check("  ...the dotted shape too", "lock_control" in (out.get("error") or "")
      and r.mcp.calls == [])
out = r._run_mcp(CALL, {"domain": "alarm_control_panel",
                        "service": "alarm_disarm",
                        "entity_id": "alarm_control_panel.h"})
check("  ...and alarm_disarm", "security_arm" in (out.get("error") or "")
      and r.mcp.calls == [])
BULK = {"name": "ha_bulk_control", "read_only": False, "destructive": True}
out = r._run_mcp(BULK, {"operations": [{"service": "lock.unlock",
                                        "entity_id": "lock.front"}]})
check("  ...and the bulk tool cannot smuggle one",
      bool(out.get("error")) and r.mcp.calls == [])
out = r._run_mcp(CALL, {"domain": "alarm_control_panel",
                        "service": "alarm_arm_home",
                        "entity_id": "alarm_control_panel.h"})
check("the safe direction passes the mirror for a tech",
      out.get("ok") is True and len(r.mcp.calls) == 1)
r = runner(DEV)
out = r._run_mcp(CALL, {"domain": "lock", "service": "unlock",
                        "entity_id": "lock.front"})
check("the Developer is refused at the mirror too — one door for everyone",
      "lock_control" in (out.get("error") or ""))

# ── 8 · the tier grant: tech acts, installer unchanged ─────────────────────
def offered(user):
    r = runner(user)
    # RE-PINNED WITH CAUSE, REGISTER 489. The tool list is handed over in TWO
    # TIERS now: the everyday surface always, the specialist sets (including
    # the platform mirror, the biggest block of all) one ask away via
    # more_tools. THE TIER RULES THIS BENCH EXISTS FOR ARE UNTOUCHED -- a tier
    # gate is about PERMISSION and deferring is about SPEED -- so every set is
    # opened before the question is asked, which is exactly the state the model
    # is in the moment it asks for them. That the sets are NOT carried up front
    # is pinned on its own, in assist_tools_two_tiers_bench.
    if hasattr(assist, "_TOOL_GROUPS"):
        r.opened_tools = set(assist._TOOL_GROUPS)
    return [t["name"] for t in assist._active_tools(r)]


t_off = offered(TECH)
check("the TECH tier is offered the platform's acts",
      "ha_call_service" in t_off)
i_off = offered(INSTALLER)
check("  ...the installer is NOT (reads/non-destructive only, unchanged)",
      "ha_call_service" not in i_off and "ha_search" in i_off)
check("the guarded doors are in EVERY hand — tech, installer, Developer",
      all("lock_control" in o and "security_arm" in o
          for o in (t_off, i_off, offered(DEV), offered(HOME))))

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

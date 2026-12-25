"""NO GUESSES — a missing entity is missing, an id is never invented, an input
matches exactly, a wait ends when the platform says so, a revoked login is
heard.
Run: python3 tests/no_guesses_bench.py

13 Sep 2026, register 447 (Build E of the mirror programme, third slice).
Dave: "confirm, don't assume". The audit's remaining Part 4 rows: a MISSING
entity was served as "unavailable" and most readers treated it as a dead
device; the generator fell back to guessing remote.<same id> — the guess its
own docstring blames for the "Shield won't sleep" bug; the display's input
matched a route by substring either way ("HDMI 1" matched "HDMI 10"); the
launcher and shortcuts slept a fixed time instead of polling the platform;
a revoked login kept its tier for up to fifteen minutes.

RULES DRIVEN (the real modules, the platform faked):
 1. healthmon: a committed id the platform does not have opens
    committed_missing (a plan fault, recommit) — never committed_unavailable
 2. monitor: the same id is "not on the platform" (entity_missing), never
    "offline"; a device that IS unavailable is still offline
 3. generator._paired_remote answers "" when the platform shows no remote —
    never remote.<same id>; the wake falls to media_player only and the
    sleep step is the media_player's; a device WITH a remote keeps it
 4. route_matches: exact after normalisation; a longer display label may
    contain the route ("HDMI 1 - Apple TV") but HDMI 1 never matches HDMI 10
    or 11, and the display's word is never a substring of ours
 5. the launcher's and a shortcut's power wait is a bounded poll on the
    display (readback.confirm with the plan's wait), not time.sleep
 6. auth: the cache follows the platform's user generation — a user_removed
    / user_updated event drops every cached verdict and the next request
    re-verifies; with no stream, or the events unavailable, the clock stands
 7. ma.pairing_admin names the engine's users when the pairing name is absent
"""
from __future__ import annotations

import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
os.environ.setdefault("PROOS_DATA_DIR", "/tmp/proos_ng_bench")

PASS = 0
FAIL = []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  %s  wanted %r got %r" % (name, want, got))


def bare(src):
    return "\n".join(l for l in src.splitlines() if not l.lstrip().startswith("#"))


def read(*p):
    return open(os.path.join(ROOT, *p), encoding="utf-8").read()


def row(state, missing=False, **attrs):
    return {"state": state, "attributes": attrs, "last_changed": None, "missing": missing}


# 1 · healthmon (source pins + the predicate)
HM = bare(read("proos", "healthmon.py"))
i = HM.index('"kind": "committed_missing"')
check("healthmon opens committed_missing for an id the platform does not have — a plan fault",
      'row.get("missing")' in HM and "committed_missing" in HM
      and "the platform has" in HM[i:i + 600] and '"recommit"' in HM[i:i + 900])
# RE-PINNED 2 Oct 2026 (register 649): the room loop now sits inside a per-room try (one
# room that cannot be read no longer aborts the scan), so the branch is four spaces deeper.
# Same rule, same order; only the indentation in the pin changed.
check("  …and that branch `continue`s before committed_unavailable can open", "continue\n                bad = _dead_state(st)" in HM)

# 2 · monitor
from proos import monitor  # noqa: E402

MON = bare(read("proos", "monitor.py"))
check("monitor names entity_missing 'not on the platform' before the offline branch",
      'rec.get("missing")' in MON and 'kind="entity_missing"' in MON
      and MON.index('kind="entity_missing"') < MON.index('kind="device_fault"'))
check("  …with the professional sent to the record, not the rack",
      "Re-commission the room" in MON[MON.index('kind="entity_missing"'):MON.index('kind="entity_missing"') + 800])

# 3 · generator
from proos import generator  # noqa: E402


class Tpl:
    def __init__(self, remotes):
        self.remotes = remotes

    def render_template(self, t):
        import json
        for eid, r in self.remotes.items():
            if json.dumps(eid) in t:
                return json.dumps(r)
        return "[]"


check("_paired_remote: the platform's remote when it has one",
      generator._paired_remote(Tpl({"media_player.shield_2": ["remote.shield"]}), "media_player.shield_2"), "remote.shield")
check("  …and NOTHING when it has none — never remote.<same id>",
      generator._paired_remote(Tpl({}), "media_player.shield_2"), "")
GEN = bare(read("proos", "generator.py"))
check("  …no caller writes a remote step against an empty id",
      'return "remote." + mp_entity' not in GEN
      and GEN.count("_rem = _paired_remote(client,") == 2 and "if _rem:" in GEN
      and 'if profile["method"] == "remote_reconnect" and remote_eid:' in GEN)

# 4 · exact input match
from proos.ctlbridge import route_matches  # noqa: E402


def act(**route):
    return types.SimpleNamespace(route=route)


check("HDMI 1 matches HDMI 1, HDMI1 and 'HDMI 1 - Apple TV'",
      (route_matches(act(display_input="HDMI 1"), "HDMI 1"),
       route_matches(act(display_input="HDMI 1"), "HDMI1"),
       route_matches(act(hdmi_code="KEY_HDMI1"), "HDMI 1 - Apple TV"),
       route_matches(act(c4_source="Apple TV"), "Apple TV (HDMI 2)")), (True, True, True, True))
check("  …and never HDMI 10, HDMI 11, or 2HDMI1",
      (route_matches(act(display_input="HDMI 1"), "HDMI 10"),
       route_matches(act(hdmi_code="KEY_HDMI1"), "HDMI 11"),
       route_matches(act(display_input="HDMI 1"), "2HDMI1")), (False, False, False))
check("  …the display's word is never a substring of ours",
      route_matches(act(display_input="HDMI 1 - Apple TV"), "HDMI 1"), False)
check("  …nothing matches nothing", (route_matches(act(), "HDMI 1"), route_matches(act(display_input="HDMI 1"), "")), (False, False))

# 5 · bounded polls, not sleeps
AP, SC = bare(read("proos", "appctl.py")), bare(read("proos", "shortcuts.py"))
check("the launcher's power wait is a bounded poll on the display, not a sleep",
      "_rb.confirm(client, disp," in AP and "wait=_wait" in AP and "_t.sleep(_wait)" not in AP)
# Re-pinned 17 Oct (register 920): a shortcut that fires the room's Watch activity now waits for the ACTIVITY to finish
# (a bounded poll on the script's own state) instead of on the display — the display poll alone let the launch switch
# the input of a TV still booting (on, off, on). Still a bounded poll, never a sleep; the display poll stays for a room
# with no activity.
check("  …a shortcut's the same", "_rb.confirm(client, disp," in SC
      and '_rb.confirm(client, act["entity_id"],' in SC and "wait=ACTIVITY_DONE_WAIT_S" in SC
      and "time.sleep(wait)" not in SC)

# 6 · auth follows the platform's user events
from proos import auth  # noqa: E402


class Stream:
    def __init__(self, gen=1, watched=True):
        self.gen, self.watched = gen, watched

    def user_generation(self):
        return self.gen

    def user_watched(self):
        return self.watched


calls = []


def ws(base, token, cmd):
    calls.append(token)
    return {"id": "u1", "name": "Dave", "is_owner": True, "is_admin": True}


import proos.ha_ws as _hw  # noqa: E402
_hw.ws_command = ws
auth._CACHE.clear(); auth._SEEN_USER_GEN = None
st = Stream()
auth.watch(st)
auth.verify("tok")
auth.verify("tok")
check("a verified token is served from the cache while the platform says nothing", len(calls), 1)
st.gen += 1                                         # the platform: a user removed/updated
auth.verify("tok")
check("  …a user_removed / user_updated from the platform drops the cache: the next request re-verifies", len(calls), 2)
auth.verify("tok")
check("  …and only once per event", len(calls), 2)
st.watched = False; st.gen += 5
auth.verify("tok")
check("  …with the events unavailable the cache clock stands (nothing dropped on a stale number)", len(calls), 2)
auth.watch(None); auth.verify("tok")
check("  …and with no stream at all, the same", len(calls), 2)
HS = bare(read("proos", "ha_stream.py"))
check("the stream subscribes to user_removed and user_updated on the same connection, and a refusal is not fatal",
      '(6, "user_removed"), (7, "user_updated")' in HS and 'm.get("id") in (6, 7) and not m.get("success", True)' in HS
      and "self._user_watch = False" in HS and 'in ("user_removed", "user_updated")' in HS)
SRV = bare(read("server.py"))
check("  …and server.py points auth at the live stream", "auth.watch(_ha_stream)" in SRV)

# 7 · the pairing check names the engine's users
from proos.ma import MaCommissioner  # noqa: E402


class _C:
    def __init__(self, mc):
        self.mc = mc

    def __enter__(self):
        return self

    def __exit__(self, *a):
        pass

    def command(self, command, **args):
        return [{"user_id": "1", "username": "proos", "role": "admin"},
                {"user_id": "2", "username": "hass", "role": "user"}]


mc = MaCommissioner(lambda: ("h", 8094, "t"))
mc._client = lambda: _C(mc)
r = mc.pairing_admin()
check("with no user named homeassistant_system the answer says the link has admin and names the users",
      (r["state"], r["users"]), ("link_admin_no_pairing_user",
                                 [{"username": "proos", "role": "admin"}, {"username": "hass", "role": "user"}]))
check("  …server prints them", "engine users:" in SRV and "link_admin_no_pairing_user" in SRV)

print("\n%d checks passed, %d failed%s" % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

"""
Command-failure channel bench — run: python3 tests/command_failed_bench.py

Dave, 9 Aug 2026, after the 4-day invisible "Admin access required" that
killed every music play: "needs to monitor all our integrations — if they
stop working, identify and fix themselves."

RULES PINNED (behavioural, against healthmon.note_command_failure):
 1. A reported refusal opens an incident IMMEDIATELY (no debounce — the
    dashboard already showed the user an honest failure; Pro must agree).
 2. AUTH-class errors: incident is CRITICAL, says a reload cannot fix it,
    names the credential surface, offers NO reload action, and NEVER
    auto-heals (healing what cannot heal is noise).
 3. Other classes: warning first, reload action offered, and with auto_heal
    on the integration is reloaded ONCE under the shared cooldown.
 4. Incidents survive sweeps for CMD_TTL past the last refusal, then age out.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_cmd_"))
from proos import healthmon as hm                                # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


class _T:
    now = 2_000_000.0
    @staticmethod
    def time():
        return _T.now


class _J:
    @staticmethod
    def emit(*a, **k):
        pass
    @staticmethod
    def broadcast(*a, **k):
        pass


class _Client:
    def __init__(self):
        self.calls = []

    def _req(self, method, path, body=None):
        self.calls.append((method, path, body))
        return {}


class _Sess:
    @staticmethod
    def heal_due(_s, _e, _n):
        return True
    @staticmethod
    def observe(*a, **k):
        pass
    @staticmethod
    def unstable(*a, **k):
        return False


hm.time = _T
hm.journal = _J
hm.STATE_PATH = os.path.join(tempfile.mkdtemp(prefix="proos_hmc_"), "st.json")
hm._sessmon = _Sess
hm.AUTO_HEAL = True
hm.CLIENT = _Client()


def cmd_open():
    return [i for i in hm.incidents() if i["kind"] == "command_failed"]


class _Proj:
    @staticmethod
    def load():
        return {}


# ── 2 · AUTH class: honest, critical, never healed ──────────────────────────
hm.note_command_failure("media_player.office", "media_player", "play_media",
                        "Admin access required", room="Office")
inc = cmd_open()
check("refusal opens an incident IMMEDIATELY", len(inc) == 1)
inc = inc[0]
check("  auth class is CRITICAL", inc["severity"] == "critical")
check("  says a reload cannot fix it and names the credential surface",
      "ACCESS failure" in inc["cause"]
      and "homeassistant_system user must be Admin" in inc["cause"])
check("  offers NO reload action", inc["actions"] == [])
check("  and NEVER auto-heals an auth failure", hm.CLIENT.calls == [])

# ── 3 · other classes: reload offered AND fired under guardrails ────────────
hm.note_command_failure("media_player.den", "media_player", "play_media",
                        "Connection timeout to host", room="Den")
inc2 = [i for i in cmd_open() if i["subject"] == "media_player.den"][0]
check("non-auth refusal opens as WARNING first", inc2["severity"] == "warning")
check("  offers the reload action",
      inc2["actions"] == [{"kind": "reload", "entity": "media_player.den",
                           "label": "Reload integration"}])
check("  auto-heal fired ONE cooled-down integration reload",
      hm.CLIENT.calls == [("POST",
                           "/api/services/homeassistant/reload_config_entry",
                           {"entity_id": "media_player.den"})])

# ── 4 · persistence: sweeps keep it open, TTL ages it out ───────────────────
hm.scan({}, _Proj, lambda r: None, {})
check("a sweep does NOT clear a live command failure", len(cmd_open()) == 2)
_T.now += hm.CMD_TTL + 60
hm.scan({}, _Proj, lambda r: None, {})
check("past CMD_TTL the sweep ages it out", cmd_open() == [])

# ── auth classifier coverage ────────────────────────────────────────────────
check("_auth_class catches the family",
      all(hm._auth_class(x) for x in
          ("Admin access required", "InsufficientPermissions", "401",
           "forbidden", "Unauthorized")) and not hm._auth_class("timeout"))

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

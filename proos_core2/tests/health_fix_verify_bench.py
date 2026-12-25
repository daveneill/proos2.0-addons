"""
Fix-Now verify + provider-auth class bench — run:
    python3 tests/health_fix_verify_bench.py

Register 126 (Dave, 13 Aug 2026): "these incidents at least log the issue but
then give a big blue Fix now button that gives you a message that says
reloading WATCH IT CLEAR and does absolutely nothing — and saying watch it
clear without confirmation is the exact opposite of what I keep saying: this
product is Confirm DON'T Assume."

TWO CONNECTED RULES PINNED, behaviourally (the functions are CALLED):

A · VERIFY, THEN REPORT. resolve_action's reload path may not end at the
    attempt. After the reload it re-reads the incident's OWN clear condition
    — the same predicate the sweep clears by — with t_verify's slow-domain
    patience (assist.py: up to 15s, re-checking every 2s), and reports what
    ACTUALLY happened: "Cleared — <what confirmed it>" or "Didn't clear —
    <the honest next step>". It clears the card only on observation, never
    on assumption, and no note may say "watch it clear" or any equivalent.

B · THE PROVIDER-AUTH CLASS. A play command that fails with the engine's
    "No playable item" refusal while the engine's own recent log carries a
    provider-tagged streaming-auth refusal is a PROVIDER fault, not a
    device/integration fault (register 125: librespot INVALID_CREDENTIALS —
    Spotify's streaming credential revoked server-side while its Web-API
    half still browsed). The incident names the provider layer, sends the
    installer to Music Services -> sign in again, and offers NO reload —
    a reload cannot resurrect a revoked credential (behaviour change,
    residual recorded in register 126). Information, not scenario: any
    provider is named from the engine's own log line, never hardcoded.
"""
import os
import re
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_hfv_"))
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


class _J:
    events = []

    @classmethod
    def emit(cls, room, etype, data=None):
        cls.events.append((room, etype, data or {}))

    @staticmethod
    def broadcast(*a, **k):
        pass


class _Client:
    """States are served per-entity; every read/write is recorded. A list of
    states plays back one per read so recovery-in-time can be staged."""

    def __init__(self, states=None):
        self.states = dict(states or {})
        self.calls = []

    def _req(self, method, path, body=None):
        self.calls.append((method, path, body))
        if method == "GET" and path.startswith("/api/states/"):
            eid = path.split("/api/states/", 1)[1]
            v = self.states.get(eid)
            if isinstance(v, list):
                st = v.pop(0) if len(v) > 1 else v[0]
            else:
                st = v
            if st is None:
                raise RuntimeError("HA GET %s -> HTTP 404" % path)
            return {"entity_id": eid, "state": st}
        return {}


hm.journal = _J
hm.STATE_PATH = os.path.join(tempfile.mkdtemp(prefix="proos_hfv_"), "st.json")
hm.AUTO_HEAL = False
hm.VERIFY_STEP = 0            # the bench must not sleep between re-reads


def _mkinc(kind, subject, actions=None, room="Office", slug="office"):
    cid = hm._iid(kind, slug, subject)
    hm._ensure(cid, {"kind": kind, "room": room, "slug": slug,
                     "severity": "critical", "title": "t", "cause": "c",
                     "subject": subject,
                     "actions": actions if actions is not None else
                     [{"kind": "reload", "entity": subject,
                       "label": "Reload integration"}]}, quiet=True)
    return cid


def _open_ids():
    return {i["id"] for i in hm.incidents()}


# ── A1 · a verified recovery reports "Cleared" and clears the card ─────────
hm.VERIFY_WAIT = 5
cid = _mkinc("committed_unavailable", "media_player.office")
c = _Client({"media_player.office": "idle"})
out = hm.resolve_action(c, cid)
check("reload verified: reports Cleared with what confirmed it",
      out.get("ok") is True and out.get("cleared") is True
      and str(out.get("note", "")).startswith("Cleared —")
      and "reporting again" in out.get("note", ""))
check("  the reload itself was actually sent",
      ("POST", "/api/services/homeassistant/reload_config_entry",
       {"entity_id": "media_player.office"}) in c.calls)
check("  the card clears on OBSERVATION (incident gone)",
      cid not in _open_ids())
check("  the repair journal event carries the verify verdict",
      any(e[1] == "repair" and e[2].get("action") == "reload"
          and e[2].get("verified") is True for e in _J.events))

# ── A2 · a dead device stays honest: "Didn't clear" + next step ────────────
hm.VERIFY_WAIT = 0            # no point waiting on a state pinned dead
cid2 = _mkinc("committed_unavailable", "media_player.den", slug="den")
c2 = _Client({"media_player.den": "unavailable"})
out2 = hm.resolve_action(c2, cid2)
check("unrecovered reload reports Didn't clear + the honest next step",
      out2.get("ok") is True and out2.get("cleared") is False
      and str(out2.get("note", "")).startswith("Didn't clear")
      and "check" in out2.get("note", "").lower())
check("  the card is NOT cleared on assumption", cid2 in _open_ids())
check("  no note ever says watch-it-clear or equivalent",
      not re.search(r"watch (it|the)", (str(out.get("note", ""))
                                        + str(out2.get("note", ""))), re.I))

# ── A3 · slow-domain patience: recovery DURING the wait still confirms ─────
hm.VERIFY_WAIT = 5
cid3 = _mkinc("committed_unavailable", "media_player.hall", slug="hall")
c3 = _Client({"media_player.hall": ["unavailable", "unavailable", "on"]})
out3 = hm.resolve_action(c3, cid3)
check("a slow integration gets t_verify's patience, then confirms",
      out3.get("cleared") is True and cid3 not in _open_ids())

# ── A4 · frozen_session verifies by ITS clear condition ────────────────────
# PIN REWRITTEN 16 Aug 2026 (Stage 3 build 3): "off" left frozen_session's
# dead set — an integration that answers "off" has a live session, so a
# reload that lands on "off" now verifies as CLEARED (the session works;
# whether the device should be on is not this card's claim). The not-cleared
# case is a link still DEAD after the reload; off_with_traffic keeps its own
# still-off predicate, both driven in frozen_offtraffic_bench.py.
hm.VERIFY_WAIT = 0
cid4 = _mkinc("frozen_session", "media_player.tv", slug="fam")
c4 = _Client({"media_player.tv": "unavailable"})
out4 = hm.resolve_action(c4, cid4)
check("frozen_session: a still-DEAD link has not cleared (its own predicate)",
      out4.get("cleared") is False and cid4 in _open_ids())
cid4b = _mkinc("frozen_session", "media_player.tv2", slug="fam")
c4b = _Client({"media_player.tv2": "playing"})
out4b = hm.resolve_action(c4b, cid4b)
check("frozen_session: a live session verifies and clears",
      out4b.get("cleared") is True and cid4b not in _open_ids())

# ── A5 · command_failed: TIME is the clear condition — no false confirm ────
cid5 = _mkinc("command_failed", "media_player.office2", slug="office")
c5 = _Client({})
out5 = hm.resolve_action(c5, cid5)
check("command_failed reload: honest — the proof is the command itself",
      out5.get("cleared") is False
      and "try the command again" in out5.get("note", "").lower())
check("  it does not pretend a state read could confirm it",
      not any(m == "GET" and p.startswith("/api/states/")
              for m, p, _b in c5.calls))

# ── A6 · link_unstable verifies by sessmon's OWN window ────────────────────
class _SessBad:
    WINDOW_S = 1800

    @staticmethod
    def unstable(_s, _e, _n):
        return True

    @staticmethod
    def heal_due(_s, _e, _n):
        return True


class _SessOk(_SessBad):
    @staticmethod
    def unstable(_s, _e, _n):
        return False


hm._sessmon = _SessBad
cid6 = _mkinc("link_unstable", "media_player.atv", slug="fam")
out6 = hm.resolve_action(_Client({"media_player.atv": "on"}), cid6)
check("link_unstable: still inside the drop window — Didn't clear, honestly",
      out6.get("cleared") is False and "window" in out6.get("note", ""))
hm._sessmon = _SessOk
cid6b = _mkinc("link_unstable", "media_player.atv2", slug="fam")
out6b = hm.resolve_action(_Client({"media_player.atv2": "on"}), cid6b)
check("link_unstable: sessmon's own test passing clears it",
      out6b.get("cleared") is True and cid6b not in _open_ids())

# ── A7 · ONE MECHANISM (source pin, honestly named): the sweep's predicates
#         ARE the verifier's predicates — _dead_state/_frozen_state shared. ─
_src = open(os.path.join(HERE, "..", "proos", "healthmon.py"),
            encoding="utf-8").read()
_scan_body = _src.split("def _scan(", 1)[-1].split("\ndef _ensure(", 1)[0]
check("SOURCE PIN: the sweep reads _dead_state (same test as the verifier)",
      "_dead_state(" in _scan_body)
check("SOURCE PIN: the sweep reads _frozen_state (same test as the verifier)",
      "_frozen_state(" in _scan_body)

# ═══ B · the provider-auth class ═══════════════════════════════════════════
_LOG_OK = "\n".join([
    "2026-08-13 08:48:40 INFO [music_assistant.Spotify] Successfully logged "
    "in to Spotify as Dave",
    "2026-08-13 08:52:26 ERROR [music_assistant.Spotify] [librespot] ERROR "
    "librespot_playback::player Unable to load audio item: Error { kind: "
    "FailedPrecondition, error: FaultyRequest(INVALID_CREDENTIALS) }",
    "2026-08-13 08:52:31 ERROR [music_assistant.player_queues] Skipping "
    "unplayable item RUFUS DU SOL - Sundream",
    "2026-08-13 08:52:31 ERROR [music_assistant.webserver] "
    "player_queues/play_media: No playable item found to start playback",
])
_ERR = ("MA 'player_queues/play_media' error: 2 No playable item found to "
        "start playback")


def _cmd_inc(subject):
    return [i for i in hm.incidents() if i.get("subject") == subject][0]


hm.AUTO_HEAL = True
hm.CLIENT = _Client({})
hm._sessmon = _SessOk           # heal_due not consulted unless heal attempted
hm.MUSIC_LOG = lambda: _LOG_OK

hm.note_command_failure("media_player.office3", "media_player", "play_media",
                        _ERR, room="Office")
inc = _cmd_inc("media_player.office3")
check("B1: engine no-playable + provider auth log = provider_auth class",
      inc["kind"] == "provider_auth")
check("  the incident names the provider layer, not the device",
      "Spotify" in inc["title"] and "browse but not play" in inc["cause"])
check("  its fix text sends the installer to the real fix",
      "Music Services" in inc["cause"] and "sign in" in inc["cause"])
check("  NO reload is offered — it cannot address the cause",
      inc["actions"] == [])
check("  and auto-heal never fires for this class", hm.CLIENT.calls == [])
check("  severity is critical (playback is fully dead)",
      inc["severity"] == "critical")

# B2 · generality: another provider is read from the log, never hardcoded
hm.MUSIC_LOG = lambda: _LOG_OK.replace("Spotify", "Tidal").replace(
    "INVALID_CREDENTIALS", "Unauthorized")
hm.note_command_failure("media_player.deck", "media_player", "play_media",
                        _ERR, room="Deck")
check("B2: any provider is named from the engine's own log (Tidal)",
      "Tidal" in _cmd_inc("media_player.deck")["title"])

# B3 · no auth evidence in the log -> the class does NOT fire (stays honest)
hm.MUSIC_LOG = lambda: ("2026-08-13 08:52:31 ERROR "
                        "[music_assistant.webserver] player_queues/"
                        "play_media: No playable item found")
hm.note_command_failure("media_player.patio", "media_player", "play_media",
                        _ERR, room="Patio")
inc3 = _cmd_inc("media_player.patio")
check("B3: no auth line in the log -> generic command_failed, reload kept",
      inc3["kind"] == "command_failed"
      and any(a.get("kind") == "reload" for a in inc3["actions"]))

# B4 · blind is not evidence: no engine log at all -> generic class
hm.MUSIC_LOG = None
hm.CLIENT.calls = []
hm.note_command_failure("media_player.gym", "media_player", "play_media",
                        _ERR, room="Gym")
check("B4: MUSIC_LOG unavailable -> generic class (never guess the provider)",
      _cmd_inc("media_player.gym")["kind"] == "command_failed")

# B5 · the engine's own lowercase modules are never read as providers
hm.MUSIC_LOG = lambda: ("2026-08-13 08:52:26 ERROR "
                        "[music_assistant.player_queues] credential check "
                        "failed for item")
hm.note_command_failure("media_player.bar", "media_player", "play_media",
                        _ERR, room="Bar")
check("B5: engine plumbing tags (lowercase) never name a provider",
      _cmd_inc("media_player.bar")["kind"] == "command_failed")

# B6 · stale evidence is not THIS failure's evidence
hm.MUSIC_LOG = lambda: "\n".join([
    "2026-08-12 09:00:00 ERROR [music_assistant.Spotify] "
    "FaultyRequest(INVALID_CREDENTIALS)",
    "2026-08-13 08:52:31 ERROR [music_assistant.webserver] newest line",
])
hm.note_command_failure("media_player.spa", "media_player", "play_media",
                        _ERR, room="Spa")
check("B6: an auth line a day older than the log's head does not classify",
      _cmd_inc("media_player.spa")["kind"] == "command_failed")

# B7 · a non-play error never enters the class, even with the log present
hm.MUSIC_LOG = lambda: _LOG_OK
hm.note_command_failure("light.office", "light", "turn_on",
                        "Connection timeout to host", room="Office")
check("B7: a failure without the engine's refusal stays command_failed",
      _cmd_inc("light.office")["kind"] == "command_failed")

# B8 · the card UPGRADES in place when the evidence lands (same incident id)
hm.MUSIC_LOG = None
hm.note_command_failure("media_player.attic", "media_player", "play_media",
                        _ERR, room="Attic")
# snapshot NOW: incidents() hands out the live dict, and _ensure upgrades
# it in place — which is exactly the behaviour under test.
_generic = dict(_cmd_inc("media_player.attic"))
hm.MUSIC_LOG = lambda: _LOG_OK
hm.note_command_failure("media_player.attic", "media_player", "play_media",
                        _ERR, room="Attic")
_upgraded = _cmd_inc("media_player.attic")
check("B8: the same card upgrades to provider_auth when evidence appears",
      _generic["id"] == _upgraded["id"]
      and _generic["kind"] == "command_failed"
      and _upgraded["kind"] == "provider_auth"
      and _upgraded["actions"] == [])

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

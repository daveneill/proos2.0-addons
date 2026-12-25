"""
Provider streaming-health bench — run:
    python3 tests/provider_health_bench.py

Dave, 13 Aug 2026 (register 127): "Just says reload sent and still nothing
even if I go into Music services there is no errors !!!! This is fucked that
you tell me it's an authorisation with spotify issue and I can get that
myself."

He is right twice over. Register 125 recorded the residual and it was
flagged-not-built: when a service's STREAMING half dies (Spotify librespot
INVALID_CREDENTIALS) while its Web-API half still browses, Music Assistant
reports no `last_error`, so Pro's Music Services row showed Spotify with no
warning at all — and the only place the fault could ever surface was a
Health card someone had to press play to earn. A diagnosis I deliver in chat
is not the product; the product must say it, where the installer looks.

LIVE EVIDENCE this build was written against (add-on b333b432_proos_music,
13 Aug 2026, read through the Supervisor log API):

  2026-08-13 08:48:40.845 INFO  [music_assistant.spotify] Successfully logged
      in to Spotify as Dave
  2026-08-13 11:05:54.048 WARNING [music_assistant.Spotify] [librespot]
      [...ERROR librespot_playback::player] Unable to load audio item:
      Error { kind: FailedPrecondition, error:
      FaultyRequest(INVALID_CREDENTIALS) }          (× 10, 11:04 and 11:05)

Note the two tags: the successful LOGIN is logged by the provider's lowercase
python module (`music_assistant.spotify`), the streaming refusal by the
branded provider logger (`music_assistant.Spotify`). Both facts are about the
same service, so the reader must match tags case-INSENSITIVELY — while still
NAMING a provider only from a Capitalised tag, so the engine's own plumbing
(`music_assistant.player_queues`) can never be mistaken for a service.

RULES PINNED, behaviourally (the functions are CALLED):

A · ONE DETECTOR, READ FROM THE ENGINE'S OWN WORDS. `provider_stream_faults`
    is the single evidence reader: every service the log says is refusing to
    stream, named from the log's own tag, never hardcoded, with the refusal's
    own clock time. The engine's LATEST word wins — a successful sign-in
    logged AFTER the refusal clears it; one logged before does not.

B · THE FAULT REACHES HEALTH WITHOUT ANYONE PRESSING PLAY. Check #9 opens the
    standing provider card straight from the sweep's log read. One card per
    service: when a play command has already opened a provider_auth card
    naming that service, THAT card is the answer (it carries the room the
    installer just used) and the standing card is not raised — two answers to
    one question is the defect this codebase names as the cause of most of
    its bugs.

C · THE COMMAND PATH IS UNCHANGED AND UNFORKED. `_provider_auth` still needs
    BOTH halves of evidence (the engine's "no playable item" refusal AND a
    CURRENT provider-tagged auth line) — and it now gets its evidence from
    the one detector above, not from a second copy of the same scan.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_ph_"))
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
    def __init__(self):
        self.calls = []

    def _req(self, method, path, body=None):
        self.calls.append((method, path, body))
        return {}


hm.journal = _J
hm.STATE_PATH = os.path.join(tempfile.mkdtemp(prefix="proos_ph_"), "st.json")
hm.AUTO_HEAL = True                # the class must refuse to heal even so
hm.CLIENT = _Client()
hm._open.clear()
hm._cmd_open.clear()

# The live lines, verbatim in shape — ANSI colour codes included, because the
# Supervisor's log API delivers them and the words on the card must not.
ESC = "\x1b"
LIVE = "\n".join([
    ESC + "[32m2026-08-13 08:48:40.845 INFO (MainThread) "
    "[music_assistant.spotify] Successfully logged in to Spotify as Dave"
    + ESC + "[0m",
    ESC + "[33m2026-08-13 11:04:27.373 WARNING (MainThread) "
    "[music_assistant.Spotify] [librespot] [2026-08-13T01:04:27Z ERROR "
    "librespot_playback::player] Unable to load audio item: Error { kind: "
    "FailedPrecondition, error: FaultyRequest(INVALID_CREDENTIALS) }"
    + ESC + "[0m",
    ESC + "[33m2026-08-13 11:05:54.048 WARNING (MainThread) "
    "[music_assistant.Spotify] [librespot] [2026-08-13T01:05:54Z ERROR "
    "librespot_playback::player] Unable to load audio item: Error { kind: "
    "FailedPrecondition, error: FaultyRequest(INVALID_CREDENTIALS) }"
    + ESC + "[0m",
    ESC + "[33m2026-08-13 11:05:54.054 WARNING (MainThread) "
    "[music_assistant.helpers.process] Process stdin feeder task ended with "
    "error: Librespot exited with code -15 for spotify://track:5LT4Fu"
    + ESC + "[0m",
])

# ═══ A · the one detector, on the live evidence ════════════════════════════
f = hm.provider_stream_faults(LIVE)
check("A1: the live log names Spotify's streaming half as refusing",
      list(f.keys()) == ["Spotify"])
check("  the NEWEST refusal is the one held (11:05, not 11:04)",
      "11:05:54" in (f.get("Spotify") or {}).get("line", ""))
check("  the evidence carries the engine's own clock, in words",
      (f.get("Spotify") or {}).get("at", "").startswith("11:05"))
check("  the evidence line reaches the surface WITHOUT terminal escape codes",
      ESC not in (f.get("Spotify") or {}).get("line", ""))
check("  a sign-in logged BEFORE the refusal does not clear it (08:48 < 11:05)",
      "Spotify" in f)

# A2 · any provider, read from the tag — never a Spotify scenario
f2 = hm.provider_stream_faults(LIVE.replace("Spotify", "Tidal")
                               .replace("spotify", "tidal")
                               .replace("INVALID_CREDENTIALS", "Unauthorized"))
check("A2: a second service is named the same way (Tidal), never hardcoded",
      list(f2.keys()) == ["Tidal"])

# A3 · the engine's own lowercase modules are never read as a service
check("A3: engine plumbing tags never name a service",
      hm.provider_stream_faults(
          "2026-08-13 11:05:54 WARNING [music_assistant.player_queues] "
          "credential check failed for item") == {})

# A4 · the engine's LATEST word wins — a later sign-in clears it, and the
#      lowercase login tag must be matched to the Capitalised refusal tag
#      (live shape: they differ in case for the same service).
check("A4: a successful sign-in logged AFTER the refusal clears the service",
      hm.provider_stream_faults(
          LIVE + "\n2026-08-13 11:20:01.100 INFO (MainThread) "
          "[music_assistant.spotify] Successfully logged in to Spotify as "
          "Dave") == {})

# A5 · blind is not evidence
check("A5: no log text means nothing is claimed",
      hm.provider_stream_faults("") == {}
      and hm.provider_stream_faults(None) == {})

# A6 · the words are ONE set, shared by every surface
w = hm.provider_fault_words("Spotify", "11:05 today")
check("A6: the words name the split fault in plain English",
      "browse but not play" in w["headline"]
      and "streaming sign-in" in w["headline"])
check("  the evidence sentence carries the refusal's own time",
      "11:05 today" in w["note"])
check("  the next step names Configure AND the remove-and-add fallback",
      "Configure" in w["fix"] and "sign in" in w["fix"]
      and "Remove Spotify" in w["fix"])
check("  the row's next step assumes the reader is ALREADY on the row",
      "Configure" in w["fix_here"] and "Music Services" not in w["fix_here"])
check("  and it is honest that Configure shows the ENGINE's own form",
      "setup form" in w["fix"] and "setup form" in w["fix_here"])

# ═══ B · Health without waiting for a play ═════════════════════════════════
hm._open.clear()
hm._cmd_open.clear()
hm.CLIENT.calls = []
seen = set()
hm.provider_stream_check(0.0, seen, LIVE)
cards = [i for i in hm.incidents() if i.get("kind") == "provider_auth"]
check("B1: the fault reaches Health with NO command failure at all",
      len(cards) == 1)
inc = cards[0] if cards else {}
check("  the card names the service, not a device or a room",
      "Spotify" in str(inc.get("title")) and inc.get("subject") == "Spotify")
check("  it carries the shared words and the engine's own evidence line",
      "browse but not play" in str(inc.get("cause"))
      and "INVALID_CREDENTIALS" in str(inc.get("cause")))
check("  no reload is offered — it cannot address the cause",
      inc.get("actions") == [])
check("  and nothing is auto-healed for this class", hm.CLIENT.calls == [])
check("  the card is held open by THIS pass (the sweep won't clear it)",
      inc.get("id") in seen)

# B2 · it clears when the engine says the service signed in again
seen2 = set()
hm.provider_stream_check(0.0, seen2,
                         LIVE + "\n2026-08-13 11:20:01.100 INFO (MainThread) "
                         "[music_assistant.spotify] Successfully logged in to "
                         "Spotify as Dave")
check("B2: a later sign-in stops holding the card open (the sweep clears it)",
      seen2 == set())

# B3 · ONE answer per service: a command card already naming Spotify wins
hm._open.clear()
hm._cmd_open.clear()
hm.MUSIC_LOG = lambda: LIVE
hm.note_command_failure("media_player.office", "media_player", "play_media",
                        "MA 'player_queues/play_media' error: 2 No playable "
                        "item found to start playback", room="Office")
seen3 = set()
hm.provider_stream_check(0.0, seen3, LIVE)
kinds = [i for i in hm.incidents() if i.get("kind") == "provider_auth"]
check("B3: the command's own card is the ONE answer — no second card",
      len(kinds) == 1 and "Office" in str(kinds[0].get("title")))
check("  …and the standing card is not held open while that card stands",
      seen3 == set())

# ═══ C · the command path, unchanged and unforked ═════════════════════════
check("C1: both halves of evidence are still required (no 'no playable item')",
      hm._provider_auth("Connection timeout to host") is None)
hm.MUSIC_LOG = lambda: (
    "2026-08-12 09:00:00 WARNING [music_assistant.Spotify] "
    "FaultyRequest(INVALID_CREDENTIALS)\n"
    "2026-08-13 08:52:31 WARNING [music_assistant.webserver] newest line")
check("C2: stale evidence still does not classify a command failure",
      hm._provider_auth("MA error: No playable item found") is None)
hm.MUSIC_LOG = lambda: LIVE
check("C3: current evidence still classifies, and names the service",
      hm._provider_auth("MA error: No playable item found") == "Spotify")

_SRC = open(os.path.join(HERE, "..", "proos", "healthmon.py"),
            encoding="utf-8").read()
_cmd_body = _SRC.split("def _provider_auth(", 1)[-1].split(
    "\ndef note_command_failure(", 1)[0]
check("C4 SOURCE PIN: the command path reads the ONE detector, not a copy",
      "provider_stream_faults(" in _cmd_body)
_stand_body = _SRC.split("def provider_stream_check(", 1)[-1].split(
    "\ndef scan(", 1)[0]
check("C5 SOURCE PIN: the standing card speaks the ONE set of words",
      "provider_fault_words(" in _stand_body)
_note_body = _SRC.split("def note_command_failure(", 1)[-1].split(
    "\n# ── 8 ", 1)[0]
check("C6 SOURCE PIN: the incident speaks those same words",
      "provider_fault_words(" in _note_body)
_SRV = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
check("C7 SOURCE PIN: /music/providers serves each row its health from it",
      "provider_stream_faults(" in _SRV
      and "_music_provider_health(" in _SRV)
_scan_body = _SRC.split("def _scan(", 1)[-1].split("\ndef _ensure(", 1)[0]
check("C8 SOURCE PIN: the sweep runs check #9 on the log it already read",
      "provider_stream_check(" in _scan_body
      and _scan_body.count("MUSIC_LOG()") <= 1)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

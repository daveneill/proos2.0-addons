"""A standing music-health card needs CURRENT refusal evidence — never a
word that happens to appear in a healthy line.
Run: python3 tests/music_log_evidence_bench.py

STAGE 3 REMAINDER, BUILD 1 (16 Aug 2026). Deferred at Dave's direction in
register 182; he re-linked ProOS Music and asked for the remainder. The
audit's finding, still live: "service-health flags come from
pattern-matching log text — one benign line containing 'credential' can
flag a healthy service; an unlucky one becomes an immortal card."

Both halves measured true today:
 1. `_AUTH_MARK_RE` carries a bare `credential` alternation, so
    "[music_assistant.Spotify] Saved credential to store" — a HEALTHY
    line — opens the CRITICAL "can browse but not play" card.
 2. `provider_stream_check` never reads the `behind` staleness the
    detector computes, so a refusal from DAYS ago (no later sign-in
    logged) keeps a critical card standing forever — the immortal card.

THE RULE: the detector keeps reading the engine's OWN words (register 125
proved the engine's structured state stays silent for this class — the
log IS the reading), but a match must be REFUSAL language, and a STANDING
card must rest on evidence newer than PROVAUTH_WINDOW with a readable
stamp. The command-time gate (_provider_auth) already applies its own
window and is UNCHANGED.

DRIVEN (the real functions, the live log shapes from 13 Aug):
 1. a benign line mentioning 'credential' names NO fault
 2. the real librespot INVALID_CREDENTIALS refusal is still detected
 3. a FRESH refusal opens the standing card
 4. a STALE refusal (older than PROVAUTH_WINDOW behind the log's newest
    line) opens NO standing card — evidence ages out, like the wedge
 5. an UNSTAMPED refusal opens no STANDING card (a standing claim needs
    dateable evidence; the command-time classifier keeps its own gate)
 6. a sign-in logged AFTER the refusal still clears it (guard on the
    existing law)
"""
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_mle_"))
from proos import healthmon as hm                                # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


REFUSAL = ("2026-08-13 11:05:54.048 WARNING [music_assistant.Spotify] "
           "[librespot] [ERROR librespot_playback::player] Unable to load "
           "audio item: Error { kind: FailedPrecondition, error: "
           "FaultyRequest(INVALID_CREDENTIALS) }")
BENIGN = ("2026-08-13 11:06:00.000 INFO [music_assistant.Spotify] "
          "Saved credential to store")
SIGNIN = ("2026-08-13 11:20:00.000 INFO [music_assistant.spotify] "
          "Successfully logged in to Spotify as Dave")
FRESH_TAIL = "2026-08-13 11:10:00.000 INFO [music_assistant.player_queues] tick"
STALE_TAIL = "2026-08-13 11:25:54.048 INFO [music_assistant.player_queues] tick"


def stand(text):
    """Run the real standing check; return the provider_auth cards it holds."""
    hm._open.clear()
    seen = set()
    hm.provider_stream_check(0.0, seen, text)
    return [i for i in hm.incidents() if i.get("kind") == "provider_auth"]


# 1 · a healthy line is not a fault
check("a benign 'credential' line names NO fault",
      hm.provider_stream_faults(BENIGN + "\n" + FRESH_TAIL), {})

# 2 · the real refusal is still read
f = hm.provider_stream_faults(REFUSAL + "\n" + FRESH_TAIL)
check("the real INVALID_CREDENTIALS refusal is still detected",
      list(f.keys()), ["Spotify"])

# 3 · fresh evidence opens the standing card
check("a FRESH refusal opens the standing card",
      [i.get("title") for i in stand(REFUSAL + "\n" + FRESH_TAIL)],
      ["Spotify can browse but not play"])

# 4 · stale evidence does not stand
check("a STALE refusal (1200s behind the log's newest line) opens NO card",
      stand(REFUSAL + "\n" + STALE_TAIL), [])

# 5 · unstamped evidence cannot hold a standing card
check("an UNSTAMPED refusal opens no STANDING card",
      stand("WARNING [music_assistant.Spotify] librespot "
            "FaultyRequest(INVALID_CREDENTIALS)\n" + FRESH_TAIL), [])

# 6 · the engine's later word still wins (guard)
check("a sign-in AFTER the refusal still clears it",
      hm.provider_stream_faults(REFUSAL + "\n" + SIGNIN + "\n"
                                + STALE_TAIL), {})

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

"""EVERY HEALTH PROBLEM GOES TO ASSIST, NOT ONLY A DROPPED DEVICE — register 1180 (2 Nov 2026).
Run: python3 tests/every_health_problem_goes_to_assist_bench.py

Dave 21:23: "this product was meant to be able to report and fix issues … but I spend so much time just reporting it to
you" — the audit (1178): only a watched device's fault was ever handed to Assist without a button. 22:29 "Just go".

DRIVEN: the real proos/autofix.py.
  1. the broken-home kinds go (a TV that never came on, an unreachable committed device, a frozen session, network gear
     offline, phone alerts failing, music not responding …); commissioning choices, look-and-confirm checks and an
     available update do not
  2. each is rate-limited by its subject — the SAME key the watcher's road uses for a device, so one device is handed
     over once a day whichever road it came by; a problem with no device is limited by its own id
  3. the brief carries Health's own words (title, room, what it read) and the 14 Sep job — diagnose, act through the
     platform's controls, read back — and forbids starting anything the household did not just ask for; 1183: a TV in
     standby is off the network by design, woken by its MAC address — never the fault (Dave, 3 Nov 09:05)
  4. WIRING (SPELLING — the loop runs on Core's thread): Core's loop hands each NEW problem of those kinds over once per
     run, only when allowed today, on its own thread, as the engine in its own session, marks the card as being healed,
     and journals Assist's reply where the Master Log shows it; started at boot
"""
import importlib
import os
import sys
import tempfile

os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_h2a_")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import autofix as AF  # noqa: E402

AF = importlib.reload(AF)
SRV = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
passed = failed = 0


def ok(c, m):
    global passed, failed
    if c:
        passed += 1
        print("  ok  " + m)
    else:
        failed += 1
        print("  FAIL " + m)


broken = ["activity_missed", "committed_unavailable", "frozen_session", "infra_down", "push_failing", "music_wedged",
          "witness_blackout", "core_blind"]
choices = ["membership_drift", "source_no_input", "missing_witness", "prepare", "record_fault", "provisional_room",
           "committed_missing", "unconfirmed", "update_pending"]
ok(all(k in AF.AUTO_KINDS for k in broken), "1 · the broken-home kinds go to Assist: " + ", ".join(broken))
ok(not any(k in AF.AUTO_KINDS for k in choices),
   "  …commissioning choices, look-and-confirm checks and an available update do not: " + ", ".join(choices))

tv = {"id": "hm-7084931c94", "kind": "activity_missed", "room": "Bedroom", "subject": "media_player.bedroom_tv",
      "title": "Bedroom — Bedroom TV never came on",
      "cause": "Asked for Watch Apple TV at 8:56 pm; Bedroom TV never reported on. It reads \"off\"."}
ok(AF.health_subject(tv) == "media_player.bedroom_tv" and AF.health_subject({"id": "hm-push", "kind": "push_failing"}) == "hm-push",
   "2 · rate-limited by its subject (a device), or by its own id when it has none")
t0 = 1_800_000_000.0
ok(AF.allowed(AF.health_subject(tv), t0) is True and AF.allowed("media_player.bedroom_tv", t0 + 600) is False,
   "  …the same key as the watcher's road: handed over once a day, whichever road came first")

b = AF.health_brief(tv)
ok("\"Bedroom — Bedroom TV never came on\" (Bedroom)" in b and "Asked for Watch Apple TV at 8:56 pm" in b,
   "3 · the brief carries Health's own words — title, room, what it read")
ok("recovery_history" in b and "ha_get_logs" in b and "reading back after each act" in b
   and "Do not start, turn on or play anything the household has not just asked for" in b,
   "  …the 14 Sep job (diagnose, act through the platform's controls, read back) — and nothing started unasked")
ok("OFF THE NETWORK BY DESIGN" in b and "MAC address (Wake-on-LAN)" in b and "never the fault" in b,
   "  …and a TV in standby is off the network by design, woken by its MAC — never the fault (Dave's ruling, 3 Nov)")

loop = SRV[SRV.index("def _health_assist_loop():"):SRV.index("def _outcome_loop():")]
ok('inc.get("kind") not in _autofix_mod.AUTO_KINDS or iid in _health_handed' in loop
   and "if not _autofix_mod.allowed(subj):" in loop and "target=_health_to_assist" in loop,
   "4 · WIRING: each NEW problem of those kinds, once per run, only when allowed today, on its own thread (SPELLING)")
h2a = SRV[SRV.index("def _health_to_assist(inc):"):SRV.index("def _health_assist_loop():")]
ok("dict(_ENGINE_USER), _autofix_mod.health_brief(inc)" in h2a and 'session="engine:health:%s"' in h2a
   and "_mark_healing" in h2a and '"assist_repair"' in h2a,
   "  …as the engine, in its own session, the card marked as being healed, Assist's reply journalled (SPELLING)")
ok('threading.Thread(target=_health_assist_loop, name="proos-health-assist", daemon=True).start()' in SRV,
   "  …started at boot (SPELLING)")

print("\n%d checks passed, %d failed" % (passed, failed))
sys.exit(1 if failed else 0)

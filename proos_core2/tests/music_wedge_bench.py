"""
Wedged music engine bench — run: python3 tests/music_wedge_bench.py

Dave, 9 Aug 2026: "I just had it start after nearly 5 mins… pause doesn't
even work." The engine had a WEDGED PLAYER LOCK — a playback task hung on a
dead Apple stream and never released the Office Sonos's lock, so every later
command (play, pause, stop) waited the full 30 seconds before forcing past
it. Seven in a row, 17:32:34 → 17:37:05. Invisible to ProOS. A hand restart
cleared it; nothing in the product noticed or said so.

Register entry 32, defect D1. This is the frozen-session class the product
already claims (Claims Matrix row 4) applied to our own music engine, and
Dave's standing requirement: integrations that stop working must be
identified and fixed automatically.

RULES PINNED (behavioural, against healthmon.music_wedge_check):
 1. Lock-timeout evidence inside the window opens an incident IMMEDIATELY —
    the user is already waiting 30s per tap; there is nothing to debounce.
 2. It reads as PLAIN ENGLISH about music not responding. No "mutex", no
    "lock", no player UUIDs, no log jargon on the card. (Dave is an AV
    professional, not a developer.)
 3. It always offers the one-tap repair: restart ProOS Music.
 4. auto_heal OFF (Dave's box today) => it NEVER restarts by itself. It
    names the fault and offers the button. Silence is not an option; acting
    without his guardrail is not either.
 5. auto_heal ON + cooldown due => exactly ONE restart, through the same
    shared cooldown as every other heal.
 6. STALE evidence never re-raises: log lines older than the window (e.g.
    from a wedge already recovered) are not a live fault.
 7. Once the timeouts stop, the sweep CLEARS it — recovery is evidence, not
    a timer.
 8. Fail-open at every layer: no log hook, a throwing hook, or garbage text
    produce NO incident and NO exception. A blind check never invents faults.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_wedge_"))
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
    now = 5_000_000.0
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


class _Sess:
    due = True
    @staticmethod
    def heal_due(_s, _e, _n):
        return _Sess.due
    @staticmethod
    def observe(*a, **k):
        pass
    @staticmethod
    def unstable(*a, **k):
        return False


hm.time = _T
hm.journal = _J
hm.STATE_PATH = os.path.join(tempfile.mkdtemp(prefix="proos_hmw_"), "st.json")
hm._sessmon = _Sess
hm.AUTO_HEAL = False
hm.CLIENT = None

# The Supervisor add-on log, exactly as Dave's box wrote it.
LOCKLINE = ("2026-08-09 17:35:35.226 WARNING (MainThread) "
            "[music_assistant.players] Timed out (30s) acquiring playback "
            "lock for player RINCON_38420B2724D401400 — previous holder "
            "appears stuck; proceeding without lock")

RESTARTS = []


def _restart_ok():
    RESTARTS.append(_T.now)
    return True


def wedge_open():
    return [i for i in hm.incidents() if i["kind"] == "music_wedged"]


# ── 8 · fail-open BEFORE anything else: a blind check invents nothing ───────
hm.MUSIC_LOG = None
hm.MUSIC_RESTART = None
hm.music_wedge_check(_T.now, set())
check("no log hook: no incident, no exception", wedge_open() == [])

hm.MUSIC_LOG = lambda: (_ for _ in ()).throw(RuntimeError("supervisor down"))
hm.music_wedge_check(_T.now, set())
check("a THROWING log hook is still silent (fail-open)", wedge_open() == [])

hm.MUSIC_LOG = lambda: "everything is fine\nplayer registered\n"
hm.music_wedge_check(_T.now, set())
check("healthy log: no incident", wedge_open() == [])

# ── 6 · stale evidence is not a live fault ─────────────────────────────────
hm.MUSIC_LOG = lambda: LOCKLINE
hm.music_wedge_check(_T.now, set(), _first_ts=_T.now - (hm.WEDGE_WINDOW + 120))
check("evidence older than the window never re-raises", wedge_open() == [])

# ── 1/2/3/4 · a live wedge: immediate, plain, actionable, never self-heals ──
hm.MUSIC_RESTART = _restart_ok
hm.music_wedge_check(_T.now, set(), _first_ts=_T.now - 30)
inc = wedge_open()
check("a live wedge opens an incident IMMEDIATELY", len(inc) == 1)
inc = inc[0]
check("  severity is warning (music is stuck, the house is not on fire)",
      inc["severity"] == "warning")
check("  the TITLE names music, in plain English",
      "music" in inc["title"].lower()
      and not any(j in inc["title"].lower()
                  for j in ("lock", "mutex", "rincon", "timeout", "thread")))
check("  the CAUSE says what Dave experienced: taps not responding",
      any(w in inc["cause"].lower()
          for w in ("not responding", "won't respond", "stopped responding"))
      and "30 seconds" in inc["cause"])
check("  no jargon and no player UUID leaks onto the card",
      not any(j in inc["cause"].lower()
              for j in ("rincon", "mutex", "asyncio", "traceback")))
check("  offers the one-tap repair: restart ProOS Music",
      inc["actions"] == [{"kind": "restart_music",
                          "label": "Restart ProOS Music"}])
check("auto_heal OFF: names it, NEVER restarts by itself", RESTARTS == [])

# ── 5 · auto_heal ON: exactly one restart, through the shared cooldown ─────
hm.AUTO_HEAL = True
_Sess.due = True
hm.music_wedge_check(_T.now, set(), _first_ts=_T.now - 30)
check("auto_heal ON + cooldown due: ONE restart", len(RESTARTS) == 1)
_Sess.due = False
hm.music_wedge_check(_T.now, set(), _first_ts=_T.now - 30)
check("  cooldown NOT due: no second restart", len(RESTARTS) == 1)

# ── 7 · recovery clears it: evidence, not a timer ──────────────────────────
seen = set()
hm.music_wedge_check(_T.now, seen, _first_ts=_T.now - 30)
check("while wedged the sweep KEEPS it open", len(seen) == 1)
hm.MUSIC_LOG = lambda: "player registered\nSetting active output protocol\n"
seen2 = set()
hm.music_wedge_check(_T.now, seen2)
hm._sweep_clears(seen2)
check("timeouts stopped: the sweep CLEARS it (recovery is evidence)",
      wedge_open() == [] and seen2 == set())

# ── 9 · THE CARD THEY TAP MAY ALREADY BE OVER (Dave, 6 Sep 2026, register 347)
# "music stopped and I get this but button does not work." Read from the box:
# auto-heal had restarted Music (one /restart from Core) and the sweep had
# cleared the card before his tap; the repair answered "unknown incident" →
# "Try again". Now: the auto-heal STAMPS the incident (the card says ProOS is
# on it, no button); a tap during that grace asks for no second restart; a
# tap on a card that has since cleared is answered "already fixed", cleared.
RESTARTS.clear()
_Sess.due = True
hm.AUTO_HEAL = True
hm.music_wedge_check(_T.now, set(), _first_ts=_T.now - 30, text=LOCKLINE + "\n")
_inc = wedge_open()
check("auto-heal stamps the incident it is repairing (healing_at)",
      len(_inc) == 1 and abs(_inc[0].get("healing_at", 0) - _T.now) < 5 and len(RESTARTS) == 1)
_iid = _inc[0]["id"]
out = hm.resolve_action(None, _iid, "restart_music")
check("a tap while ProOS is already restarting asks for NO second restart, and says so",
      out.get("ok") is True and out.get("already") is True and len(RESTARTS) == 1
      and "already restarting" in out.get("note", ""))
_inc[0]["healing_at"] = _T.now - 1000                     # the grace has passed
with hm._lock:
    hm._open[_iid]["healing_at"] = _T.now - 1000
    hm._save()
out = hm.resolve_action(None, _iid, "restart_music")
check("  …after the grace a tap restarts again, and stamps it again",
      out.get("ok") is True and not out.get("already") and len(RESTARTS) == 2
      and abs(hm.get(_iid).get("healing_at", 0) - _T.now) < 5)
hm._sweep_clears(set())                                     # the sweep clears it
check("the card cleared; the incident is gone", hm.get(_iid) is None)
out = hm.resolve_action(None, _iid, "restart_music")
check("a tap on a card that has SINCE CLEARED is answered 'already fixed' and cleared — not 'unknown incident'",
      out.get("ok") is True and out.get("cleared") is True and "Already fixed" in out.get("note", "")
      and "Music is not responding" in out.get("note", "") and len(RESTARTS) == 2)
check("  …an incident nobody ever opened is still unknown",
      hm.resolve_action(None, "never-was", "restart_music").get("error") == "unknown incident")

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

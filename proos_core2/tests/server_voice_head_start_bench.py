"""THE HOME'S VOICE IS MADE ONCE, AND EARLY.
Run: python3 tests/server_voice_head_start_bench.py

Register 487, 17 Sep 2026. The other half of Stage 2. Assist starts the voice on
the answer's first sentence; this is what holds it until the page asks, a
heartbeat later.

It is a HEAD START, NOT A STORE: a handful of entries, a few minutes, and the
words are gone. Everything here degrades to the old behaviour -- a miss simply
renders, exactly as before -- so nothing in it can make an answer fail, only
arrive later.

PINNED:
 1. starting the voice returns AT ONCE; it is a background start, not a render
 2. the same words are never rendered twice, even when the page asks while the
    render is still running -- it joins the one in flight
 3. a second ask is instant
 4. with no head start it renders now, exactly as it always did
 5. A HEAD START THAT FAILED IS NOT A SILENT ANSWER: the page is told
 6. the cache forgets -- by age, and by count
 7. empty words start nothing
"""
import importlib.util
import os
import sys
import tempfile
import time

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_voice_")

_spec = importlib.util.spec_from_file_location(
    "proos_server_under_test", os.path.join(HERE, "..", "server.py"))
srv = importlib.util.module_from_spec(_spec)
sys.modules["proos_server_under_test"] = srv
_spec.loader.exec_module(srv)

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


HAVE = hasattr(srv, "_speak_prerender") and hasattr(srv, "_speak_take")
check("there is a voice head start at all", HAVE)
if not HAVE:                       # the OLD file: fail every check, never crash
    srv._speak_prerender = lambda t: None
    srv._speak_take = lambda t, wait=6.0: srv._glass_voice_audio(t)[:2] + (False, {})
    srv._speak_cache = {}
    srv._SPEAK_KEEP = 8
    srv._SPEAK_TTL = 180
    srv._speak_sweep = lambda now: None
    srv._speak_prerender = lambda t: None

RENDERS = []


def _slow(text):
    RENDERS.append(text)
    time.sleep(0.5)                            # a real render takes a moment
    return ("audio/mpeg", b"MP3:" + text.encode()[:24],
            {"words": len(text.split()), "engine": "tts.x", "voice": "V",
             "language": "en-AU"})


srv._glass_voice_audio = _slow
srv._speak_cache.clear()

# ── 1 · STARTING IT DOES NOT WAIT FOR IT ─────────────────────────────────────
S = "The Kitchen is off."
t0 = time.time()
srv._speak_prerender(S)
check("starting the voice returns at once", (time.time() - t0) < 0.1)

# ── 2 · THE PAGE JOINS THE RENDER IN FLIGHT, IT DOES NOT START A SECOND ──────
time.sleep(0.05)
t1 = time.time()
ctype, data, early, _o = srv._speak_take(S)
waited = time.time() - t1
check("the page gets the audio", data, b"MP3:" + S.encode()[:24])
check("  …and is told it was already being made", early)
# The engine/voice/language testimony the journal has recorded since register
# 346 must survive the cache: a head start cannot cost the record.
check("  …and the engine's testimony came through the head start with it",
      (_o.get("engine"), _o.get("voice"), _o.get("language")), ("tts.x", "V", "en-AU"))
check("  …having waited only for what was left of it", waited < 0.5)
check("THE WORDS WERE RENDERED EXACTLY ONCE", len(RENDERS), 1)

# ── 3 · AND AGAIN IS INSTANT ─────────────────────────────────────────────────
t2 = time.time()
_c, _d, early2, _o2 = srv._speak_take(S)
check("asking again is instant", (time.time() - t2) < 0.05)
check("  …and still only one render", len(RENDERS), 1)

# ── 4 · WITH NO HEAD START, EXACTLY AS BEFORE ────────────────────────────────
t3 = time.time()
_c, d4, early4, _o4 = srv._speak_take("Nobody started this one.")
check("with no head start it is rendered now", early4, False)
check("  …and it really did render", len(RENDERS), 2)
check("  …taking the time a render takes", (time.time() - t3) >= 0.4)

# ── 5 · A HEAD START THAT FAILED IS NOT A SILENT ANSWER ──────────────────────
# The whole point of the product's voice rules: nothing speaks on the quiet,
# and nothing is silently swallowed either. If the engine refused, the page is
# told the reason and shows the answer on screen.
def _boom(text):
    raise ConnectionError("the home's voice engine refused")


srv._glass_voice_audio = _boom
srv._speak_prerender("This one will fail.")
time.sleep(0.25)
try:
    srv._speak_take("This one will fail.")
    check("a failed head start is reported, not swallowed", False)
except ConnectionError as e:
    check("a failed head start is reported, not swallowed",
          "refused" in str(e))

# ── 6 · IT FORGETS ───────────────────────────────────────────────────────────
srv._glass_voice_audio = _slow
srv._speak_cache.clear()
for i in range(srv._SPEAK_KEEP + 4):
    srv._speak_cache["line %d" % i] = (time.time(), "audio/mpeg", b"x", {})
srv._speak_sweep(time.time())
check("it keeps only a handful", len(srv._speak_cache) <= srv._SPEAK_KEEP)
srv._speak_cache.clear()
srv._speak_cache["old"] = (time.time() - srv._SPEAK_TTL - 5, "audio/mpeg", b"x", {})
srv._speak_cache["new"] = (time.time(), "audio/mpeg", b"x", {})
srv._speak_sweep(time.time())
check("  …and forgets what is stale", sorted(srv._speak_cache), ["new"])

# ── 7 · NOTHING IS NOT A SENTENCE ────────────────────────────────────────────
srv._speak_cache.clear()
before = len(RENDERS)
srv._speak_prerender("")
srv._speak_prerender(None)
srv._speak_prerender("   ")
time.sleep(0.1)
check("empty words start nothing", len(RENDERS), before)
check("  …and nothing is cached for them", len(srv._speak_cache), 0)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

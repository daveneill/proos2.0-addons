"""A WEATHER QUESTION IS ANSWERED, NOT "SENT." — register 1166 (2 Nov 2026).
Run: python3 tests/weather_question_is_answered_bench.py

Dave 08:25: "Whatever I say it just responds Sent". Read on the box: "What's the weather today?" matched ProOS's own
weather sentence (voiceweather — a conversation trigger the platform runs); the platform answered "Today: rain, a high of
19 and low of 12, about 28 millimetres of rain." and Core said "Sent." — every sentence trigger counted as an ACT, and an
act with nothing read back is "Sent." (1082b). A weather question acts on nothing; its words are the answer.

DRIVEN: the real ToolRunner.platform_command with the platform stood in.
  1. a weather question (one of voiceweather's own sentences) says the platform's forecast words, and is traced as a read
  2. an activity's sentence trigger (an act, nothing read back) still says "Sent." — 1082b unchanged for acts
  3. voiceweather.is_question knows its own sentences — today, a weekday, rain — and nothing else
  4. WIRING: the one-order road hands the matched sentence's template to platform_command
"""
import os
import sys
import tempfile

os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_wq_")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import assist as A, voiceweather as VW  # noqa: E402

passed = failed = 0


def ok(c, m):
    global passed, failed
    if c:
        passed += 1
        print("  ok  " + m)
    else:
        failed += 1
        print("  FAIL " + m)


WX = "Today: rain, a high of 19 and low of 12, about 28 millimetres of rain."
ANSWERS = {
    "What's the weather today?": {"response_type": "action_done", "speech": {"plain": {"speech": WX}},
                                  "data": {"success": [], "failed": []}},
    "watch apple tv in the bedroom": {"response_type": "action_done", "speech": {"plain": {"speech": "Watching Apple TV"}},
                                      "data": {"success": [], "failed": []}},
}


def ws_call(msg_type, **f):
    if msg_type == "conversation/process":
        return {"response": ANSWERS[f["text"]]}
    return {}


class _C:
    def snapshot(self, ids):
        return {}


runner = A.ToolRunner(_C(), ws_call, None, {"id": "u", "name": "Dave", "is_owner": True})
T_WX = "(what's|what is|whats|how's|how is) the (weather|forecast) [going to be] [like] today"
out = runner.platform_command("What's the weather today?", "trigger", T_WX)
ok(out == {"say": WX, "intent": "trigger"} and runner.trace[-1]["kind"] == "read" and not runner.actions,
   "1 · a weather question says the forecast — %r — traced as a read, nothing audited as an act" % (out or {}).get("say"))
out2 = runner.platform_command("watch apple tv in the bedroom", "trigger", "watch apple tv in the bedroom")
ok(out2 == {"say": "Sent.", "intent": "trigger"} and runner.trace[-1]["kind"] == "act",
   "2 · an activity's trigger (an act, nothing read back) still says \"Sent.\" — 1082b unchanged")
ok(VW.is_question(T_WX) and VW.is_question("(will|is) it [going to] rain today") and VW.is_question(VW.day_sentences("saturday")[0])
   and not VW.is_question("watch apple tv in the bedroom") and not VW.is_question("") and not VW.is_question(None),
   "3 · voiceweather knows its own questions — today, a weekday, rain — and nothing else")
src = open(os.path.join(HERE, "..", "proos", "assist.py"), encoding="utf-8").read()
dsrc = open(os.path.join(HERE, "..", "proos", "direct.py"), encoding="utf-8").read()
ok('runner.platform_command(_steps[0]["text"], _steps[0]["intent"], _steps[0].get("template") or "")' in src
   and src.count('_st.get("template") or ""') == 1 and dsrc.count('"template": (rec or {})') == 1 and dsrc.count('"template": (rec2 or {})') == 1,
   "4 · WIRING: the one-order road hands the matched template to platform_command (single and compound)")

print("\n%d checks passed, %d failed" % (passed, failed))
sys.exit(1 if failed else 0)

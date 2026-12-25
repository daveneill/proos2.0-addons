"""REGISTER 1991 — THE FAST MODEL ANSWERS WITHOUT THINKING FIRST (Dave 16 Dec 2026 07:19, CarPlay: "asked any issues it took
around 30 seconds to even say anything"; 08:43 "go").
READ ON THE BOX (Core log, 14–16 Dec): every quick one-line answer from the fast model came back empty — "no words from
claude-haiku-5-5 — stopped because 'max_tokens', parts ['thinking'], tokens out 400". Claude Haiku 5.5 thinks by default and
the thinking counts against max_tokens; it accepts thinking {type: disabled} at its default effort (platform.claude.com,
thinking docs). Opus 5.5 / Sonnet 5.5 reject "disabled" with a 400 — so it is sent only to a Haiku model, and if the supplier
ever refuses it the question is asked again without it, once, and remembered. DRIVEN on assist._one_answer with the HTTP stubbed."""
import os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_fast_"))
from proos import assist as A  # noqa: E402
fails = 0
def check(name, got, want):
    global fails
    ok = got == want
    if not ok: fails += 1
    print(("  ok    " if ok else "  FAIL  ") + name + ("" if ok else "  got %r want %r" % (got, want)))
SENT = []
def fake(url, payload, headers):
    SENT.append(payload)
    if payload.get("thinking") and FAKE.get("refuse"):
        raise RuntimeError("POST -> HTTP 400: thinking.type.disabled is not supported for this model")
    return {"content": [{"type": "text", "text": "Ok"}], "stop_reason": "end_turn"}
FAKE = {}
A._http_json = fake
CFG = {"provider": "claude", "api_key": "k", "model": "claude-opus-5-5", "fast_model": "claude-haiku-5-5"}
SENT.clear(); out = A._one_answer(CFG, "q", max_tokens=60, quick=True)
check("the fast model is asked with thinking off", (SENT[-1]["model"], SENT[-1].get("thinking")), ("claude-haiku-5-5", {"type": "disabled"}))
check("…and its words come back", out, "Ok")
SENT.clear(); A._one_answer(CFG, "q", max_tokens=60, quick=True, model="claude-haiku-5-5")
check("a caller naming the Haiku model gets the same", SENT[-1].get("thinking"), {"type": "disabled"})
SENT.clear(); A._one_answer(CFG, "q", max_tokens=60)
check("the main model (Opus 5.5) is never sent 'disabled' — it would refuse", "thinking" in SENT[-1], False)
CFG2 = dict(CFG, fast_model="claude-haiku-5-9")
FAKE["refuse"] = True; SENT.clear(); out = A._one_answer(CFG2, "q", quick=True)
check("a Haiku that refuses the setting is asked again without it", ([("thinking" in p) for p in SENT], out), ([True, False], "Ok"))
SENT.clear(); A._one_answer(CFG2, "q", quick=True)
check("…and is not asked with it again", [("thinking" in p) for p in SENT], [False])
print("\n%d failed" % fails)
sys.exit(1 if fails else 0)

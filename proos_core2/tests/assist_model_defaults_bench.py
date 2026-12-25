"""
Assist defaults and who may know them — run: python3 tests/assist_model_defaults_bench.py

12 Sep 2026 (register 425), from the Assist review. Two things:

1. THE DEFAULT MODELS ARE CURRENT. They were sonnet-4-5 and gpt-4o — a
   year old — and the 19 Aug design had already measured that the gap
   between Dave's Developer session and Assist was the model line, not the
   tools. Read off each provider's own model page on 12 Sep 2026.

2. WHICH BRAIN IS THE TECH'S BUSINESS. Dave: "dont need installer to see
   model or what assist is using at all." /assist/status told every
   signed-in user the provider and model; the chat dock in Pro printed it
   under the input; every chat reply carried it. Everyone may still know
   whether Assist is ON — that is what the dock's "not configured" notice
   needs — but the provider, the model and the keys are returned only to
   the tiers that hold the settings door.
"""
import os
import re
import sys
import json
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import assist                                        # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


# ── 1 · the defaults ─────────────────────────────────────────────────────────
check("Claude default is the current recommended agentic model",
      assist.DEFAULT_MODELS.get("claude") == "claude-opus-5")
check("OpenAI default is the current recommended agentic model",
      assist.DEFAULT_MODELS.get("openai") == "gpt-6-astra")
check("no year-old default survives",
      "sonnet-4-5" not in json.dumps(assist.DEFAULT_MODELS)
      and "gpt-4o" not in json.dumps(assist.DEFAULT_MODELS))

# ── 2 · who may know ─────────────────────────────────────────────────────────
# Point the config at a temp file so the bench never reads or writes /data.
_tmp = tempfile.mkdtemp()
assist._CFG_PATH = os.path.join(_tmp, "assist.json")
with open(assist._CFG_PATH, "w") as fh:
    json.dump({"provider": "claude", "api_key": "k", "model": ""}, fh)

plain = assist.status()
full = assist.status(full=True)
check("everyone may know whether Assist is on", plain.get("enabled") is True)
check("…and NOTHING else — no provider, model or key facts",
      set(plain.keys()) == {"enabled"})
check("the settings tiers get provider and model",
      full.get("provider") == "claude" and full.get("model") == "claude-opus-5")
check("…a blank Model field means the current default, and says so",
      full.get("model") == assist.DEFAULT_MODELS["claude"])
check("…and whether keys are saved, never the keys themselves",
      full.get("has_key") is True and "api_key" not in json.dumps(full))

# the server hands the door to the same tiers as /assist/config
SRV = open(os.path.join(os.path.dirname(__file__), "..", "server.py"), encoding="utf-8").read()
check("server: /assist/status is full only for owner or tech",
      'is_owner") or (users and users.is_tech(_u.get("id")))' in SRV
      and "_assist.status(full=_full)" in SRV)
check("server: the chat reply names its provider only to those tiers",
      '_res.pop("provider", None)' in SRV
      and 'if not (uinfo.get("is_owner") or uinfo.get("tech")):' in SRV)

# and Pro does not print it for an installer. RE-PINNED (register 432): the
# chat dock's provider line went with the capability card Dave removed, so the
# rule is now held by ABSENCE — the only reader of /assist/status that prints
# a provider is the tech tab (techViewAssist), which is tech-gated at the door.
PRO = open(os.path.join(os.path.dirname(__file__), "..", "apps", "pro.html"), encoding="utf-8").read()
check("Pro: the chat dock's provider line is gone (no as2Provider painter)",
      "function as2Provider" not in PRO and 'id="as2-provider"' not in PRO)
_readers = [i for i in range(len(PRO)) if PRO.startswith("'/assist/status'", i)]
_in_tech = [i for i in _readers if "async function techViewAssist" in PRO[max(0, i - 400):i]]
_prints = [i for i in _readers if "st.provider" in PRO[i:i + 300]]
check("Pro: the only place that prints the provider is the tech tab",
      _prints and all(i in _in_tech for i in _prints))

# THE DEFAULT AND THE REQUEST MUST AGREE (register 433; re-pinned 444).
# Register 425 moved the OpenAI default to gpt-6-astra and nothing checked
# that every request Core sends is one that model accepts: the Test ping
# still said max_tokens (433). Then the chat's road itself was refused for
# that model with tools (443/444): every OpenAI request now goes by
# /v1/responses — chat and Test alike — and caps with max_output_tokens,
# never either old name.
ASRC = open(os.path.join(os.path.dirname(__file__), "..", "proos", "assist.py"), encoding="utf-8").read()
_oa = [m.start() for m in re.finditer(r'api\.openai\.com/v1/responses', ASRC)]
check("every OpenAI request goes by /v1/responses and carries neither max_tokens name",
      bool(_oa) and "chat/completions" not in ASRC.split("REGISTER 444")[0]
      and all('"max_tokens"' not in ASRC[i:i + 600] and '"max_completion_tokens"' not in ASRC[i:i + 600]
              for i in _oa))
check("  and the Test ping does cap its reply (max_output_tokens)",
      '"max_output_tokens": 16' in ASRC)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

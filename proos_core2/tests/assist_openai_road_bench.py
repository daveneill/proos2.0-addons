"""THE PROVIDER'S ROAD — Pro Assist on OpenAI goes by /v1/responses.
Run: python3 tests/assist_openai_road_bench.py

13 Sep 2026, register 444 (re-pins register 443's assist_openai_reasoning_bench,
retired with cause). Dave: "Assist still not okay". Read off the box on
1.0.636: the provider refused /v1/chat/completions with tools on gpt-6-astra
("use /v1/responses or set reasoning_effort to 'none'"), then refused 'none'
too ("supported values are low, medium, high, xhigh"). Together: that road
cannot carry tools for this model. The provider named the other road; Core
takes it for every OpenAI model, sends no reasoning field, keeps no
per-model memory. The session store keeps the one shape _safe_trim knows.

RULES DRIVEN (the real _chat_openai and test_provider, the wire stubbed):
 1. every OpenAI request — chat and the Test ping — goes to /v1/responses;
    nothing in assist.py names /v1/chat/completions or reasoning_effort
 2. the wire shape is the provider's: instructions, input items, flat
    function tools; a stored thread (assistant tool_calls + tool replies)
    becomes function_call / function_call_output items with the same ids
 3. a function_call in the output runs the tool and is answered with a
    function_call_output carrying the provider's call_id, the provider's own
    output items handed back first; the final text is the reply
 4. what the session keeps is the ONE stored shape: an assistant turn with
    tool_calls, a tool turn per call, a plain assistant turn — _safe_trim
    recognises it (no orphan head after a cut)
 5. a 400 propagates — nothing is swallowed, no retry with a guessed field
 6. the Test ping proves the same road with a capped reply
"""
from __future__ import annotations

import copy
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

PASS = 0
FAIL = []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  %s  wanted %r got %r" % (name, want, got))


from proos import assist  # noqa: E402

calls = []


def fake_http(url, payload, headers):
    calls.append((url, copy.deepcopy(payload)))   # the list is extended after the call
    if payload.get("model") == "gpt-broken":
        raise RuntimeError('provider HTTP 400: {"error": {"message": "Unsupported value: temperature"}}')
    if payload.get("input") == "ping":
        return {"output": [{"type": "message", "role": "assistant",
                            "content": [{"type": "output_text", "text": "pong"}]}]}
    last = payload["input"][-1]
    if last.get("type") == "function_call_output":
        return {"output": [{"type": "message", "id": "msg_2", "role": "assistant",
                            "content": [{"type": "output_text", "text": "Triple M in the office."}]}]}
    return {"output": [{"type": "reasoning", "id": "rs_1", "summary": []},
                       {"type": "function_call", "id": "fc_1", "call_id": "call_9",
                        "name": "room_status", "arguments": "{\"room\": \"office\"}"}]}


class Runner:
    ran = []

    def run(self, name, args):
        Runner.ran.append((name, args))
        return {"playing": "Triple M"}


assist._http_json = fake_http
assist._active_tools = lambda runner: [{"name": "room_status", "description": "d",
                                        "input_schema": {"type": "object"}}]
assist._route_model = lambda model, fast, text: model

SRC = open(os.path.join(ROOT, "proos", "assist.py"), encoding="utf-8").read()
BARE = "\n".join(l for l in SRC.splitlines() if not l.lstrip().startswith("#"))

# 1 · the road
check("assist.py names /v1/responses and never /v1/chat/completions",
      ("api.openai.com/v1/responses" in BARE, "chat/completions" in BARE), (True, False))
check("  …and never sends a reasoning field", "reasoning_effort" in BARE, False)

# 2 + 3 · one turn with a tool call
history = [{"role": "user", "content": "what's playing"},
           {"role": "assistant", "content": None,
            "tool_calls": [{"id": "call_1", "type": "function",
                            "function": {"name": "room_status", "arguments": "{}"}}]},
           {"role": "tool", "tool_call_id": "call_1", "content": "{}"},
           {"role": "assistant", "content": "Nothing."},
           {"role": "user", "content": "and now?"}]
text, kept = assist._chat_openai({"model": "gpt-6-astra", "api_key": "k"}, "SYS", history, Runner())
check("the turn answers with the provider's final text", text, "Triple M in the office.")
check("two wire calls, both to /v1/responses", [u for u, _ in calls],
      [assist._OPENAI_RESPONSES] * 2)
first = calls[0][1]
check("the wire shape: instructions + input items + flat function tools, no messages key",
      (first.get("instructions"), first["tools"][0].get("type"), first["tools"][0].get("name"),
       "messages" in first, "parameters" in first["tools"][0]),
      ("SYS", "function", "room_status", False, True))
check("a stored thread becomes function_call / function_call_output items with the same ids",
      [(i.get("type") or i.get("role"), i.get("call_id")) for i in first["input"]],
      [("user", None), ("function_call", "call_1"), ("function_call_output", "call_1"),
       ("assistant", None), ("user", None)])
second = calls[1][1]["input"]
check("the tool ran with the provider's arguments", Runner.ran, [("room_status", {"room": "office"})])
check("the provider's own output items are handed back, then the function_call_output with its call_id",
      [(i.get("type"), i.get("call_id")) for i in second[-3:]],
      [("reasoning", None), ("function_call", "call_9"), ("function_call_output", "call_9")])
check("  …carrying the tool's result", '"Triple M"' in second[-1]["output"])

# 4 · the one stored shape
tail = kept[len(history):]
check("what the session keeps is the one stored shape",
      [(m.get("role"), bool(m.get("tool_calls")), m.get("tool_call_id")) for m in tail],
      [("assistant", True, None), ("tool", False, "call_9"), ("assistant", False, None)])
check("  …with the call id the provider gave", tail[0]["tool_calls"][0]["id"], "call_9")
check("  …and _safe_trim never leaves a tool reply as the head",
      assist._safe_trim(kept, 2)[0].get("role"), "assistant")

# 5 · a refusal propagates
try:
    assist._chat_openai({"model": "gpt-broken", "api_key": "k"}, "SYS", [{"role": "user", "content": "x"}], Runner())
    check("a 400 propagates — nothing swallowed, no guessed retry", "no error", "raised")
except RuntimeError as e:
    check("a 400 propagates — nothing swallowed, no guessed retry", "HTTP 400" in str(e), True)

# 6 · the Test ping, same road
calls.clear()
assist.load_config = lambda: {"provider": "openai", "model": "gpt-6-astra", "api_key": "k"}
r = assist.test_provider()
check("the Test ping proves the same road", (r.get("ok"), calls[0][0]), (True, assist._OPENAI_RESPONSES))
check("  …with a capped reply and no max_tokens of either name",
      (calls[0][1].get("max_output_tokens"), "max_tokens" in calls[0][1], "max_completion_tokens" in calls[0][1]),
      (16, False, False))

print("\n%d checks passed, %d failed%s" % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

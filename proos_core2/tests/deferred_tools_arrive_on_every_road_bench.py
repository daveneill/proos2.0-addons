"""Deferred tools arrive on every provider road — plan item 7, register 646, G-43.
Run: python3 tests/deferred_tools_arrive_on_every_road_bench.py

On the /v1/responses road the tool list was built ONCE before the round loop, so a
model that called more_tools("diagnostics") was told "loaded" and then sent the same
list again: device_port, recovery_history, the platform's own tools never arrived on
that provider. BEHAVIOUR, driven against the real _chat_openai with the wire faked:
 1. round 1 does not carry device_port (deferred, as designed — register 489)
 2. after the model asks for the diagnostics set, round 2 DOES carry it
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import assist as A  # noqa: E402
PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1; print("PASS  " + name)
    else:
        FAIL.append(name); print("FAIL  " + name + "  wanted %r got %r" % (want, got))


rounds = []


def fake_http(url, payload, headers):
    # RE-PINNED with cause (harness): the list now also carries the provider's own web search tool, which has a type and
    # no name ({"type": "web_search"}) — named by its type here. What is asserted is unchanged.
    rounds.append([t.get("name") or t.get("type") for t in payload.get("tools") or []])
    if len(rounds) == 1:
        return {"output": [{"type": "function_call", "call_id": "c1", "name": "more_tools",
                            "arguments": json.dumps({"set": "diagnostics"})}]}
    return {"output": [{"type": "message", "content": [{"type": "output_text", "text": "done"}]}]}


A._http_json = fake_http


class Client:
    home_id = "h"

    def _req(self, *a, **k):
        return []

    def snapshot(self, ids):
        return {}


runner = A.ToolRunner(Client(), None, None, {"id": "proos-engine", "is_owner": True, "tech": True})
reply, stored = A._chat_openai({"model": "gpt-x", "api_key": "k"}, "sys", [{"role": "user", "content": "hi"}], runner)
check("the conversation ran two rounds", len(rounds), 2)
check("1 · round 1 does not carry device_port (deferred, as designed)", "device_port" in (rounds[0] if rounds else []), False)
check("2 · after more_tools('diagnostics'), round 2 carries device_port", "device_port" in (rounds[1] if len(rounds) > 1 else []), True)
print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

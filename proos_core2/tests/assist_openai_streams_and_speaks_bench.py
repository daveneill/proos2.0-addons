"""IT SAYS SO WHEN IT GOES TO THE WEB, AND IT STARTS TALKING SOONER — register 979.
Run: python3 tests/assist_openai_streams_and_speaks_bench.py

Dave, 24 Oct 2026: "for tasks where it is accessing the web it just needs to be advising or communicating not just
silent for minutes", then "Just do all of them". Measured on his box (977): the cinema question was 17.3 s of silence —
two web searches and a 459-token written answer, on a road (OpenAI) that never streamed. DRIVEN:
 1. the OpenAI stream reader, fed the provider's own events: the answer's words handed out as they arrive; the
    finished response returned in the non-streaming shape (output + usage); nothing handed out once a round asks for
    a tool; a web search STARTING is reported at once, once per search; a failed or unfinished stream raises
 2. the OpenAI road speaks: a web search starting → "Let me look that up." (prerendered, recorded where the page
    watches, handed to on_say for a room mic); a second → "Still looking."; a third → nothing more
 3. the OpenAI road's first sentence starts the voice (the Claude road's register 487, now on this road)
 4. the Claude road hears its own web search start the same way (its server_tool_use block)
 5. a notice is not the news: a short answer after "Let me look that up." is still spoken (chat()'s suppress rule
    counts only the acts' own lines)
 6. one search: the cap is 2 (one, and one retry) on both roads — OpenAI's own max_tool_calls — and the doctrine says
    search once and never for what the house already told it (spelling checks of the prompt, named as such)
"""
from __future__ import annotations

import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_webnotice_")
from proos import assist as A  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  %s\n      wanted %r\n      got    %r" % (name, want, got))


def ev(**k):
    return ("data: " + json.dumps(k)).encode()


DONE = {"output": [{"type": "message", "content": [{"type": "output_text", "text": "Two films. Both are on."}]}],
        "usage": {"input_tokens": 9, "output_tokens": 5}}

# ── 1 · the reader ────────────────────────────────────────────────────────────
seen, webs = [], []
r = A._read_openai_stream([b"event: response.created", ev(type="response.created", response={}),
                           ev(type="response.output_item.added", item={"type": "web_search_call", "id": "ws1"}),
                           ev(type="response.output_item.added", item={"type": "web_search_call", "id": "ws2"}),
                           ev(type="response.output_text.delta", delta="Two films. "),
                           ev(type="response.output_text.delta", delta="Both are on."),
                           ev(type="response.completed", response=DONE)],
                          on_text=seen.append, on_web=lambda: webs.append(1))
check("1 · the words are handed out as they arrive", seen, ["Two films. ", "Two films. Both are on."])
check("  …the finished response comes back in the non-streaming shape", r, DONE)
check("  …each web search is reported as it starts", len(webs), 2)
seen = []
A._read_openai_stream([ev(type="response.output_item.added", item={"type": "function_call", "name": "weather"}),
                       ev(type="response.output_text.delta", delta="Let me check. "),
                       ev(type="response.completed", response={"output": []})], on_text=seen.append)
check("  …nothing is handed out once the round asks for a tool", seen, [])
for name, evs in (("a failed stream raises", [ev(type="response.failed", response={"error": {"message": "x"}})]),
                  ("a stream that ends without its answer raises", [ev(type="response.output_text.delta", delta="a")])):
    try:
        A._read_openai_stream(evs)
        check("  …" + name, "returned", "raised")
    except RuntimeError:
        check("  …" + name, "raised", "raised")
check("  …a stream cut at its cap keeps the whole message",
      A._read_openai_stream([ev(type="response.incomplete", response=DONE)]), DONE)

# ── 2 + 3 · the OpenAI road speaks ───────────────────────────────────────────
PRE = []
A.set_prerender(PRE.append)
A._active_tools = lambda runner: []
A._route_model = lambda model, fast, text: model
SENT = []


def fake_stream(url, payload, headers, on_text=None, on_web=None):
    SENT.append(payload)
    for _ in range(NWEB[0]):
        on_web()
    grown = ""
    for w in "There are two new films this week. Both are on at Hoyts.".split(" "):
        grown += (" " if grown else "") + w
        on_text(grown)
    return {"output": [{"type": "message", "content": [{"type": "output_text",
                                                        "text": "There are two new films this week. Both are on at Hoyts."}]}],
            "usage": {}}


class Runner:
    def __init__(self):
        self.spoken, self.notices, self.web_searches, self.said = [], [], 0, []
        self.on_say = self.said.append
        self.client = self

    def _req(self, *a, **k):
        return {}


A._http_stream_openai = fake_stream
NWEB = [1]
r1 = Runner()
txt, _ = A._chat_openai({"model": "m", "api_key": "k"}, "SYS", [{"role": "user", "content": "cinema"}], r1)
check("2 · a web search starting: the home says so", r1.spoken, ["Let me look that up."])
check("  …its voice started at once", "Let me look that up." in PRE, True)
check("  …handed to the room mic's speaker", r1.said, ["Let me look that up."])
check("  …and recorded as a notice, not news", r1.notices, ["Let me look that up."])
NWEB = [3]
r2 = Runner()
A._chat_openai({"model": "m", "api_key": "k"}, "SYS", [{"role": "user", "content": "cinema"}], r2)
check("  …a second search: still looking; a third: nothing more", r2.spoken, ["Let me look that up.", "Still looking."])
NWEB = [0]
r3 = Runner()
A._chat_openai({"model": "m", "api_key": "k"}, "SYS", [{"role": "user", "content": "lights"}], r3)
check("  …no search, no notice", r3.spoken, [])
check("3 · the first sentence starts the voice on this road", r3.lead, "There are two new films this week.")
check("  …and its audio was started before the answer finished", "There are two new films this week." in PRE, True)

# ── 4 · the Claude road ──────────────────────────────────────────────────────
class FakeHTTP:
    def __init__(self, lines):
        self.lines = lines

    def __enter__(self):
        return iter(self.lines)

    def __exit__(self, *a):
        return False


import urllib.request  # noqa: E402
_real_open = urllib.request.urlopen
urllib.request.urlopen = lambda req, timeout=None: FakeHTTP([
    ev(type="message_start", message={"usage": {}}),
    ev(type="content_block_start", index=0, content_block={"type": "server_tool_use", "name": "web_search", "id": "s"}),
    ev(type="content_block_stop", index=0),
    ev(type="content_block_start", index=1, content_block={"type": "text", "text": ""}),
    ev(type="content_block_delta", index=1, delta={"type": "text_delta", "text": "Found it."}),
    ev(type="message_delta", delta={"stop_reason": "end_turn"})])
hits = []


def ot(s):
    return None


ot.on_web = lambda: hits.append(1)
A._http_stream_claude("https://example.invalid/v1/messages", {}, {}, on_text=ot)
urllib.request.urlopen = _real_open
check("4 · the Claude road hears its web search start", len(hits), 1)

# ── 5 · a notice is not the news ─────────────────────────────────────────────
A.load_config = lambda: {"provider": "openai", "api_key": "k", "model": "m"}


class _C:
    def area_registry(self):
        return []

    def entity_registry(self):
        return []

    def device_registry(self):
        return []

    def snapshot(self, x):
        return {}

    def _req(self, *a, **k):
        return []


class _P:
    def load(self):
        return {"areas": {}}


A._room_contents = lambda *a, **k: None


def short_turn(cfg, system, history, runner):
    A._on_web_search(runner)
    runner.lead = None
    return "Two films.", list(history) + [{"role": "assistant", "content": "Two films."}]


A._chat_openai = short_turn
out = A.chat(_C(), None, _P(), {"id": "u", "is_owner": True}, "what's on at the cinema this week")
check("5 · a short answer after the notice is still spoken", (out.get("reply"), out.get("speak_suppress")),
      ("Two films.", False))
check("  …and the page is told the notice was already said", out.get("spoken_already"), ["Let me look that up."])

# ── 6 · one search ───────────────────────────────────────────────────────────
check("6 · the cap is one search and one retry", A._WEB_MAX_USES, 2)
check("  …OpenAI is sent its own cap on the web", SENT[0].get("max_tool_calls"), 2)
doc = A._system_doctrine({"id": "u", "is_owner": True}, "Home", False)
check("  …the doctrine says search once (spelling check)", "ONE SEARCH" in doc, True)
check("  …and never for what the house already told it (spelling check)", "the weather tool IS the forecast" in doc, True)
check("  …and that answers are heard: two or three short sentences (spelling check)", "two or three short" in doc, True)

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

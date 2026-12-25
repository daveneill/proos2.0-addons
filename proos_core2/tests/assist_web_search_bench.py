"""ASSIST SEARCHES THE WEB AS STANDARD — the providers' own search, switched on.
Run: python3 tests/assist_web_search_bench.py

Register 970mm, 23 Oct 2026. Dave: "lets setup the web search as standard … not just be linked to a particular
phrase … when AI used it should link to it if it's asking". The platform rule (18 Sep): Anthropic's server tool
web_search_20250305 and OpenAI's Responses tool web_search do the searching; ProOS switches them on, gives them the
home's country and time zone, caps the searches per answer, and hands the cited pages back with the reply.

DRIVEN (the real _chat_claude, _chat_openai and _http_stream_claude; the wire faked):
 1. Claude: the web search server tool rides first in every request, capped, with the home's country + time zone
 2. Claude: a turn the provider pauses mid search (stop_reason pause_turn) is sent back and carries on — the pause
    is never returned as the answer, and no cache marker is put on the provider's own blocks
 3. Claude: the search blocks stay in the stored conversation; the cited pages come back as sources
 4. the stream keeps a citation on the text it belongs to (citations_delta)
 5. OpenAI (Dave's box): the web_search tool rides LAST (the function tools stay first), with the location;
    url_citation annotations come back as sources
 6. "web_search": false in the config switches it off on both roads; a home whose config cannot be read still
    searches, just without a location
 7. the doctrine tells the model the web is for any turn, that a web claim is never acted on without a yes, and
    that recommendations are personal (memory first, learned after)
"""
from __future__ import annotations

import copy
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_web_")

from proos import assist as A  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  %s  wanted %r got %r" % (name, want, got))


class Client:
    def __init__(self, cfg):
        self.cfg = cfg

    def _req(self, method, path, body=None):
        return self.cfg if path == "/api/config" else []


class Runner:
    def __init__(self, cfg=None):
        self.client = Client(cfg if cfg is not None else {"country": "AU", "time_zone": "Australia/Melbourne"})
        self.ran = []
        self.lead = self.timing = None
        self.sources = []

    def run(self, name, args):
        self.ran.append(name)
        return {"ok": True}


A._active_tools = lambda runner: [{"name": "room_status", "description": "d",
                                   "input_schema": {"type": "object", "properties": {}}}]
A._run_calls = lambda runner, calls: [runner.run(c.get("name"), c.get("input")) for c in calls]
A._fire_prerender = lambda t: None

# ── 1-3 · Claude ─────────────────────────────────────────────────────────────
SENT = []
SEARCH = [{"type": "server_tool_use", "id": "srvtoolu_1", "name": "web_search",
           "input": {"query": "new crime drama Netflix Australia"}},
          {"type": "web_search_tool_result", "tool_use_id": "srvtoolu_1",
           "content": [{"type": "web_search_result", "url": "https://example.com/a", "title": "A",
                        "encrypted_content": "xx"}]}]


def fake_stream(url, payload, headers, on_text=None):
    SENT.append(copy.deepcopy(payload))
    if len(SENT) == 1:
        return {"content": copy.deepcopy(SEARCH), "stop_reason": "pause_turn", "usage": {}}
    return {"content": [{"type": "text", "text": "Try Dark Waters — it's new this week.",
                         "citations": [{"type": "web_search_result_location", "url": "https://example.com/a",
                                        "title": "New on Netflix", "cited_text": "x"}]}],
            "stop_reason": "end_turn", "usage": {}}


A._http_stream_claude = fake_stream
A._WEB_LOC.clear()
r = Runner()
reply, stored = A._chat_claude({"model": "claude-x", "api_key": "k"}, "doctrine", "ctx",
                               [{"role": "user", "content": "find me something to watch"}], r)
t0 = (SENT[0]["tools"] or [{}])[0] if SENT else {}
check("1 · Claude: the web search tool rides first, capped, with the home's country and time zone",
      (t0.get("type"), t0.get("name"), t0.get("max_uses"), t0.get("user_location")),
      # RE-PINNED, register 979: the cap is 2 (one search and one retry — Dave, 24 Oct: one search, not several)
      ("web_search_20250305", "web_search", 2, {"country": "AU", "timezone": "Australia/Melbourne", "type": "approximate"}))
check("  …and the home's own tools are still there, the last one cache-marked",
      [t.get("name") for t in SENT[0]["tools"]][1:] == ["room_status"]
      and "cache_control" in SENT[0]["tools"][-1])
check("2 · a paused search is sent back and carries on (two requests), never returned as the answer",
      (len(SENT), reply), (2, "Try Dark Waters — it's new this week."))
last2 = SENT[1]["messages"][-1] if len(SENT) > 1 else {}
check("  …the second request ends on the provider's own paused message, with no cache marker put on it",
      last2.get("role") == "assistant" and not any("cache_control" in b for b in last2.get("content") or []))
check("3 · the search blocks stay in the stored conversation",
      [b.get("type") for m in stored if m.get("role") == "assistant" for b in m.get("content") or []][:2],
      ["server_tool_use", "web_search_tool_result"])
check("  …and the cited page comes back as a source", r.sources,
      [{"url": "https://example.com/a", "title": "New on Netflix"}])
check("  …the stored conversation is whole by the pairing rule (nothing cut)", len(A._safe_trim(stored, 50)), len(stored))

# ── 4 · the stream keeps a citation with its text ────────────────────────────


class _Resp:
    def __init__(self, b):
        self.b = b

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def __iter__(self):
        return iter([ln + b"\n" for ln in self.b.split(b"\n")])


EV = [{"type": "message_start", "message": {"usage": {}}},
      {"type": "content_block_start", "index": 0, "content_block": {"type": "server_tool_use", "id": "s1",
                                                                    "name": "web_search", "input": {}}},
      {"type": "content_block_delta", "index": 0, "delta": {"type": "input_json_delta", "partial_json": '{"query":"x"}'}},
      {"type": "content_block_stop", "index": 0},
      {"type": "content_block_start", "index": 1, "content_block": {"type": "text", "text": ""}},
      {"type": "content_block_delta", "index": 1, "delta": {"type": "citations_delta",
                                                             "citation": {"url": "https://e.org", "title": "E"}}},
      {"type": "content_block_delta", "index": 1, "delta": {"type": "text_delta", "text": "Sunset is 7:52."}},
      {"type": "content_block_stop", "index": 1},
      {"type": "message_delta", "delta": {"stop_reason": "end_turn"}, "usage": {}}]
import importlib  # noqa: E402
B = importlib.reload(A)          # the real stream reader (A's was faked above)
B.urllib.request.urlopen = lambda req, timeout=None: _Resp(
    b"\n".join(b"data: " + json.dumps(e).encode() for e in EV))
R4 = B._http_stream_claude("https://x/y", {"model": "m"}, {})
c = R4.get("content") or [{}, {}]
check("4 · the stream keeps the search call's query and the citation on its text",
      (c[0].get("input"), c[1].get("citations"), c[1].get("text")),
      ({"query": "x"}, [{"url": "https://e.org", "title": "E"}], "Sunset is 7:52."))
A = B
A._active_tools = lambda runner: [{"name": "room_status", "description": "d",
                                   "input_schema": {"type": "object", "properties": {}}}]

# ── 5 · OpenAI (Dave's box) ──────────────────────────────────────────────────
OSENT = []


def fake_http(url, payload, headers):
    OSENT.append(copy.deepcopy(payload))
    return {"output": [{"type": "web_search_call", "id": "ws_1", "status": "completed",
                        "action": {"type": "search", "queries": ["sunset melbourne"]}},
                       {"type": "message", "content": [{"type": "output_text", "text": "Sunset is 7:52 pm.",
                                                        "annotations": [{"type": "url_citation",
                                                                         "url": "https://bom.gov.au/x",
                                                                         "title": "Bureau of Meteorology",
                                                                         "start_index": 0, "end_index": 5}]}]}]}


A._http_json = fake_http
A._WEB_LOC.clear()
ro = Runner()
txt, _st = A._chat_openai({"model": "gpt-x", "api_key": "k"}, "sys", [{"role": "user", "content": "sunset?"}], ro)
ot = OSENT[0]["tools"] if OSENT else []
check("5 · OpenAI: the function tools stay first and web_search rides last, with the location",
      ([t.get("type") for t in ot], (ot[-1] if ot else {}).get("user_location")),
      (["function", "web_search"], {"country": "AU", "timezone": "Australia/Melbourne", "type": "approximate"}))
check("  …the answer is the provider's text and the cited page comes back as a source",
      (txt, ro.sources), ("Sunset is 7:52 pm.", [{"url": "https://bom.gov.au/x", "title": "Bureau of Meteorology"}]))

# ── 6 · off switch, and a home whose config cannot be read ──────────────────
OSENT.clear()
A._chat_openai({"model": "gpt-x", "api_key": "k", "web_search": False}, "sys", [{"role": "user", "content": "hi"}], Runner())
check("6 · \"web_search\": false switches it off (OpenAI)", [t.get("type") for t in OSENT[0]["tools"]], ["function"])
check("  …and off on Claude", [t.get("type") for t in A._with_web(A._claude_tools(Runner()), Runner(), {"web_search": False})], [None])
A._WEB_LOC.clear()
check("  …a config that cannot be read: still searches, no location sent",
      A._web_tool_claude(Runner(cfg=[])), {"type": "web_search_20250305", "name": "web_search", "max_uses": 2})   # register 979

# ── 8 · an inline link in the answer becomes the site's name; the address joins the sources ───────────────
r8 = Runner()
t8 = A._unlink(r8, "Sunset is at 7:45 pm AEDT, according to Time and Date. ([timeanddate.com](https://www.timeanddate.com/sun/australia/melbourne))")
check("8 · an inline link becomes the site's name, never an address read aloud (seen on Dave's box, ChatGPT)",
      (t8, A._unlink(Runner(), "See [the Bureau](https://bom.gov.au/x) for more.")),
      ("Sunset is at 7:45 pm AEDT, according to Time and Date.", "See the Bureau for more."))
check("  …and the address joins the sources under the reply", r8.sources,
      [{"url": "https://www.timeanddate.com/sun/australia/melbourne", "title": "timeanddate.com"}])
check("  …plain text is untouched", A._unlink(Runner(), "Office, Triple M."), "Office, Triple M.")

# ── 7 · the doctrine (a wording check — named as one) ───────────────────────
D = A._system_doctrine({"id": "x", "is_owner": True}, "Home", False)
check("7 · wording: the web is for any turn, a web claim is never acted on without a yes, recommendations are personal",
      all(w in D for w in ("THE WEB IS YOURS TOO", "never act on the home from it without the person's",
                           "memory_get", "learned=true", "Never buy, rent or sign in")))

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

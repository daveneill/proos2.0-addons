"""Assist uses the HA MCP — a mirror, tiered by the server's own
testimony. Run: python3 tests/assist_mcp_mirror_bench.py

DAVE'S RULING (16 Aug 2026): "Our Assist should be using the HA MCP,
same as you — again, it should be a mirror." His scope ruling (tiered
mirror): the Developer receives everything; installer and tech receive
the tools the SERVER marks read-only (the diagnosing power a Developer
session just used on his own box); a homeowner receives none — the
railed ProOS tools remain their surface. The read/act split rides the
server's OWN readOnlyHint annotation — no name rules of ours — and a
tool with NO annotation is an ACT, fail-closed.

DRIVEN — the real client protocol and the real tool plumbing:
 1. the client speaks MCP: initialize (session id echoed), initialized,
    tools/list (cursor-paginated), tools/call — against a fake server
 2. an SSE-framed response is read the same as plain JSON
 3. the offer is TIERED: homeowner none · installer/tech reads only ·
    Developer everything
 4. an unannotated tool is an ACT (fail-closed) — offered only to the
    Developer
 5. dispatch enforces the tier AGAIN: an installer calling an act by
    name is refused even though it was never offered
 6. mirror calls are traced (kind from the server's testimony) and an
    act is audited like a ProOS act
 7. the mirror down mid-turn answers an error, never a crash
 8. discovery keeps ONLY an endpoint that answers the handshake, and
    remembers it
"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
_DATA = tempfile.mkdtemp(prefix="proos_amm_")
os.environ["PROOS_DATA_DIR"] = _DATA

from proos import assist as _assist                              # noqa: E402
from proos import ha_mcp as _hm                                  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


TOOLSET = [
    {"name": "ha_search", "description": "find things",
     "inputSchema": {"type": "object", "properties": {}},
     "annotations": {"readOnlyHint": True}},
    {"name": "ha_get_state", "description": "read a state",
     "inputSchema": {"type": "object", "properties": {}},
     "annotations": {"readOnlyHint": True}},
    {"name": "ha_call_service", "description": "act on the home",
     "inputSchema": {"type": "object", "properties": {}},
     "annotations": {"readOnlyHint": False}},
    {"name": "ha_mystery", "description": "no annotation at all",
     "inputSchema": {"type": "object", "properties": {}}},
]


class FakeServer:
    """Speaks just enough MCP; page 1 carries two tools, page 2 the rest."""

    def __init__(self, sse=False, dead=False):
        self.sse, self.dead, self.calls = sse, dead, []

    def http(self, url, payload, headers):
        self.calls.append((url, payload.get("method"),
                           dict(headers or {})))
        if self.dead:
            raise OSError("connection refused")
        mid = payload.get("id")
        method = payload.get("method")
        if method == "initialize":
            body = {"jsonrpc": "2.0", "id": mid,
                    "result": {"capabilities": {}, "serverInfo": {}}}
            return ({"Mcp-Session-Id": "sess-1"}, "application/json",
                    json.dumps(body).encode())
        if method == "notifications/initialized":
            return ({}, "application/json", b"")
        if method == "tools/list":
            cur = (payload.get("params") or {}).get("cursor")
            if cur == "p2":
                res = {"tools": TOOLSET[2:]}
            else:
                res = {"tools": TOOLSET[:2], "nextCursor": "p2"}
            body = {"jsonrpc": "2.0", "id": mid, "result": res}
        elif method == "tools/call":
            nm = (payload.get("params") or {}).get("name")
            body = {"jsonrpc": "2.0", "id": mid, "result": {
                "content": [{"type": "text",
                             "text": json.dumps({"answered": nm})}]}}
        else:
            body = {"jsonrpc": "2.0", "id": mid,
                    "error": {"message": "unknown"}}
        if self.sse:
            raw = ("event: message\ndata: %s\n\n" % json.dumps(body)).encode()
            return ({}, "text/event-stream", raw)
        return ({}, "application/json", json.dumps(body).encode())


# 1 · the protocol
srv = FakeServer()
c = _hm.HaMcp("http://box:9583/secret/mcp", http=srv.http)
c.connect()
tools = c.tools()
check("initialize + initialized + paginated tools/list",
      ([m for _, m, _ in srv.calls],
       [t["name"] for t in tools]),
      (["initialize", "notifications/initialized", "tools/list",
        "tools/list"],
       ["ha_search", "ha_get_state", "ha_call_service", "ha_mystery"]))
check("  …the session id is echoed on later calls",
      srv.calls[-1][2].get("Mcp-Session-Id"), "sess-1")
check("  …the server's testimony is carried, absent = act (fail-closed)",
      [t["read_only"] for t in tools], [True, True, False, False])

# 2 · SSE framing reads the same
s2 = FakeServer(sse=True)
c2 = _hm.HaMcp("http://box:9583/secret/mcp", http=s2.http)
c2.connect()
check("an SSE-framed response reads the same as plain JSON",
      [t["name"] for t in c2.tools()][:1], ["ha_search"])

# 3-4 · the tiered offer
def runner_for(user):
    r = object.__new__(_assist.ToolRunner)
    r.user = user
    r.actions, r.trace = [], []
    r.mcp, r._mcp_cache = c, None
    r.project = None
    r.home_domains = lambda: set()
    return r


def offered(user):
    r = runner_for(user)
    # RE-PINNED WITH CAUSE, REGISTER 489. The tool list is handed over in TWO
    # TIERS now: the everyday surface always, the specialist sets (including
    # the platform mirror, the biggest block of all) one ask away via
    # more_tools. THE TIER RULES THIS BENCH EXISTS FOR ARE UNTOUCHED -- a tier
    # gate is about PERMISSION and deferring is about SPEED -- so every set is
    # opened before the question is asked, which is exactly the state the model
    # is in the moment it asks for them. That the sets are NOT carried up front
    # is pinned on its own, in assist_tools_two_tiers_bench.
    if hasattr(_assist, "_TOOL_GROUPS"):
        r.opened_tools = set(_assist._TOOL_GROUPS)
    return [t["name"] for t in _assist._active_tools(r)
            if t["name"].startswith("ha_")]


check("a HOMEOWNER is offered none — the railed tools are their surface",
      offered({"id": "h"}), [])
check("an INSTALLER/TECH is offered the reads alone",
      offered({"id": "i", "is_admin": True}), ["ha_search", "ha_get_state"])
check("the DEVELOPER is offered everything",
      offered({"id": "o", "is_owner": True, "is_admin": True}),
      ["ha_search", "ha_get_state", "ha_call_service", "ha_mystery"])

# ── RULING B (18 Aug 2026): installer/tech also get the acts the SERVER
# itself marks non-destructive. Nothing here is a list of tool names.
SAFE = dict(TOOLSET[2])          # ha_call_service, but vouched for
SAFE["annotations"] = {"readOnlyHint": False, "destructiveHint": False}
TOOLSET.append(SAFE | {"name": "ha_safe_act"})
c2 = _hm.HaMcp("http://box:9583/secret/mcp", http=FakeServer().http)
c2.connect()
c2.tools(force=True)


def offered2(user):
    r = runner_for(user)
    r.mcp, r._mcp_cache = c2, None
    # RE-PINNED WITH CAUSE, REGISTER 489. The tool list is handed over in TWO
    # TIERS now: the everyday surface always, the specialist sets (including
    # the platform mirror, the biggest block of all) one ask away via
    # more_tools. THE TIER RULES THIS BENCH EXISTS FOR ARE UNTOUCHED -- a tier
    # gate is about PERMISSION and deferring is about SPEED -- so every set is
    # opened before the question is asked, which is exactly the state the model
    # is in the moment it asks for them. That the sets are NOT carried up front
    # is pinned on its own, in assist_tools_two_tiers_bench.
    if hasattr(_assist, "_TOOL_GROUPS"):
        r.opened_tools = set(_assist._TOOL_GROUPS)
    return [t["name"] for t in _assist._active_tools(r)
            if t["name"].startswith("ha_")]


check("an installer IS offered an act the server vouches is non-destructive",
      "ha_safe_act" in offered2({"id": "i", "is_admin": True}), True)
check("  …but NOT one the server calls destructive",
      "ha_call_service" in offered2({"id": "i", "is_admin": True}), False)
check("  …nor one whose destructiveness the server never states "
      "(fail closed)",
      "ha_mystery" in offered2({"id": "i", "is_admin": True}), False)
# The census counts what the server STATES — of these five, only
# ha_safe_act carries a destructiveHint at all. (My first pin guessed 4
# stated; the code was right and the pin was wrong — corrected here.)
check("the census states what the server actually published",
      (c2.census.get("tools"), c2.census.get("read_only_stated"),
       c2.census.get("destructive_stated"), c2.census.get("safe_acts")),
      (5, 4, 1, 1))

# 5-6 · dispatch enforces the tier again; calls are traced and audited
ri = runner_for({"id": "i", "name": "Installer", "is_admin": True})
out = ri.run("ha_call_service", {"entity_id": "lock.front"})
check("an installer calling an ACT by name is refused at dispatch",
      "not at this access level" in str(out.get("error")), True)
check("  …and the refusal is traced as the act it tried to be",
      ri.trace[-1:], [{"tool": "ha_call_service", "kind": "act",
                       "target": "lock.front", "error": True}])
out = ri.run("ha_search", {})
check("an installer's READ answers through the mirror",
      out, {"answered": "ha_search"})
# DAVE'S 1a RULING (23 Aug 2026, reg 266): the TECH tier holds the
# platform's acts — the factory test needs a tech commissioning through
# the mirror — while the installer above stays exactly as before.
rt = runner_for({"id": "t", "name": "Tech", "is_admin": True, "tech": True})
out = rt.run("ha_call_service", {"entity_id": "light.desk"})
check("a tech calling an ACT passes dispatch (Dave's 1a ruling)",
      out, {"answered": "ha_call_service"})
ro = runner_for({"id": "o", "name": "Dev", "is_owner": True})
out = ro.run("ha_call_service", {"entity_id": "lock.front"})
check("the Developer's act answers — and is AUDITED like a ProOS act",
      (out, [a.get("tool") for a in ro.actions]),
      ({"answered": "ha_call_service"}, ["ha_call_service"]))

# 7 · the mirror down mid-turn is an error, never a crash
dead = FakeServer(dead=True)
cdead = _hm.HaMcp("http://box:9583/secret/mcp", http=dead.http)
cdead._tools = list(tools)          # listed earlier; the socket died since
rd = runner_for({"id": "o", "is_owner": True})
rd.mcp = cdead
out = rd.run("ha_search", {})
check("the mirror down mid-turn answers an error, never a crash",
      "error" in out, True)

# 8 · discovery keeps only what ANSWERS — and the answering endpoint is
# DELIBERATELY NOT the first candidate probed (a mutation survived when
# it was: skipping the handshake still won by luck of ordering)
good = FakeServer()


def fake_http(url, payload, headers):
    if url == "http://box:9583/private":       # candidate #2, the real one
        return good.http(url, payload, headers)
    raise OSError("connection refused")


def sv_get(path):
    if path == "/addons":
        return {"addons": [
            {"slug": "aaaa_ha_mcp", "state": "started"},
            {"slug": "bbbb_other", "state": "started"}]}
    if path == "/addons/aaaa_ha_mcp/info":
        return {"ip_address": "box", "network": {"9583/tcp": 9583},
                "options": {"secret_path": "/private"}}
    raise RuntimeError("unexpected " + path)


cli = _hm.discover(sv_get, http=fake_http)
check("discovery keeps ONLY an endpoint that answers the handshake",
      cli.base_url, "http://box:9583/private")
# RE-PINNED 13 Sep 2026 (register 439): the endpoint that answered is held in
# THIS PROCESS only — nothing is written to disk. A restart asks the
# Supervisor again; a failed call forgets it.
check("  …and holds it in process for next time — never on disk",
      (_hm._conn_load(), os.path.exists(os.path.join(_DATA, "mcp_conn.json"))),
      ({"url": "http://box:9583/private"}, False))
_hm.forget()
check("  …and a failed call forgets it", _hm._conn_load(), {})

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

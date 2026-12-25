"""TALK LIVE IS FOR EVERYONE IN THE HOME, AND SWITCHABLE — and the tool route checks the person — register 1153.
Run: python3 tests/realtime_is_for_everyone_switchable_bench.py

Dave 1 Nov 18:41: "its a bit useless if it does not work for homeowner as that what is meant for"; ruling: everyone,
switchable (the installer can turn it off for the home or one person).

DRIVEN: the real proos/realtime.py and assist.save_config/status with a temporary data folder.
  1. a signed-in homeowner may use Talk Live by default; nobody signed in may not
  2. the installer turns it off for the HOME → refused in words; on again → allowed
  3. the installer turns it off for ONE PERSON → that person refused, the others not
  4. a home not on OpenAI, or without its key, is refused in words
  5. THE TOOL ROUTE CHECKS THE PERSON: a tool outside this person's own list is refused before anything runs; one inside
     it runs through ToolRunner.run
  6. the switches are saved in assist.json and shown to the tech (status full), never to the homeowner (status plain)
"""
import os
import sys
import tempfile

os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_rte_")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import realtime as RT, assist as A  # noqa: E402

A._CFG_PATH = os.path.join(os.environ["PROOS_DATA_DIR"], "assist.json")
passed = failed = 0


def ok(c, m):
    global passed, failed
    if c:
        passed += 1
        print("  ok  " + m)
    else:
        failed += 1
        print("  FAIL " + m)


A.save_config({"provider": "openai", "model": "gpt-6-astra", "api_key": "sk-test"})
bec = {"id": "u_bec", "name": "Bec", "is_owner": False}
dave = {"id": "u_dave", "name": "Dave", "is_owner": True}
ok(RT.available_for(A.load_config(), bec) == (True, "") and RT.available_for(A.load_config(), {})[0] is False,
   "1 · a homeowner may talk Live by default; nobody signed in may not")
A.save_config({"realtime_enabled": False})
r = RT.available_for(A.load_config(), bec)
ok(r[0] is False and "turned off for this home" in r[1], "2 · off for the home → refused in words (%s)" % r[1])
A.save_config({"realtime_enabled": True})
ok(RT.available_for(A.load_config(), bec)[0] is True, "  …on again → allowed")
A.save_config({"realtime_off_for": ["u_bec"]})
r = RT.available_for(A.load_config(), bec)
ok(r[0] is False and "turned off for you" in r[1] and RT.available_for(A.load_config(), dave)[0] is True,
   "3 · off for ONE person → that person refused, the others not")
ok(RT.available_for({"provider": "claude", "api_key": "x"}, dave)[0] is False
   and "OpenAI" in RT.available_for({"provider": "openai"}, dave)[1], "4 · not OpenAI, or no key → refused in words")


class Runner:
    def __init__(self):
        self.ran = []

    def run(self, name, args):
        self.ran.append(name)
        return {"ok": True}


rn = Runner()
out = RT.run_tool(rn, "ha_call_service", "{}", allowed={"device_control", "get_states"})
ok(out.get("error") == "that tool is not available to you" and rn.ran == [],
   "5 · a tool outside this person's list is refused before anything runs")
out = RT.run_tool(rn, "device_control", "{}", allowed={"device_control", "get_states"})
ok(out.get("ok") and rn.ran == ["device_control"], "  …one inside it runs through ToolRunner.run")
full, plain = A.status(full=True), A.status(full=False)
ok(full.get("realtime_enabled") is True and full.get("realtime_off_for") == ["u_bec"] and "realtime_off_for" not in plain,
   "6 · the switches are saved and shown to the tech, not to the homeowner")

# REGISTER 1159 — the web in Talk Live: the provider's own search (the one typed Assist uses), answered by Core.
SENT = []


def post(url, body, hdr):
    SENT.append((url, body, hdr))
    return {"output": [{"type": "web_search_call"},
                       {"type": "message", "content": [{"type": "output_text", "text": "The current president is X.",
                                                        "annotations": [{"type": "url_citation", "url": "https://example.gov/p",
                                                                         "title": "Office"}]}]}]}


A._web_location = lambda runner: {"country": "AU", "timezone": "Australia/Melbourne"}
cfg = A.load_config()
out = RT.web_lookup(A, cfg, rn, "who is the current US president", post=post)
url, body, hdr = SENT[-1]
ok(url == A._OPENAI_RESPONSES and body["tools"][0]["type"] == "web_search" and body["tools"][0].get("user_location", {}).get("country") == "AU"
   and "who is the current US president" in body["input"] and hdr.get("Authorization") == "Bearer sk-test",
   "7 · web_search is the provider's OWN search (Responses + web_search, the home's country), with the home's key, from Core")
ok(out.get("answer") == "The current president is X." and out.get("sources") == [{"title": "Office", "url": "https://example.gov/p"}]
   and "not a reading" in out.get("note", ""), "  …it hands back a short answer and its sources, marked as someone else's claim")

off = RT.web_lookup(A, dict(cfg, web_search=False), rn, "x", post=post)
ok(off.get("error") == "web search is turned off for this home", "8 · the installer's web switch is honoured")
A._http_json = post                                              # the provider stood in for the route's call too
out2 = RT.run_tool(rn, "web_search", '{"query":"who is president"}', allowed={"web_search"}, assist_mod=A, cfg=cfg)
ok(out2.get("answer") and rn.ran == ["device_control"], "  …and the tool route answers web_search through Core, never through the house runner")

print("\n%d checks passed, %d failed" % (passed, failed))
sys.exit(1 if failed else 0)

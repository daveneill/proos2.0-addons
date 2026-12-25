"""A GOOGLE NEST ACCOUNT IS LINKED THROUGH PROOS CONNECT — register 1626, Connect's side (2 Dec 2026).
Run: python3 tests/a_nest_account_is_linked_through_connect_bench.py

Dave 2 Dec 2026 10:17: "build and integration for Nest Thermostats that connects like the Control4 integration does where it
just has account linking like when you add a spotify account through web adresses etc the native nest integration is shocking";
10:21 to the plan (ProOS's own Google project, one "Link Google account", ProOS Connect's cloud for the sign-in hand-off): "yes
go with 1." The pattern is register 1347's: ProOS's keys live on Connect, not on any box; the homeowner's own sign-in stays on
their box.

DRIVEN — the real Connect relay (connect/relay/relay.py + gateway.py + nestlink.py) over real HTTP, Google stood in:
 1. nothing works until all three of ProOS's Google values are on Connect, and a box is told so in plain words
 2. start: an approved box is given Google's own sign-in address — ProOS's project and client, Connect's one return address,
    offline access asked for, and a one-time word no one could guess; the client SECRET is nowhere in it
 3. Google sends the person back to Connect with a code: Connect trades it WITH the secret, and the person sees a plain page
 4. claim: only the box that started it gets the home's sign-in, ONCE; another box, a second ask, a made-up word get nothing
 5. a person who says no at Google, a code Google refuses, a stale word: said, and nothing is kept
 6. token: a box's stored sign-in is traded for a short-lived pass with the secret put in HERE; Google's refusal is passed on
 7. an unknown box, a pending box and a suspended home get none of it
 8. the admin page shows the three values as Set / Not Set, never a character of one, and shows the return address to give Google
 9. the secret, a code or a sign-in is never in an address, a page, or the record Connect keeps on disk
"""
import json
import os
import sys
import tempfile
import threading
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
_D = tempfile.mkdtemp(prefix="proos_nest_")
os.environ["PROOS_CONNECT_DIR"] = os.path.join(_D, "connect")
os.environ["PROOS_CONNECT_HOMES"] = os.path.join(_D, "pub", "homes.caddy")
import importlib.util                                                # noqa: E402

RELAY_DIR = os.path.join(HERE, "..", "..", "connect", "relay")
sys.path.insert(0, RELAY_DIR)
_spec = importlib.util.spec_from_file_location("relay", os.path.join(RELAY_DIR, "relay.py"))
relay = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(relay)
G = relay.gateway
N = relay.nestlink

passed = failed = 0


def ok(c, m):
    global passed, failed
    if c:
        passed += 1
        print("  ok  " + m)
    else:
        failed += 1
        print("  FAIL " + m)


relay.publish_homes = lambda st=None: "skipped"
srv = relay.ThreadingHTTPServer(("127.0.0.1", 0), relay.H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
B = "http://127.0.0.1:%d" % srv.server_address[1]
st = relay.load()
for bid, status, plan in (("px-good", "approved", "active"), ("px-other", "approved", "active"),
                          ("px-wait", "pending", "trial"), ("px-off", "approved", "suspended")):
    st["boxes"][bid] = {"secret_hash": relay._h("s-" + bid), "status": status, "plan": plan, "name": bid}
relay.save(st)


def call(method, path, body=None, box="px-good", raw=False):
    h = {"Content-Type": "application/json"}
    if box:
        h.update({"X-ProOS-Box": box, "Authorization": "Bearer s-" + box})
    req = urllib.request.Request(B + path, data=json.dumps(body).encode() if body is not None else None, method=method, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            data = r.read()
            return r.status, (data.decode() if raw else json.loads(data or b"{}"))
    except urllib.error.HTTPError as e:
        data = e.read()
        return e.code, (data.decode() if raw else json.loads(data or b"{}"))


CID, SECRET, PROJ = "1234-abc.apps.googleusercontent.com", "GOCSPX-very-SECRET-value", "32c4c2bc-fe0d-461b-b51c-f3885afff2f0"
REFRESH, ACCESS = "1//refresh-SIGNIN-of-the-home", "ya29.short-lived-PASS"
GOOGLE = {"calls": [], "answer": None}


def fake_google(form):
    GOOGLE["calls"].append(dict(form))
    return GOOGLE["answer"]


N.POST = fake_google

# 1 · not set up
c, d = call("POST", "/v1/nest/start", {})
ok(c == 503 and "not set up" in d.get("error", ""), "1 · no Google values on Connect: a box is told Nest is not set up on ProOS Connect yet")
st = relay.load(); st["keys"] = {"google_client_id": CID, "google_client_secret": SECRET}; relay.save(st)
c, d = call("POST", "/v1/nest/start", {})
ok(c == 503, "1 · two of the three is still not set up")
ok(G.ready(st["keys"]).get("nest") is False, "1 · …and the fleet answer says nest is not ready")
st = relay.load(); st["keys"]["nest_project_id"] = PROJ; relay.save(st)
ok(G.ready(relay.load()["keys"]).get("nest") is True, "1 · all three in: ready")

# 2 · start
c, d = call("POST", "/v1/nest/start", {})
u = urllib.parse.urlparse(d.get("url", "")); q = dict(urllib.parse.parse_qsl(u.query))
RET = "https://%s/connect/nest/callback" % relay.PUBLIC_HOST
ok(c == 200 and u.netloc == "nestservices.google.com" and u.path == "/partnerconnections/%s/auth" % PROJ,
   "2 · start gives Google's own sign-in address for ProOS's project")
ok(q.get("client_id") == CID and q.get("redirect_uri") == RET and q.get("response_type") == "code"
   and q.get("scope") == "https://www.googleapis.com/auth/sdm.service", "2 · …ProOS's client, Connect's one return address, the thermostat permission only")
ok(q.get("access_type") == "offline" and q.get("prompt") == "consent", "2 · …asking for a sign-in that lasts")
state = q.get("state", "")
ok(len(state) >= 40 and d.get("state") == state, "2 · …and a one-time word no one could guess")
ok(SECRET not in d.get("url", "") and SECRET not in json.dumps(d), "2 · the client secret is nowhere in what the box is given")
c2, d2 = call("POST", "/v1/nest/start", {})
ok(d2.get("state") != state, "2 · every start has its own word")
c, d = call("POST", "/v1/nest/claim", {"state": state})
ok(c == 200 and d == {"status": "waiting"}, "2 · before the person has signed in, a claim says waiting")

# 3 · Google sends the person back
GOOGLE["answer"] = (200, {"access_token": ACCESS, "refresh_token": REFRESH, "expires_in": 3599})
c, page = call("GET", "/connect/nest/callback?code=4/CODE-from-google&state=" + state, box=None, raw=True)
g = GOOGLE["calls"][-1]
ok(c == 200 and "Linked" in page and "ProOS" in page, "3 · the person sees a plain page: linked, go back to ProOS")
ok(g.get("code") == "4/CODE-from-google" and g.get("client_id") == CID and g.get("client_secret") == SECRET
   and g.get("grant_type") == "authorization_code" and g.get("redirect_uri") == RET, "3 · Connect traded the code with Google, the secret put in here")
ok(REFRESH not in page and ACCESS not in page and SECRET not in page and "CODE-from-google" not in page, "3 · the page carries no code, sign-in or secret")
ok("Home Assistant" not in page and "Google Cloud" not in page, "3 · …and names nothing but ProOS and Google")

# 4 · claim
c, d = call("POST", "/v1/nest/claim", {"state": state}, box="px-other")
ok(c == 200 and d == {"status": "unknown"}, "4 · another box asking with the same word gets nothing")
c, d = call("POST", "/v1/nest/claim", {"state": state})
ok(c == 200 and d.get("status") == "linked" and d.get("refresh_token") == REFRESH and d.get("project_id") == PROJ,
   "4 · the box that started it gets the home's sign-in and the project")
ok(SECRET not in json.dumps(d) and "client_secret" not in d, "4 · …never the secret")
c, d = call("POST", "/v1/nest/claim", {"state": state})
ok(d == {"status": "unknown"}, "4 · a second ask gets nothing — it is handed over once")
c, d = call("POST", "/v1/nest/claim", {"state": "made-up"})
ok(d == {"status": "unknown"}, "4 · a made-up word gets nothing")

# 5 · refusals
s2 = d2["state"]
c, page = call("GET", "/connect/nest/callback?error=access_denied&state=" + s2, box=None, raw=True)
ok(c == 200 and "Not Linked" in page, "5 · the person said no at Google: the page says not linked")
c, d = call("POST", "/v1/nest/claim", {"state": s2})
ok(d.get("status") == "failed" and "declined" in d.get("why", ""), "5 · …and the box is told it was declined")
c3, d3 = call("POST", "/v1/nest/start", {}); s3 = d3["state"]
GOOGLE["answer"] = (400, {"error": "invalid_grant", "error_description": "Bad Request"})
c, page = call("GET", "/connect/nest/callback?code=bad&state=" + s3, box=None, raw=True)
c, d = call("POST", "/v1/nest/claim", {"state": s3})
ok("Not Linked" in page and d.get("status") == "failed" and "invalid_grant" in d.get("why", ""), "5 · a code Google refuses: said, in Google's own word")
c4, d4 = call("POST", "/v1/nest/start", {}); s4 = d4["state"]
GOOGLE["answer"] = (200, {"access_token": ACCESS, "expires_in": 3599})
call("GET", "/connect/nest/callback?code=x&state=" + s4, box=None, raw=True)
c, d = call("POST", "/v1/nest/claim", {"state": s4})
ok(d.get("status") == "failed" and "lasting" in d.get("why", ""), "5 · Google gave no lasting sign-in: failed, said why")
n = len(GOOGLE["calls"])
c, page = call("GET", "/connect/nest/callback?code=x&state=never-started", box=None, raw=True)
ok("Not Linked" in page and len(GOOGLE["calls"]) == n, "5 · a word Connect never gave: not linked, and Google is not asked")
c5, d5 = call("POST", "/v1/nest/start", {}); s5 = d5["state"]
with relay._lock:
    N.PENDING[s5]["at"] -= N.LIFE_S + 1
c, d = call("POST", "/v1/nest/claim", {"state": s5})
ok(d == {"status": "unknown"} and s5 not in N.PENDING, "5 · a word older than %d minutes is forgotten" % (N.LIFE_S // 60))

# 6 · token
GOOGLE["answer"] = (200, {"access_token": ACCESS, "expires_in": 3599, "scope": "x", "token_type": "Bearer"})
c, d = call("POST", "/v1/nest/token", {"refresh_token": REFRESH})
g = GOOGLE["calls"][-1]
ok(c == 200 and d == {"access_token": ACCESS, "expires_in": 3599, "project_id": PROJ}, "6 · a stored sign-in is traded for a short-lived pass, and the project")
ok(g.get("grant_type") == "refresh_token" and g.get("refresh_token") == REFRESH and g.get("client_secret") == SECRET, "6 · …the secret put in on Connect")
GOOGLE["answer"] = (400, {"error": "invalid_grant", "error_description": "Token has been expired or revoked."})
c, d = call("POST", "/v1/nest/token", {"refresh_token": REFRESH})
ok(c == 401 and d.get("error") == "invalid_grant", "6 · Google says the sign-in is no longer good: passed on as it is (the box must link again)")
GOOGLE["answer"] = None
c, d = call("POST", "/v1/nest/token", {"refresh_token": REFRESH})
ok(c == 502, "6 · Google not reachable: said so, not dressed as a refusal")
c, d = call("POST", "/v1/nest/token", {})
ok(c == 400, "6 · no sign-in sent: refused")

# 7 · who may ask
for box, name in (("px-nobody", "an unknown box"), ("px-wait", "a pending box"), ("px-off", "a suspended home")):
    r = [call("POST", p, {"state": "x", "refresh_token": REFRESH}, box=box)[0] for p in ("/v1/nest/start", "/v1/nest/claim", "/v1/nest/token")]
    ok(r == [403, 403, 403], "7 · %s gets none of it" % name)
ok(call("POST", "/v1/nest/start", {}, box=None)[0] == 403, "7 · no box at all: refused")

# 8 · the admin page
st = relay.load(); st["admin"] = relay._pw_hash("a-long-password"); relay.save(st)
with relay._lock:
    relay._sessions["sid1"] = relay.time.time() + 600
req = urllib.request.Request(B + "/admin", headers={"Cookie": "pc=sid1"})
page = urllib.request.urlopen(req, timeout=10).read().decode()
ok("Google Nest" in page and "Client ID" in page and "Client Secret" in page and "Device Access Project ID" in page, "8 · the admin page has the three Google values")
ok(SECRET not in page and CID not in page and PROJ not in page, "8 · …never a character of one")
ok(RET in page, "8 · …and shows the return address to give Google")
for which, bad in (("google_client_id", "not-a-client-id"), ("nest_project_id", "not-a-project"), ("google_client_secret", "a b")):
    okk, why = G.check_key(which, bad)
    ok(okk is False and why, "8 · a %s that is plainly wrong is not saved (%s)" % (which, why))
ok(G.check_key("google_client_id", CID)[0] and G.check_key("google_client_secret", SECRET)[0] and G.check_key("nest_project_id", PROJ)[0], "8 · good ones are")

# 9 · nothing leaks to disk
disk = json.dumps(relay.load())
ok(REFRESH not in disk and ACCESS not in disk and "CODE-from-google" not in disk, "9 · no code, pass or home sign-in is in the record Connect keeps on disk")
ok(not any(REFRESH in json.dumps(v) for v in N.PENDING.values()), "9 · …and a claimed sign-in is gone from memory")
print("\n%d passed, %d failed" % (passed, failed))
sys.stdout.flush()
os._exit(1 if failed else 0)

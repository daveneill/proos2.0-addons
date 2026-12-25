"""THE BOX'S SIDE OF LINKING A GOOGLE NEST ACCOUNT — register 1627 (2 Dec 2026). Run: python3 tests/the_box_links_a_nest_account_bench.py

Dave 2 Dec 2026: a Nest integration "that connects like the Control4 integration does where it just has account linking"; "yes go
with 1." Connect's side is register 1626. Here: the box asks Connect to start a link, waits for the person, collects the home's
sign-in ONCE and keeps it on the box; every hour's pass comes from Connect and is handed to the ProOS Nest driver in a file only
the platform reads. Core never holds ProOS's Google secret.
DRIVEN — proos/nestlink.py with Connect, the disk and the platform stood in.
 1. start: Connect's sign-in address is passed to Pro; the one-time word is remembered and never given to the page
 2. waiting: Connect is asked; nothing is kept until it says linked
 3. linked: the sign-in is kept on the box, the driver is added to the platform, the first pass is handed to it
 4. the status a page is given never carries the sign-in, the pass or the word
 5. a pass is fetched again only when the last has under ten minutes left; Connect unreachable keeps the old one
 6. Google says the sign-in is no longer good: said, the pass file removed, and Connect is not asked again until linked anew
 7. declined at Google / failed: said in Connect's words, nothing kept
 8. unlink: the sign-in and the pass are removed
 9. Connect not set up for Nest: said plainly
10. the routes are the installer's only; the module rides in the zip
11. a link left waiting (the page closed) is still collected, by Core's own loop
"""
import json, os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); CORE = os.path.dirname(HERE); sys.path.insert(0, CORE)
_D = tempfile.mkdtemp(prefix="proos_nestbox_"); os.environ["PROOS_DATA_DIR"] = _D
PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want: PASS += 1; print("PASS  " + name)
    else: FAIL.append(name); print("FAIL  " + name + "  wanted %r got %r" % (want, got))

from proos import nestlink as NL

REFRESH, ACCESS, PROJ, WORD = "1//the-homes-SIGNIN", "ya29.the-hours-PASS", "32c4c2bc-fe0d-461b-b51c-f3885afff2f0", "one-time-WORD-abcdefghijklmnopqrstuvwxyz"
CONNECT = {"calls": [], "answers": {}}
TOKEN_FILE = os.path.join(_D, "platform", ".storage", "proos_nest.token")
ADDED = []


def post(path, body):
    CONNECT["calls"].append((path, dict(body)))
    a = CONNECT["answers"].get(path)
    if isinstance(a, Exception): raise a
    return a


NL.POST = post
NL.TOKEN_FILE = TOKEN_FILE
NL.ENSURE_DRIVER = lambda: (ADDED.append(1) or {"ok": True})
clock = {"t": 1_000_000.0}
NL.NOW = lambda: clock["t"]

# 9
CONNECT["answers"]["/v1/nest/start"] = (503, {"error": "Google Nest is not set up on ProOS Connect yet"})
r = NL.start()
check("9 · Connect not set up for Nest: said plainly", (r.get("ok"), "not set up" in r.get("why", "")), (False, True))
# 1
check("1 · nothing linked at first", NL.status(), {"linked": False, "state": "none"})
CONNECT["answers"]["/v1/nest/start"] = (200, {"url": "https://nestservices.google.com/partnerconnections/x/auth?state=" + WORD, "state": WORD, "expires_in": 600})
r = NL.start()
check("1 · start hands Pro Connect's sign-in address", (r.get("ok"), r.get("url", "").startswith("https://nestservices.google.com/")), (True, True))
check("1 · …and not the word on its own", "state" in r, False)
# 2
CONNECT["answers"]["/v1/nest/claim"] = (200, {"status": "waiting"})
s = NL.poll()
check("2 · waiting: said, and Connect was asked with the remembered word", (s, CONNECT["calls"][-1]), ({"linked": False, "state": "waiting"}, ("/v1/nest/claim", {"state": WORD})))
check("2 · nothing kept yet", os.path.exists(NL.STATE_PATH), False)
# 3
CONNECT["answers"]["/v1/nest/claim"] = (200, {"status": "linked", "refresh_token": REFRESH, "project_id": PROJ})
CONNECT["answers"]["/v1/nest/token"] = (200, {"access_token": ACCESS, "expires_in": 3599, "project_id": PROJ})
s = NL.poll()
check("3 · linked", (s.get("linked"), s.get("state")), (True, "linked"))
kept = json.load(open(NL.STATE_PATH))
check("3 · the home's sign-in is kept on the box", (kept.get("refresh_token"), kept.get("project_id")), (REFRESH, PROJ))
check("3 · …in a file only its owner reads", oct(os.stat(NL.STATE_PATH).st_mode & 0o777), "0o600")
check("3 · the driver was added to the platform", len(ADDED), 1)
tf = json.load(open(TOKEN_FILE))
check("3 · the first pass is handed to the driver", (tf.get("access_token"), tf.get("project_id"), tf.get("expires_at")), (ACCESS, PROJ, int(clock["t"]) + 3599))
check("3 · …in a file only its owner reads", oct(os.stat(TOKEN_FILE).st_mode & 0o777), "0o600")
check("3 · the pass file never holds the lasting sign-in", REFRESH in open(TOKEN_FILE).read(), False)
# 4
blob = json.dumps(NL.status()) + json.dumps(s)
check("4 · the status carries no sign-in, pass or word", any(x in blob for x in (REFRESH, ACCESS, WORD)), False)
check("4 · …it says linked, and since when", (NL.status().get("linked"), isinstance(NL.status().get("since"), int)), (True, True))
# 5
n = len(CONNECT["calls"]); NL.tick()
check("5 · a pass with most of its hour left is not fetched again", len(CONNECT["calls"]), n)
clock["t"] += 3599 - 500; NL.tick()
check("5 · under ten minutes left: fetched again, with the box's sign-in", CONNECT["calls"][-1], ("/v1/nest/token", {"refresh_token": REFRESH}))
clock["t"] += 3599 - 500
CONNECT["answers"]["/v1/nest/token"] = OSError("no route"); NL.tick()
check("5 · Connect unreachable: the old pass file is left as it is", json.load(open(TOKEN_FILE)).get("access_token"), ACCESS)
check("5 · …and the status says why it is behind", "reach" in (NL.status().get("why") or ""), True)
# 6
CONNECT["answers"]["/v1/nest/token"] = (401, {"error": "invalid_grant"}); NL.tick()
s = NL.status()
check("6 · Google says the sign-in is no longer good: link again, said", (s.get("linked"), s.get("state"), "again" in (s.get("why") or "")), (False, "relink", True))
check("6 · …the pass file is removed", os.path.exists(TOKEN_FILE), False)
n = len(CONNECT["calls"]); NL.tick(); NL.tick()
check("6 · …and Connect is not asked again until it is linked anew", len(CONNECT["calls"]), n)
# 7
CONNECT["answers"]["/v1/nest/start"] = (200, {"url": "https://nestservices.google.com/x", "state": WORD + "2", "expires_in": 600})
NL.start()
CONNECT["answers"]["/v1/nest/claim"] = (200, {"status": "failed", "why": "the sign-in was declined at Google"})
s = NL.poll()
check("7 · declined at Google: said in Connect's words", (s.get("state"), s.get("why")), ("failed", "the sign-in was declined at Google"))
CONNECT["answers"]["/v1/nest/claim"] = (200, {"status": "unknown"})
NL.start(); s = NL.poll()
check("7 · a link Connect no longer knows: start again", (s.get("state"), "again" in (s.get("why") or "")), ("failed", True))
# linked anew
NL.start()
CONNECT["answers"]["/v1/nest/claim"] = (200, {"status": "linked", "refresh_token": REFRESH + "-2", "project_id": PROJ})
CONNECT["answers"]["/v1/nest/token"] = (200, {"access_token": ACCESS + "-2", "expires_in": 3599, "project_id": PROJ})
s = NL.poll()
check("6 · linked anew: the new sign-in replaces the old and a pass is handed over", (s.get("linked"), json.load(open(NL.STATE_PATH)).get("refresh_token"), json.load(open(TOKEN_FILE)).get("access_token")), (True, REFRESH + "-2", ACCESS + "-2"))
# 8
NL.unlink()
check("8 · unlink: the sign-in and the pass are gone", (os.path.exists(NL.STATE_PATH), os.path.exists(TOKEN_FILE), NL.status()), (False, False, {"linked": False, "state": "none"}))
# 11 (register 1628) — the page that started a link was closed: Core's own minute-loop still collects it
NL.start(); n = len(ADDED)
NL.tick()
check("11 · a link left waiting is collected by Core's own loop — the sign-in kept, the driver added, a pass handed over",
      (NL.status().get("linked"), len(ADDED) - n, os.path.exists(TOKEN_FILE)), (True, 1, True))
NL.unlink()
# 10
S = open(os.path.join(CORE, "server.py"), encoding="utf-8").read()
for route in ('["nest", "link"]', '"nest/link/start"', '"nest/unlink"'):
    i = S.find(route); blk = S[i:i + 900] if i >= 0 else ""
    check("10 · Core has %s, the installer's only" % route, i >= 0 and "installer access required" in blk, True)
check("10 · the pass is kept fresh by a loop of its own", "nest-pass" in S and "_nl_boot.tick()" in S, True)
check("10 · the module rides in the zip", "proos/nestlink.py" in open(os.path.join(CORE, "zipfiles.txt")).read().split("\n"), True)
print("\n%d checks passed, %d failed" % (PASS, len(FAIL))); sys.exit(1 if FAIL else 0)

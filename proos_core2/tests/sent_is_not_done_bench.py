"""Sent is not done — run: python3 tests/sent_is_not_done_bench.py

Register 1084 — stage 4 of the Device Truth Review (docs/ProOS_Device_Truth_Review_2026-10-30.md, F7 and the Pro proof
findings). Dave, 30 Oct 06:56: "4. Again if a device can not confirm then it can only send" — replacing registers 871/873
("the device took the command" counted as done). DRIVEN: proofrun.run_proof with a stand-in room and launcher (an app the
device reports in front, an app it can't show, an activity that is only Starting), and assist._act_confirmed for an app
launch. WIRING pins (source checks, named) for Assist's words and Pro's row. Fails on 1.0.1209: a shortcut the device
took passed whether or not it showed the app; "Starting" (state watch_*, unverified) passed an activity.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import proofrun, assist as A                    # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  %s\n        wanted %r\n        got    %r" % (name, want, got))


ATV = "media_player.bedroom_apple_tv"
plan = [{"script": "script.proos_bedroom_watch_apple_tv", "alias": "Watch Apple TV", "kind": "watch_source", "source": ATV},
        {"script": None, "alias": "Netflix", "kind": "shortcut", "app": "netflix"},
        {"script": None, "alias": "Stan", "kind": "shortcut", "app": "stan"},
        {"script": "script.proos_bedroom_tv_off", "alias": "TV Off", "kind": "tv_off"}]
clock = [0.0]
now = lambda: clock[0]
def sleep(s): clock[0] += s
reads = {"watch": {"state": "watch_apple_tv", "source": ATV, "verified": False}}
state = {"cur": {"state": "off"}}
def fire(script):
    state["cur"] = dict(reads["watch"]) if "watch" in script else {"state": "off", "verified": True}
def launch(step):
    return {"ok": True, "opened": True, "shows": "Netflix"} if step["app"] == "netflix" else {"ok": True, "opened": None, "shows": "idle"}

r = proofrun.run_proof(plan, fire, lambda: state["cur"], now=now, sleep=sleep, timeout_s=5, settle_s=0, poll_s=1, launch=launch)
by = {s["alias"]: s for s in r["steps"]}
check("an activity that only reaches 'Starting' (state watch_apple_tv, not verified) does NOT pass", by["Watch Apple TV"]["ok"], False)
check("an app the device reports in front PASSES", (by["Netflix"]["ok"], by["Netflix"].get("sent")), (True, False))
check("an app the device took but can't show is SENT — not a pass", (by["Stan"]["ok"], by["Stan"].get("sent")), (False, True))
check("the totals say so: passed counts confirmed only, sent counted apart", (r["passed"], r["sent"], r["total"]), (2, 1, 4))
reads["watch"]["verified"] = True
r2 = proofrun.run_proof(plan[:1], fire, lambda: state["cur"], now=now, sleep=sleep, timeout_s=5, settle_s=0, poll_s=1)
check("…and once the devices confirm it (verified), the activity passes", r2["steps"][0]["ok"], True)

check("Assist: an app launch the device reports → confirmed", A._act_confirmed(None, "app_launch", {}, {"ok": True, "opened": True}), True)
check("Assist: one it can't show → not confirmed (an AI plan with it says 'Sent')", A._act_confirmed(None, "app_launch", {}, {"ok": True, "opened": None}), None)

src = open(os.path.join(HERE, "..", "proos", "assist.py"), encoding="utf-8").read()
check("wiring: Assist says 'Opening Netflix in the Office.' unless the device shows it",
      '("Opening %s in %s." % (_an, _direct._art(room)))' in src and 'if res.get("opened") is True else' in src, True)
pro = open(os.path.join(HERE, "..", "apps", "pro.html"), encoding="utf-8").read()
check("wiring (Pro): a sent shortcut reads '→ … Sent', and the total says how many were sent",
      "(s.sent?'→ ':'✗ ')" in pro and "(j.sent?(' · '+j.sent+' Sent'):'')" in pro, True)
srv = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
check("wiring: a learned app sentence is 'sent', not confirmed, unless the device shows the app (and no correction is raised)",
      'else (None, 0, "sent — the device doesn\'t show which app is open"))' in srv and "if okc is False:" in srv, True)

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

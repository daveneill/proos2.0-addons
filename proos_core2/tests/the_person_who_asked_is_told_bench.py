"""THE PERSON WHO ASKED IS TOLD HOW IT TURNED OUT — register 1179 (2 Nov 2026).
Run: python3 tests/the_person_who_asked_is_told_bench.py

Dave 21:03: "the bedroom tv is not responding and ProOS doesn't even know" — the room's own record found the TV never came
on 90 s after Ryan had answered, and told only Pro's Health. Dave 22:29 on the audit: "Just go" (item 1).

DRIVEN: the real proos/outcome.py against tonight's own bedroom journal entries (shapes read from the box).
  1. a Watch request in the Bedroom → the room's activity_missed decides it: "didn't start … the TV never came on" — even
     though a verified "off" verdict sits in the same second (tonight's 20:58:19)
  2. a request the room confirms (verified, ProOS's own, in the direction asked) → "… is on in the Bedroom"; an Off →
     "The Bedroom is off."; a verified OFF while starting is not taken for success
  3. nothing within WATCH_S → "I couldn't confirm …"
  4. the conversation collects an outcome ONCE; one it did not collect in COLLECT_S goes to the phone — failures only
  5. never a guess: no room named → not watched; a light switched (read back in its own turn) → not watched; another
     person's outcome is not collected by someone else
  6. WIRING: every Assist turn (chat, room mic, fast road) and every Talk Live tool is watched; Core's loop decides and
     sends a failure to THAT person's ProOS phones only; the page says the outcome while the conversation is open; Ryan
     says an activity is starting, never that it is on
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import outcome as O  # noqa: E402

SRV = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
RT = open(os.path.join(HERE, "..", "proos", "realtime.py"), encoding="utf-8").read()
DASH = open(os.path.join(HERE, "..", "apps", "dashboard.html"), encoding="utf-8").read()
ZIP = open(os.path.join(HERE, "..", "zipfiles.txt"), encoding="utf-8").read()
passed = failed = 0


def ok(c, m):
    global passed, failed
    if c:
        passed += 1
        print("  ok  " + m)
    else:
        failed += 1
        print("  FAIL " + m)


ROOMS = [("bedroom", "Bedroom"), ("family_room", "Family Room"), ("office", "Office")]
DAVE = {"id": "u-dave", "name": "Dave"}
BEC = {"id": "u-bec", "name": "Bec"}
T0 = 1793613405.0
JOURNAL = {}


def read(rid, since):
    return [e for e in reversed(JOURNAL.get(rid, [])) if e["ts"] > since]       # newest first, like journal.read


def add(rid, ts, etype, data):
    JOURNAL.setdefault(rid, []).append({"ts": ts, "type": etype, "data": data})


# 1 · tonight: "Turn Netflix on" … "bedroom" → Watch Apple TV; the TV never came on
O.clear()
w = O.watch(DAVE, [{"tool": "app_launch", "area": "bedroom", "app": "Netflix"}], "bedroom", ROOMS, now=T0)
add("bedroom", T0 + 74, "activity_missed", {"activity": "watch_bedroom_bedroom_apple_tv", "label": "Watch Apple TV",
                                            "fired_at": T0 + 2, "display": "media_player.bedroom_tv"})
add("bedroom", T0 + 74, "verdict", {"from": "watch_apple_tv", "to": "off", "verified": True, "external": False,
                                    "label": "Off"})
O.check(read, now=T0 + 80)
got = O.collect("u-dave")
ok(w is not None and got == [{"result": "missed", "say": "Watch Apple TV didn't start in the Bedroom — the TV never came on.",
                              "rooms": ["bedroom"]}],
   "1 · tonight's request: the room's own miss decides it, said as %r — not the verified 'off' beside it"
   % (got[0]["say"] if got else None))

# 2 · confirmed on; confirmed off; an off while starting is not success
O.clear(); JOURNAL.clear()
O.watch(DAVE, [{"tool": "room_activity", "target": "script.proos_watch_office_apple_tv"}], "", ROOMS, now=T0)
add("office", T0 + 3, "verdict", {"from": "off", "to": "watch_tv", "verified": False, "external": False, "label": "Starting TV"})
add("office", T0 + 20, "verdict", {"from": "off", "to": "watch_apple_tv", "verified": True, "external": False,
                                   "label": "Watch Apple TV"})
O.check(read, now=T0 + 25)
g2 = O.collect("u-dave")
ok(g2 and g2[0]["result"] == "ok" and g2[0]["say"] == "Watch Apple TV is on in the Office.",
   "2 · the room confirms it (verified, ProOS's own): %r — 'Starting TV' (unverified) did not count" % (g2[0]["say"] if g2 else None))
O.clear(); JOURNAL.clear()
O.watch(DAVE, [{"tool": "room_off", "target": "bedroom"}], "turn the bedroom off", ROOMS, now=T0)
add("bedroom", T0 + 5, "verdict", {"from": "watch_tv", "to": "off", "verified": True, "external": False, "label": "Off"})
O.check(read, now=T0 + 6)
g3 = O.collect("u-dave")
ok(g3 and g3[0]["say"] == "The Bedroom is off.", "  …an Off the room confirms: %r" % (g3[0]["say"] if g3 else None))
O.clear(); JOURNAL.clear()
O.watch(DAVE, [{"tool": "room_activity", "target": "script.proos_watch_bedroom_apple_tv"}], "", ROOMS, now=T0)
add("bedroom", T0 + 30, "verdict", {"from": "watch_apple_tv", "to": "off", "verified": True, "external": False, "label": "Off"})
O.check(read, now=T0 + 31)
ok(O.collect("u-dave") == [], "  …a verified OFF while starting is not taken for success (it waits for the room's miss)")
add("bedroom", T0 + 90, "verdict", {"from": "off", "to": "watch_tv", "verified": True, "external": True, "label": "TV"})
O.check(read, now=T0 + 95)
ok(O.collect("u-dave") == [], "  …nor a verdict someone else caused (external — a remote)")

# 3 · nothing in time
O.check(read, now=T0 + O.WATCH_S + 1)
g4 = O.collect("u-dave")
ok(g4 and g4[0]["result"] == "unconfirmed" and g4[0]["say"] == "I couldn't confirm the Bedroom — it hasn't reported back.",
   "3 · nothing within %d s: %r" % (O.WATCH_S, g4[0]["say"] if g4 else None))

# 4 · collected once; not collected → the phone, failures only
ok(O.collect("u-dave") == [], "4 · the conversation says an outcome once")
O.clear(); JOURNAL.clear()
O.watch(DAVE, [{"tool": "platform_command", "text": "watch apple tv in the bedroom"}], "", ROOMS, now=T0)
O.watch(BEC, [{"tool": "room_activity", "target": "script.proos_watch_office_apple_tv"}], "", ROOMS, now=T0)
add("bedroom", T0 + 74, "activity_missed", {"label": "Watch Apple TV"})
add("office", T0 + 20, "verdict", {"from": "off", "to": "watch_tv", "verified": True, "external": False, "label": "Watch TV"})
O.check(read, now=T0 + 75)
ok(O.due(now=T0 + 75 + 5) == [], "  …nothing goes to a phone while the conversation still has time to say it")
d = O.due(now=T0 + 75 + O.COLLECT_S)
ok(len(d) == 1 and d[0]["user"] == "u-dave" and d[0]["result"] == "missed",
   "  …an uncollected FAILURE goes to the asker's phone after %d s; the success nobody collected sends nothing" % O.COLLECT_S)
ok(O.collect("u-dave") == [] and O.collect("u-bec") == [], "  …and once sent, it is not said again")

# 5 · never a guess
O.clear()
ok(O.watch(DAVE, [{"tool": "room_activity", "target": "script.proos_watch_tv"}], "turn the tv on", ROOMS, now=T0) is None,
   "5 · no room named → not watched (no guessing which room)")
ok(O.watch(DAVE, [{"tool": "device_control", "target": "light.office_main"}], "office light on", ROOMS, now=T0) is None,
   "  …a light switched is read back in its own turn (1147) → not watched here")
O.watch(DAVE, [{"tool": "room_activity", "target": "script.proos_watch_office_apple_tv"}], "", ROOMS, now=T0)
JOURNAL.clear(); add("office", T0 + 20, "verdict", {"from": "off", "to": "watch_tv", "verified": True, "external": False, "label": "Watch TV"})
O.check(read, now=T0 + 21)
ok(O.collect("u-bec") == [] and len(O.collect("u-dave")) == 1, "  …one person's outcome is never said to someone else")

# 6 · wiring
ok("from proos import outcome as _outcome_mod" in SRV and "proos/outcome.py" in ZIP, "6 · WIRING: Core carries the module (zip list)")
ok('_outcome_watch(user, (res or {}).get("actions") or []' in SRV,
   "  …every Assist turn (chat, room mic, fast road — the turn stamp) is watched")
ok("_outcome_watch(uinfo, list(rnr.actions or [])" in SRV, "  …and every Talk Live tool")
ok('threading.Thread(target=_outcome_loop, name="proos-outcome"' in SRV and 'd.get("user_id") == user_id' in SRV
   and "_outcome_mod.due()" in SRV, "  …Core's loop decides, and a failure goes to THAT person's ProOS phones only")
ok('if parts == ["assist", "outcomes"]:' in SRV and "_outcome_mod.collect(u.get(\"id\"))" in SRV,
   "  …the conversation reads only its own person's outcomes")
ok("fetch(proosCoreBase()+'/assist/outcomes')" in DASH and "setInterval(_outcomesRead, LV_OUTCOME_EVERY_MS)" in DASH
   and "lvSpeak(window._lv, o.say)" in DASH, "  …the page says each outcome while the conversation is open (Live speaks it)")
ok("say it is starting — never that it is on" in RT, "  …Ryan says an activity is starting, never that it is on (SPELLING)")

print("\n%d checks passed, %d failed" % (passed, failed))
sys.exit(1 if failed else 0)

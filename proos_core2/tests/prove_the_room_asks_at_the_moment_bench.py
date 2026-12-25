#!/usr/bin/env python3
"""REGISTER 1568 (Dave 29 Nov 2026 07:51: Prove the Room "seems to be getting stuck and needs the process to be perfect and if
it cant confirm its needs to ask for confirmation to get the pass"; 08:00 "go" to: ask at the moment, never skip, wait on the
room not a stopwatch, honest labels, show the run as it goes; no answer in 3 minutes → not confirmed, carry on).

A small room is simulated: a TV, an Apple TV, the room's own sensor, three activities. Time is the bench's own clock.
"""
import copy, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import generator as G
from proos import activitytest as AT

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "\n        got  %r\n        want %r" % (got, want))


TV, ATV, SENSOR = "media_player.tv", "media_player.atv", "sensor.proos_activity_family"
W_ATV, W_TV, OFF = "proos_family_watch_apple_tv", "proos_family_watch_tv", "proos_family_tv_off"


def cfg(alias, kind, seq, source=None):
    c = {"alias": alias, "icon": "mdi:tv", "mode": "single", "sequence": seq,
         "variables": {"proos_kind": kind, "proos_area_id": "family"}}
    if source:
        c["variables"]["proos_source"] = source
    c["variables"]["proos_hash"] = G._content_hash(c)
    return c


class Room:
    """off_takes / on_takes: how long the scripts run. atv_wakes_after: seconds after Watch Apple TV ENDS that the Apple TV
    reports on (None = never reports). off_works: False = TV Off leaves the TV on."""

    def __init__(self, off_takes=10, on_takes=8, atv_wakes_after=2, off_works=True, never_ends=False):
        self.t = 0.0
        self.s = {W_ATV: cfg("Watch Apple TV", "watch_source", [{"action": "media_player.turn_on", "target": {"entity_id": TV}}], ATV),
                  W_TV: cfg("Watch TV", "watch_tv", [{"action": "media_player.turn_on", "target": {"entity_id": TV}}]),
                  OFF: cfg("TV Off", "tv_off", [{"action": "media_player.turn_off", "target": {"entity_id": TV}}])}
        self.st = {TV: "off", ATV: "off", SENSOR: "off"}
        self.attr = {SENSOR: {"verified": True, "source": None}}
        self.running = {}                # oid -> ends at
        self.events = []                 # (at, fn)
        self.calls = []                  # (t, oid)
        self.o = dict(off_takes=off_takes, on_takes=on_takes, atv_wakes_after=atv_wakes_after, off_works=off_works, never_ends=never_ends)

    def clock(self):
        return self.t

    def sleep(self, dt):
        self.t += dt
        for at, fn in sorted([e for e in self.events if e[0] <= self.t], key=lambda e: e[0]):
            fn()
        self.events = [e for e in self.events if e[0] > self.t]

    def at(self, when, fn):
        self.events.append((when, fn))

    def render_template(self, _t):
        return ""

    def get_script(self, oid):
        return copy.deepcopy(self.s.get(oid))

    def upsert_script(self, oid, c):
        self.s[oid] = copy.deepcopy(c)

    def _req(self, method, path, body=None):
        eid = path.rsplit("/", 1)[-1]
        if eid.startswith("script."):
            oid = eid.split(".", 1)[1]
            return {"state": "on" if self.running.get(oid, -1) > self.t else "off", "attributes": {}}
        return {"state": self.st.get(eid, "unavailable"), "attributes": dict(self.attr.get(eid) or {})}

    def call_service(self, domain, service, entity, data=None):
        oid = str(entity).split(".", 1)[1]
        self.calls.append((self.t, oid))
        o = self.o
        if oid == OFF:
            end = self.t + o["off_takes"]
            self.running[oid] = end
            if o["off_works"]:
                def done():
                    self.st.update({TV: "off", ATV: "off", SENSOR: "off"})
                self.at(end, done)
        else:
            end = self.t + (10 ** 6 if o["never_ends"] else o["on_takes"])
            self.running[oid] = end
            def done(oid=oid):
                self.st[TV] = "on"
                self.st[SENSOR] = "watch_tv" if oid == W_TV else "watch_apple_tv"
                self.attr[SENSOR] = {"verified": oid == W_TV, "source": None if oid == W_TV else ATV}
            self.at(self.t + o["on_takes"], done)
            if oid == W_ATV and o["atv_wakes_after"] is not None:
                def wake():
                    self.st[ATV] = "playing"
                    self.attr[SENSOR] = {"verified": True, "source": ATV}
                self.at(self.t + o["on_takes"] + o["atv_wakes_after"], wake)


PLAN = [{"script": "script." + W_ATV, "alias": "Watch Apple TV", "kind": "watch_source"},
        {"script": "script." + W_TV, "alias": "Watch TV", "kind": "watch_tv"},
        {"script": "script." + OFF, "alias": "TV Off", "kind": "tv_off"}]


class Installer:
    """Answers the proof's questions. answers: question-substring -> 'yes' | 'no' | None (says nothing)."""

    def __init__(self, room, answers=None, delay=5):
        self.room, self.answers, self.delay, self.asked = room, answers or {}, delay, []

    def __call__(self, question, step, still_failing):
        self.asked.append({"q": question, "step": step, "tv": self.room.st[TV], "t": self.room.t})
        ans = next((v for k, v in self.answers.items() if k in question), None)
        t0 = self.room.clock()
        while self.room.clock() - t0 < AT.ASK_WAIT_S:
            self.room.sleep(1.0)
            if not still_failing():
                return "seen"
            if ans and self.room.clock() - t0 >= self.delay:
                return ans
        return None


def prove(room, inst, plan=PLAN):
    seen = []
    out = AT.prove(room, plan, TV, verdict=SENSOR, ask=inst, progress=lambda p: seen.append(copy.deepcopy(p)),
                   sleep=room.sleep, clock=room.clock)
    return out, seen


def step(out, alias):
    return next(s for s in out["steps"] if s["alias"] == alias)


# ── 1 · a good room: nothing is asked ──
r = Room(); i = Installer(r); out, seen = prove(r, i)
check("a good room: every step passes and nobody is asked anything", ([s["ok"] for s in out["steps"]], i.asked), ([True] * 5, []))
check("  …each step reads Passed", sorted({s["status"] for s in out["steps"]}), ["passed"])
check("  …and the sheet is told each step AS IT FINISHES, not only at the end",
      [len(p["steps"]) for p in seen if "steps" in p], [1, 2, 3, 4, 5])

# ── 2 · wait on the room, not a stopwatch ──
r = Room(off_takes=70); i = Installer(r); out, _ = prove(r, i)
check("a TV Off that takes 70 s (the old limit was 45) is waited for — the activity is RUN, and passes",
      (step(out, "Watch Apple TV · from rest")["ok"], step(out, "Watch TV · from rest")["ok"], i.asked), (True, True, []))
r = Room(atv_wakes_after=38); i = Installer(r); out, _ = prove(r, i)
check("an Apple TV that reports 38 s after its activity ends (the old read was 20 s) is waited for and passes unasked",
      (step(out, "Watch Apple TV · from rest")["ok"], i.asked), (True, []))

# ── 3 · it cannot be confirmed: ASK AT THE MOMENT ──
r = Room(atv_wakes_after=None); i = Installer(r, {"Is the Apple TV on?": "yes"}); out, _ = prove(r, i)
s = step(out, "Watch Apple TV · from rest")
check("the Apple TV never reports: the proof asks 'Is the Apple TV on?' …", [a["q"] for a in i.asked][:1], ["Is the Apple TV on?"])
check("  …WHILE THE ROOM IS STILL ON that activity — there is something to look at", i.asked[0]["tv"], "on")
check("  …Yes passes it, as the installer's own eyes", (s["ok"], s["status"], s.get("witnessed")), (True, "witnessed", True))
check("  …the activity is marked tested as theirs, the reading that disagreed kept by name",
      [o["what"] for o in (r.s[W_ATV]["variables"].get("proos_tested") or {}).get("overrides", [])][:1], ["the source is awake"])
check("  …and the next step is run from a rested room and passes — one doubt does not spoil the next",
      step(out, "Watch TV · from rest")["ok"], True)
check("  …asked once for the from-rest step; the same reading on the switch is already vouched for", len([a for a in i.asked if "from rest" in a["step"]]), 1)

r = Room(atv_wakes_after=None); i = Installer(r, {"Is the Apple TV on?": "no"}); out, _ = prove(r, i)
s = step(out, "Watch Apple TV · from rest")
check("No: the step is Failed — and only now is that word used", (s["ok"], s["status"]), (False, "failed"))
check("  …the run carries on to the end", (len(out["steps"]), step(out, "TV Off")["ok"]), (5, True))

r = Room(atv_wakes_after=None); i = Installer(r, {}); out, _ = prove(r, i)
s = step(out, "Watch Apple TV · from rest")
check("nobody answers for 3 minutes: 'not confirmed' — never Failed — and the run carries on",
      (s["ok"], s["status"], AT.ASK_WAIT_S, len(out["steps"])), (False, "unconfirmed", 180, 5))
check("  …the totals count it as waiting for eyes, not as a failure", (out["passed"], out.get("unconfirmed")), (3, 2))

r = Room(atv_wakes_after=70); i = Installer(r, {}); out, _ = prove(r, i)
s = step(out, "Watch Apple TV · from rest")
check("the reading comes good WHILE the question is open: it passes by itself and the question is withdrawn",
      (s["ok"], s["status"], s.get("witnessed")), (True, "passed", None))

# ── 4 · never skip ──
r = Room(off_works=False); r.st[TV] = "on"; i = Installer(r, {"Is the room off?": "yes"}); out, _ = prove(r, i)
s = step(out, "Watch Apple TV · from rest")
check("the room will not rest: TV Off is tried a SECOND time before anyone is asked",
      [c[1] for c in r.calls][:2], [OFF, OFF])
check("  …then 'Is the room off?' — and on Yes the activity is RUN (it used to be skipped and called Failed)",
      (i.asked[0]["q"], W_ATV in [c[1] for c in r.calls], s["ok"]), ("Is the room off?", True, True))
r = Room(off_works=False); r.st[TV] = "on"; i = Installer(r, {"Is the room off?": "no"}); out, _ = prove(r, i)
s = step(out, "Watch Apple TV · from rest")
check("  …on No the activity is still run — from where the room is — but it earns no from-rest test mark",
      (W_ATV in [c[1] for c in r.calls], bool(r.s[W_ATV]["variables"].get("proos_tested")), s.get("not_from_rest")), (True, False, True))

# ── 5 · it can never hang ──
r = Room(never_ends=True); i = Installer(r, {"working": "no"}); out, _ = prove(r, i)
check("an activity that never finishes is given up on at the outer limit and asked about — the run still ends",
      (len(out["steps"]), r.t < 3600, step(out, "Watch Apple TV · from rest")["status"]), (5, True, "failed"))

# ── 6 · an app shortcut that cannot be confirmed is asked about too ──
r = Room(); i = Installer(r, {"Did Netflix open?": "yes"})
plan = PLAN[:2] + [{"script": "shortcut:netflix@media_player.atv", "alias": "Netflix on Apple TV", "kind": "shortcut", "sc": {}}] + PLAN[2:]
out = AT.prove(r, plan, TV, verdict=SENSOR, ask=i, launch=lambda p: {"ok": False, "error": "the device did not take it"},
               sleep=r.sleep, clock=r.clock)
s = step(out, "Netflix on Apple TV")
check("a shortcut the device did not confirm: 'Did Netflix open?' — Yes passes it", ([a["q"] for a in i.asked], s["ok"], s["status"]), (["Did Netflix open?"], True, "witnessed"))

# ── 7 · the words of the questions ──
Q = AT.question
check("the question is the reading that could not answer",
      [Q("watch_source", "Watch Apple TV · from rest", [{"what": "the TV is on"}]),
       Q("watch_source", "Watch Shield · from rest", [{"what": "input HDMI 2"}]),
       Q("watch_source", "Watch Apple TV · from rest", [{"what": "the TV is out of Art Mode"}]),
       Q("watch_source", "Watch Apple TV · from rest", [{"what": "the sound on TV"}]),
       Q("watch_source", "Watch Apple TV · from rest", [{"what": "ProOS shows the room watching it"}]),
       Q("tv_off", "TV Off", [{"what": "it is off"}]),
       Q("tv_off", "TV Off", [{"what": "the TV is resting in Art Mode"}]),
       Q("watch_tv", "Watch TV · from rest", [])],
      ["Is the TV on?", "Is the TV showing the Shield?", "Is the TV showing a picture, not artwork?",
       "Is the sound playing through the room’s speakers?", "Is the room on the Apple TV?", "Is the room off?",
       "Is the TV showing its artwork?", "Is Watch TV working?"])

# ── 8 · Core and Pro ──
SRV = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
check("Core: the running proof serves its steps so far and the question it is waiting on; an answer has its own door",
      ('"asking"' in SRV and 'parts[3] == "answer"' in SRV and "ask=_ask" in SRV), True)
P = open(os.path.join(HERE, "..", "..", "deploy", "pro.html"), encoding="utf-8", errors="replace").read()
a = P.find("function _proveShow(j){"); S = P[a:P.find("let _proveFixSess=null;", a)]
check("Pro: while it runs, the steps done so far are listed and the question stands with Yes and No",
      ("j.asking" in S and "_proveAnswer(" in S and "(j.steps||[])" in S), True)
check("Pro: a step waiting for eyes reads 'Needs Your Eyes', never 'Failed'", "Needs Your Eyes" in S and "unconfirmed" in S, True)

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

"""REGISTER 1994 — "ANY ISSUES?" IS ANSWERED AT ONCE, FROM THE HEALTH PAGE (Dave 17 Dec 2026 16:46, CarPlay: "assist still takes over
30 secs to get a response back asking any issues"; 16:50 "Yes").
READ ON THE BOX (Core 1.0.1952, 17 Dec): the question took the main model 4 rounds, 9.4 s — it reads health_incidents and then
reasons. The Health page already names each issue; no model is needed to read it out. A health question, as the whole sentence,
is answered by Core from the open incidents in one step. Anything longer or different still goes to Assist as before."""
import os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_health_road_"))
from proos import assist as A  # noqa: E402
fails = 0
def check(name, got, want):
    global fails
    ok = got == want
    if not ok: fails += 1
    print(("  ok    " if ok else "  FAIL  ") + name + ("" if ok else "\n        got  %r\n        want %r" % (got, want)))
class R:
    def __init__(self, inc, err=None):
        self.inc, self.err = inc, err
        self.actions, self.calls_made, self.trace, self.spoken, self.timing = [], [], [], [], {}
    def t_health_incidents(self, a):
        return {"incidents": self.inc, "count": len(self.inc), **({"error": self.err} if self.err else {})}
f = getattr(A, "_health_turn", None)
check("Core has a health road", callable(f), True)
if callable(f):
    U = {"id": "dave"}
    for q in ("any issues", "Any issues?", "are there any problems?", "is everything ok", "what needs attention?", "anything wrong"):
        r = f(R([]), U, q, {}, "t", 0)
        check("%r is answered by Core" % q, (r or {}).get("reply"), "Nothing needs attention right now.")
    for q in ("any issues with the kitchen lights", "turn off the lights", "why is the pool pump off", "issues"):
        check("%r is left to Assist" % q, f(R([]), U, q, {}, "t", 0), None)
    one = [{"title": "Kitchen Light Offline", "room": "Kitchen", "cause": "It stopped reporting 2 hours ago."}]
    check("one issue: what and why",
          f(R(one), U, "any issues", {}, "t", 0)["reply"],
          "One thing needs attention: Kitchen Light Offline. It stopped reporting 2 hours ago.")
    many = [{"title": "T%d" % i} for i in range(1, 8)]
    check("many: the first five, and where the rest are",
          f(R(many), U, "any issues", {}, "t", 0)["reply"],
          "7 things need attention: T1, T2, T3, T4 and T5, and 2 more on the Health page.")
    check("Health that cannot be read goes to Assist, never 'nothing'", f(R([], err="boom"), U, "any issues", {}, "t", 0), None)
    check("**markdown in a title is not spoken**", "*" in f(R([{"title": "**Pool** Offline"}]), U, "any issues", {}, "t", 0)["reply"], False)
print("\n%d failed" % fails); sys.exit(1 if fails else 0)

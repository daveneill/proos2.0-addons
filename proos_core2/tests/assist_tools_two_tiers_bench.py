"""THE TOOL LIST IS HANDED OVER IN TWO TIERS.
Run: python3 tests/assist_tools_two_tiers_bench.py

Register 489, 17 Sep 2026. Stage 3 of the plan of 17 Sep.

MEASURED, 17 Sep: ProOS's own 53 tools are 32,942 characters of schema, about
8,200 tokens. An owner or tech is handed those PLUS roughly 78 mirrored platform
tools — around 130 in total, on every one of up to 24 rounds. So the slowest,
most wandering Assist in the product is the one Dave tests with, and it is the
only one he ever sees.

More tools cost twice: tokens and time on every round, and ROUNDS, because a
model with 130 options takes more wrong turns before it finds the right one. The
7-8 steps and the slowness are the same problem.

So the everyday surface is offered always, and the specialist sets are NAMED but
not loaded. The model asks for the one it needs, once, with more_tools.

WHAT IS NOT DEFERRED, AND WHY. Everything a person asks for in ordinary speech:
rooms, devices, lights, volume, transport, music, scenes, status, health,
memory, weather. Deferring one of those to save a few thousand tokens would
trade a certain slow round for an occasional missing capability, which is the
wrong way round. The deferred sets are the ones a homeowner never reaches and a
professional reaches deliberately.

PINNED:
 1. THE EVERYDAY SURFACE IS NEVER DEFERRED — named tool by tool, so a later
    build cannot quietly move one of them behind a door
 2. the specialist sets are not carried up front
 3. more_tools is always there, and says what each set is for
 4. asking loads exactly that set and nothing else
 5. asking twice is not an error; asking for a set that does not exist names
    the ones that do
 6. THE MIRROR — the biggest single block — is deferred too
 7. AND THE DUPLICATES RULE FOLLOWS WHAT IS OFFERED, not what the caller is
    entitled to. Read the old way, an owner would lose ProOS's weather to a
    platform weather tool that is not in the list: neither tool, for the
    commonest question there is
 8. a deferred tool that is called anyway still runs — no door, but no lock
 9. the list is rebuilt every round, because it can widen mid-turn
"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_tiers_")

from proos import assist as A                                    # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


HAVE = hasattr(A, "_TOOL_GROUPS") and hasattr(A, "_MORE_TOOLS")
check("the tool list has two tiers", HAVE)
if not HAVE:                       # the OLD file: fail every check, never crash
    A._TOOL_GROUPS = {}
    A._MORE_TOOLS = {"name": "more_tools", "description": "", "input_schema": {}}
    A._DEFERRED = set()

ALL_DOMAINS = {"light", "switch", "fan", "cover", "media_player", "lock",
               "camera", "climate", "weather", "binary_sensor", "sensor",
               "alarm_control_panel", "scene", "automation", "remote"}


if not hasattr(A.ToolRunner, "t_more_tools"):     # the OLD file runs RED
    A.ToolRunner.t_more_tools = lambda self, args: {"error": "no such door"}


def rig(owner=False, tech=False, mirror=0, opened=()):
    class _R(A.ToolRunner):
        def __init__(self):
            self.user = {"id": "u", "is_owner": owner, "tech": tech, "is_admin": tech}   # register 721: a Tech is a platform admin
            self.ma = True
            self.actions, self.trace = [], []
            self.opened_tools = set(opened)
            self.on_act = None
            self._m = [{"name": "ha_tool_%d" % i, "description": "x" * 200,
                        "input_schema": {"type": "object"}, "read_only": True}
                       for i in range(mirror)]

        def home_domains(self):
            return set(ALL_DOMAINS)

        def _mcp_list(self):
            return self._m
    return _R()


def names(r):
    return [t["name"] for t in A._active_tools(r)]


def chars(r):
    return sum(len(json.dumps(t)) for t in A._active_tools(r))


# ── 1 · THE EVERYDAY SURFACE IS NEVER DEFERRED ───────────────────────────────
# Named one by one. A later build that wants to move one of these behind a door
# has to come here and say so, in this list, on purpose.
# What EVERY caller keeps, homeowner included.
EVERYDAY = [
    "rooms_overview", "room_read", "room_status", "room_on", "room_off",
    "room_media", "room_volume", "room_activity", "room_health",
    "area_control", "area_entities", "device_control", "device_liveness",
    "device_recover", "get_states", "home_status", "health_incidents",
    "verify", "flag_for_pro", "scene_create", "scene_apply",
    "scene_delete", "scenes_list", "music_play", "music_search", "app_launch",
    "security_arm", "security_status", "locks_status", "lock_control",
    "cameras_status", "memory_get", "memory_set", "weather",
]
# And what a PROFESSIONAL keeps. These are behind the tier gate, which this
# build does not touch -- they are listed separately so the two things cannot
# be confused: a tier gate is about PERMISSION, deferring is about SPEED.
EVERYDAY_PRO = ["room_member", "incident_fix"]
HOME = names(rig())
PROS = names(rig(tech=True))
for t in EVERYDAY:
    check("everyday, always there: %s" % t, t in HOME)
for t in EVERYDAY_PRO:
    check("everyday for a professional, always there: %s" % t, t in PROS)

# ── 2 · THE SPECIALISTS ARE NAMED, NOT CARRIED ───────────────────────────────
DEFERRED_EXPECT = {
    "automation": ["automation_create", "automation_delete", "automation_trigger"],
    "diagnostics": ["device_port", "device_powerlog", "recovery_history",
                    "platform_control_enable", "usage_history", "history_search"],
    "knowledge": ["knowledge_read", "knowledge_search", "knowledge_write"],
    # (+ scene_phrases, register 894 — stage 4's trigger phrases join the scene set; the rule, deferred until asked, is kept)
    "scene_extras": ["scene_photo", "scene_dashboard", "scene_companions", "scene_phrases"],
}
for grp, tools in DEFERRED_EXPECT.items():
    for t in tools:
        check("deferred until asked for (%s): %s" % (grp, t), t not in PROS)

check("more_tools is always offered", "more_tools" in HOME)
check("  …and it names every set it can open",
      all(g in A._MORE_TOOLS["description"] for g in A._TOOL_GROUPS))
check("  …and says what each one is for",
      all(g["what"][:20] in A._MORE_TOOLS["description"]
          for g in A._TOOL_GROUPS.values()))
check("  …and tells the model to call it rather than give up",
      "rather than saying you" in A._MORE_TOOLS["description"])

# ── 3 · ASKING LOADS THAT SET, AND ONLY THAT SET ─────────────────────────────
# Asked for by a PROFESSIONAL, because several of these sit behind the tier
# gate as well -- a homeowner asking for them correctly receives nothing, which
# is the gate doing its job and is checked on its own below.
for grp, tools in DEFERRED_EXPECT.items():
    r = rig(tech=True, owner=True)
    before = set(names(r))
    out = r.t_more_tools({"set": grp})
    after = set(names(r))
    check("asking for %s loads it" % grp, out.get("ok"), True)
    check("  …exactly those tools, and nothing else", sorted(after - before), sorted(tools))

# DEFERRING IS NOT A PERMISSION. A homeowner who somehow asked for the
# professional sets receives the ask politely and still gets nothing, because
# the tier gate is a separate thing and this build did not touch it.
h = rig()
h.t_more_tools({"set": "automation"})
h.t_more_tools({"set": "diagnostics"})
check("a homeowner opening a set still gets no professional tool",
      [t for t in ("automation_create", "platform_control_enable",
                   "knowledge_write") if t in names(h)], [])

r = rig()
r.t_more_tools({"set": "automation"})
check("asking twice is not an error",
      r.t_more_tools({"set": "automation"}).get("note"), "already loaded")
bad = r.t_more_tools({"set": "telepathy"})
check("a set that does not exist is refused", "error" in bad)
check("  …and the refusal names the ones that do",
      all(g in bad["error"] for g in A._TOOL_GROUPS))
check("  …an empty ask is refused too", "error" in r.t_more_tools({}))

# ── 4 · THE MIRROR IS THE BIGGEST BLOCK, AND IT IS DEFERRED TOO ──────────────
own = rig(owner=True, tech=True, mirror=78)
closed = names(own)
check("an owner does not carry 78 platform tools on every round",
      any(n.startswith("ha_tool_") for n in closed), False)
shut_n, shut_c = len(closed), chars(own)
own.t_more_tools({"set": "platform"})
open_n, open_c = len(names(own)), chars(own)
check("  …but they are one ask away",
      len([n for n in names(own) if n.startswith("ha_tool_")]), 78)
# The net count is 78 MINUS the ProOS re-asks that step aside for them -- which
# is register 229's rule working exactly as it always has, the moment the
# caller really holds the platform's own tools.
check("  …and ProOS's re-asks step aside for them, as register 229 says",
      shut_n + 78 - open_n, len(A._MIRROR_DUPLICATES))
check("  …while everything that is not a re-ask survived the ask",
      all(t in names(own) for t in EVERYDAY if t not in A._MIRROR_DUPLICATES))
print("      MEASURED: owner carries %d tools / %d chars, was %d tools / %d chars"
      % (shut_n, shut_c, open_n, open_c))
check("  …which is the cut this build is for", shut_c * 2 < open_c * 1.5)

# ── 5 · THE DUPLICATES RULE FOLLOWS WHAT IS OFFERED ──────────────────────────
# THE REGRESSION THIS BUILD ALMOST SHIPPED. Register 229's rule is that a ProOS
# re-ask steps aside for a caller HOLDING the platform's own tool that answers
# it. Once the mirror is loaded on request, "holding" had to stop meaning
# "entitled to" — or an owner loses OUR weather to a platform weather that is
# not in the list. Neither tool, for the commonest question there is.
def dup_rig(opened=()):
    r = rig(owner=True, tech=True, opened=opened)
    r._m = [{"name": "weather", "description": "x", "input_schema": {"type": "object"},
             "read_only": True}]
    return r


check("platform NOT loaded: ProOS's own weather is kept",
      names(dup_rig()).count("weather"), 1)
check("platform loaded: exactly one weather, the platform's",
      names(dup_rig(opened=("platform",))).count("weather"), 1)
check("  …and never both", names(dup_rig(opened=("platform",))).count("weather") <= 1)

# ── 6 · NO DOOR, BUT NO LOCK ─────────────────────────────────────────────────
# Deferring is about what the model is SHOWN. A tool it names anyway still runs
# — this is a speed measure, not a permission one, and the tier gates that ARE
# about permission are untouched above.
r = rig()
check("a deferred tool still dispatches if it is called",
      hasattr(r, "t_knowledge_search"))

# ── 7 · THE LIST IS REBUILT EVERY ROUND ──────────────────────────────────────
import inspect                                                   # noqa: E402
SRC = inspect.getsource(A)
BODY = SRC[SRC.index("def _chat_claude("):SRC.index("_OPENAI_RESPONSES")]
check("the tool list is rebuilt inside the loop, because it can widen",
      BODY.count("tools = _claude_tools(runner)"), 2)
LOOP = BODY[BODY.index("for _ in range(_MAX_TOOL_ROUNDS):"):]
check("  …once per round", LOOP.count("tools = _claude_tools(runner)"), 1)

# ── 8 · A HOMEOWNER IS UNAFFECTED BY THE MIRROR HALF ─────────────────────────
h = rig()
check("a homeowner never had the mirror and still does not",
      any(n.startswith("ha_tool_") for n in names(h)), False)
check("  …and still cannot reach it by asking",
      "ha_tool_0" not in names(rig(opened=("platform",))))

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

"""
Assist cost/latency bench — run: python3 tests/assist_cost_model_bench.py

Assist Redesign A5 (6 Aug): with the fast-path retired, every command is a model
round-trip, so the big static prefix (doctrine + tool schemas) must be
PROMPT-CACHED to stay fast and cheap (Cost Model doc, 4 Aug: ~60-70% off, and
lower latency). That requires the prompt split into a STATIC doctrine (same every
turn -> cacheable) and a small DYNAMIC context (name/role/memory/where). Plus an
OPTIONAL, off-by-default fast_model hook so a short command CAN route to a cheaper
model without ever dumbing down real reasoning.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import assist                                        # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


HOME = "Test Home"
# Sentinel names that will NOT collide with the doctrine's design-note citations
# (the prompt cites "(Dave, 4 Aug)" etc. — those are static text, not a user name).
U_A = {"id": "a", "name": "Zephyrina"}              # homeowner
U_B = {"id": "b", "name": "Quillon"}                # homeowner (different person)
U_PRO = {"id": "p", "name": "Marisol", "is_admin": True}   # installer

# ── the split: doctrine is STATIC across users at a tier -> cacheable ─────────
d_a = assist._system_doctrine(U_A, HOME)
d_b = assist._system_doctrine(U_B, HOME)
check("doctrine identical across two homeowners (cache hit)", d_a == d_b)
check("doctrine differs by tier (homeowner vs installer)",
      assist._system_doctrine(U_PRO, HOME) != d_a)
check("doctrine interpolates no per-user name",
      "Zephyrina" not in d_a and "Quillon" not in d_a)
check("doctrine still holds the LOOK doctrine", "room_status" in d_a)

# ── context is the small DYNAMIC half: name/role, kept OUT of the cache ───────
c_a = assist._system_context(U_A, {"area_id": "office", "area_name": "Office"})
check("context names the person", "Zephyrina" in c_a)
check("context is small (< 600 chars)", len(c_a) < 600)
check("context carries where-they-are", "Office" in c_a)

# ── the full prompt is doctrine THEN context (static first for auto-caching) ──
full = assist._system_prompt(U_A, HOME, {"area_id": "office", "area_name": "Office"})
check("full prompt = doctrine + context", full == d_a + c_a)

# ── Claude tool list marks the LAST tool for caching, and only it ─────────────
class _Client:
    def entity_registry(self):
        return [{"entity_id": "light.x"}, {"entity_id": "media_player.y"}]


class _Proj:
    def load(self):
        return {"areas": {}}


runner = assist.ToolRunner(_Client(), None, _Proj(), U_A)
ctools = assist._claude_tools(runner)
check("tools present", len(ctools) > 0)
check("LAST tool is cache-marked",
      ctools[-1].get("cache_control") == {"type": "ephemeral"})
check("only the last tool is cache-marked",
      sum(1 for t in ctools if t.get("cache_control")) == 1)

# ── the Claude system field caches the doctrine block, not the context ───────
sysf = assist._claude_system(d_a, c_a)
check("system field is a 2-block list", isinstance(sysf, list) and len(sysf) == 2)
check("doctrine block is cache-marked",
      sysf[0].get("cache_control") == {"type": "ephemeral"} and sysf[0]["text"] == d_a)
check("context block is NOT cache-marked",
      "cache_control" not in sysf[1] and sysf[1]["text"] == c_a)

# ── optional fast_model routing (OFF by default) ─────────────────────────────
MAIN, FAST = "claude-sonnet-4-5", "claude-haiku-4-5"
check("no fast_model -> everything on the main model",
      assist._route_model(MAIN, "", "lights off") == MAIN)
check("fast_model + short command -> fast model",
      assist._route_model(MAIN, FAST, "mute the office") == FAST)
check("fast_model + a QUESTION -> stays on main (real reasoning)",
      assist._route_model(MAIN, FAST, "why is the bedroom quiet?") == MAIN)
check("fast_model + compound -> stays on main",
      assist._route_model(MAIN, FAST, "dim the lights and play jazz") == MAIN)
check("fast_model + long/rich language -> stays on main",
      assist._route_model(MAIN, FAST,
                          "set a relaxed evening scene in the lounge please") == MAIN)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

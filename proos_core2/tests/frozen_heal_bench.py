"""
Frozen-session auto-heal bench — run: python3 tests/frozen_heal_bench.py

Dave, 7 Aug: "have the Apple TV reload itself if this happens again — it seems
common." The FLAPPING wedge (link_unstable) already auto-reloads. The Bedroom
case is the SUSTAINED twin: the media_player sits stuck 'off' while its traffic
witness proves real playback — a single wedge that never reaches the 3-drops
flap threshold, so link_unstable never fires. healthmon's check #4 already
DETECTS this (frozen_session) but only raised a manual "Reload integration"
card. This pins that it now also self-heals — under the SAME guardrails as the
flap heal: gated by auto_heal, cooled down per device (shared with sessmon so
the two detectors can never storm one unit), and only after the sustained
FROZEN_SECS window (never on a blip).

Source-level assertions against the frozen_session block in healthmon._scan.
"""
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
HERE = os.path.dirname(__file__)
SRC = open(os.path.join(HERE, "..", "proos", "healthmon.py"),
           encoding="utf-8").read()

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


# Isolate the frozen_session block: from its marker to the next check (#5).
start = SRC.find("# 4 · frozen integration session")
end = SRC.find("# 5 · witness coverage gap")
blk = SRC[start:end] if start >= 0 and end > start else ""
check("frozen_session block found", bool(blk))

# 1 · it STILL raises the incident with a manual reload action (unchanged)
check("still raises the frozen_session incident",
      '"kind": "frozen_session"' in blk)
check("still offers the one-tap manual reload card",
      '{"kind": "reload", "entity": se' in blk)

# 2 · the auto-heal only lives INSIDE the sustained-window gate (never a blip)
gate_i = blk.find("if now - first >= FROZEN_SECS:")
heal_i = blk.find("_sessmon.heal_due(_sess, se, now)")
reload_i = blk.find("reload_config_entry")
check("sustained-window gate present", gate_i >= 0)
check("auto-heal sits INSIDE the sustained-window gate",
      heal_i > gate_i >= 0 and reload_i > gate_i)

# 3 · gated by auto_heal AND the shared per-device cooldown (no storms)
check("reload gated by AUTO_HEAL", bool(re.search(
    r"if\s*\(AUTO_HEAL and CLIENT is not None[\s\S]{0,120}heal_due\(_sess, se, now\)\)",
    blk)))
check("shares sessmon's per-entity reload cooldown (heal_due on _sess)",
      "_sessmon.heal_due(_sess, se, now)" in blk)

# 4 · it actually reloads the integration for the frozen entity, journaled
check("reloads via homeassistant.reload_config_entry", "reload_config_entry" in blk)
check("reloads the frozen entity id (entity_id: se)",
      '{"entity_id": se}' in blk)
check("journals the auto-heal with reason=frozen_session",
      '"reason": "frozen_session"' in blk and '"action": "reload_integration"' in blk)

# 5 · failure never crashes the scan (swallowed, logged)
tail = blk[reload_i:] if reload_i >= 0 else ""
check("reload failure is caught, not fatal",
      "except Exception" in tail and "frozen reload" in tail)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

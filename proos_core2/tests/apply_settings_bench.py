"""
Apply-recommended-settings bench — run: python3 tests/apply_settings_bench.py

Stage 11 (Dave, 5 Aug): complete the certification — it already knows the right
OPTION values, so let it WRITE them in one tap. Options go through HA's OPTIONS
FLOW (the supported path; direct .storage writes silently no-op for options).

Pins the flow driver (safe by construction: reads the live form, merges only
recognised fields, confirms HA saved, deletes a half-open flow), and the
end-to-end resolve_action('apply_settings') — applies the Frame's art readback +
WoL, reloads, and clears the room's posture incidents immediately (definitive).
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import prepare, healthmon                            # noqa: E402

healthmon.STATE_PATH = os.path.join(tempfile.mkdtemp(), "health.json")

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


DISP = "media_player.family_room_tv"
FLOW = "/api/config/config_entries/options/flow"


FULL_SCHEMA = [
    {"type": "boolean", "name": "ip_control_art_mode", "default": False},
    {"type": "string", "name": "power_on_method", "default": "2"},
    {"type": "integer", "name": "ping_port", "default": 9197}]
# Samsung's REAL init form hides the advanced options behind show_adv_opt.
BASIC_SCHEMA = [
    {"type": "string", "name": "power_on_method", "default": "1"},
    {"type": "string", "name": "app_load_method", "default": "1"}]


class FakeClient:
    """Simulates HA's single-step options flow + entry resolution."""
    def __init__(self, save=True, schema=None):
        self.committed = None
        self.reloaded = None
        self.deleted = False
        self._save = save
        self._schema = FULL_SCHEMA if schema is None else schema

    def resolve_config_entry(self, eid):
        return "entry_samsung" if eid == DISP else None

    def _req(self, method, path, payload=None):
        if method == "POST" and path == FLOW:
            return {"flow_id": "F1", "step_id": "init",
                    "data_schema": self._schema}
        if method == "POST" and path == FLOW + "/F1":
            self.committed = dict(payload or {})
            if not self._save:
                return {"type": "form", "errors": {"base": "boom"}}
            return {"type": "create_entry", "data": dict(payload or {})}
        if method == "DELETE":
            self.deleted = True
            return {}
        if method == "POST" and "reload_config_entry" in path:
            self.reloaded = payload
            return {}
        return {}


# 1. the flow driver applies want, preserves the rest, invents nothing
c = FakeClient()
opts = prepare.apply_recommended(c, "entry_samsung",
                                 {"power_on_method": "1", "ip_control_art_mode": True,
                                  "not_a_field": 7})
check("art readback turned on", opts.get("ip_control_art_mode") is True)
check("power-on set to WoL", opts.get("power_on_method") == "1")
check("an untouched option is preserved (ping_port)", opts.get("ping_port") == 9197)
check("a field the form doesn't have is never sent", "not_a_field" not in (c.committed or {}))

# 2. a flow that doesn't save raises and never leaves itself half-open
fc = FakeClient(save=False)
raised = False
try:
    prepare.apply_recommended(fc, "entry_samsung", {"power_on_method": "1"})
except Exception:
    raised = True
check("a flow that doesn't commit raises", raised)
check("  and the half-open flow is deleted", fc.deleted is True)

# 3. resolve_action('apply_settings') end-to-end on the Frame
healthmon.prepare_entry_fn = lambda disp: {"data": {"is_frame_tv": True}, "options": {}}
for _f, _l in [("art_readback", "Art"), ("power_on_wol", "WoL")]:
    healthmon._ensure(healthmon._iid("prepare", "family_room", _f), {
        "kind": "prepare", "room": "Family Room", "slug": "family_room",
        "severity": "warning", "title": "Family Room — " + _l, "cause": "...",
        "subject": DISP,
        "actions": [{"kind": "apply_settings", "room": "family_room",
                     "label": "Apply recommended settings"}]}, quiet=True)

c2 = FakeClient()
res = healthmon.resolve_action(c2, healthmon._iid("prepare", "family_room", "art_readback"),
                               "apply_settings")
check("apply_settings reports success", res.get("ok") and res.get("did") == "settings_applied")
check("it applied the Frame's art readback + WoL",
      (c2.committed or {}).get("ip_control_art_mode") is True
      and (c2.committed or {}).get("power_on_method") == "1")
check("the entry was reloaded", c2.reloaded is not None)
check("both applyable posture incidents cleared immediately (definitive)",
      healthmon.get(healthmon._iid("prepare", "family_room", "art_readback")) is None
      and healthmon.get(healthmon._iid("prepare", "family_room", "power_on_wol")) is None)

# 4. a non-Frame gets WoL but NOT the Frame-only art readback
healthmon.prepare_entry_fn = lambda disp: {"data": {"is_frame_tv": False}, "options": {}}
healthmon._ensure(healthmon._iid("prepare", "bedroom", "power_on_wol"), {
    "kind": "prepare", "room": "Bedroom", "slug": "bedroom", "severity": "warning",
    "title": "Bedroom — WoL", "cause": "...", "subject": DISP,
    "actions": [{"kind": "apply_settings", "room": "bedroom",
                 "label": "Apply recommended settings"}]}, quiet=True)
c3 = FakeClient()
res3 = healthmon.resolve_action(c3, healthmon._iid("prepare", "bedroom", "power_on_wol"),
                                "apply_settings")
check("a non-Frame applies WoL but never turns on Frame-only art readback",
      res3.get("ok") and (c3.committed or {}).get("power_on_method") == "1"
      and (c3.committed or {}).get("ip_control_art_mode") is not True)

# 5. GUARD: an option hidden behind Samsung's advanced form is NEVER falsely
# cleared. The basic form has no ip_control_art_mode, so art_readback stays.
healthmon.prepare_entry_fn = lambda disp: {"data": {"is_frame_tv": True}, "options": {}}
healthmon._ensure(healthmon._iid("prepare", "study", "art_readback"), {
    "kind": "prepare", "room": "Study", "slug": "study", "severity": "warning",
    "title": "Study — Art", "cause": "...", "subject": DISP,
    "actions": [{"kind": "apply_settings", "room": "study",
                 "label": "Apply recommended settings"}]}, quiet=True)
c4 = FakeClient(schema=BASIC_SCHEMA)
healthmon.resolve_action(c4, healthmon._iid("prepare", "study", "art_readback"),
                         "apply_settings")
check("art readback hidden in the advanced form is NOT falsely cleared",
      healthmon.get(healthmon._iid("prepare", "study", "art_readback")) is not None)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

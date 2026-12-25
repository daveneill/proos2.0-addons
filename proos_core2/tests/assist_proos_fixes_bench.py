"""Assist fixes ProOS things with ProOS doors, and never names or restarts the platform.
Run: python3 core/tests/assist_proos_fixes_bench.py

5 Sep 2026 (register 323). Dave, on Assist unable to clear three Health
cards — it renamed an entity, reloaded the platform's core and offered to
"restart Home Assistant": "assist needs to be able to fix these issues …
and a red flag its addressing Home Assistant." And later, asked to set up
camera witnesses: "this binding isn't something I can configure directly
through these tools … would you like me to check the ProOS documentation".

What is pinned:
  1. _guarded_act, EXTRACTED AND RUN: ha_restart and ha_reload_core are
     refused for everyone (there is no tier argument to loosen it), the
     refusal names ProOS's doors; homeassistant.restart/stop/reload_* via
     ha_call_service are refused the same way; a lock unlock is still
     routed to lock_control (register 266 unchanged); an ordinary act passes
  2. the doctrine: no tier hears the platform's name — the "below Developer"
     qualifier is gone; the platform is never restarted; "isn't something I
     can configure through these tools" and "documentation" are forbidden
  3. the three tools exist (room_record, room_member, incident_fix), are
     pro-gated, and each has a t_ implementation that audits its acts
  4. the awareness bridge serves them, room_member saves through
     _commit_project — the SAME function POST /project now calls — and
     room_record asks healthmon.provisional_reasons for the why
  5. health_incidents hands the model each card's action kinds
  6. Pro's capability registry claims only acts that are tools
"""
import os
import sys

HERE = os.path.dirname(__file__)
ROOT = os.path.join(HERE, "..")
AS = open(os.path.join(ROOT, "proos", "assist.py"), encoding="utf-8").read()
SRV = open(os.path.join(ROOT, "server.py"), encoding="utf-8").read()
PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


# 1. the guard, extracted and run
i = AS.find("_GUARDED_SERVICES = {")
j = AS.find("\ndef _active_tools(", i)
src = AS[i:j]
ns = {}
try:
    exec(src, ns)
    guard = ns["_guarded_act"]
except Exception as e:  # noqa: BLE001
    guard = None
    print("extract failed:", e)
check("_guarded_act extracted", guard is not None)
if guard is None:
    print("\nFAILED: no guard"); sys.exit(1)
r = guard("ha_restart", {})
check("ha_restart is refused", isinstance(r, dict) and "error" in r)
check("  …and the refusal names ProOS's doors", isinstance(r, dict) and all(w in r.get("error", "") for w in ("device_recover", "incident_fix", "room_member", "flag_for_pro")))
check("  …without naming the platform", isinstance(r, dict) and "Home Assistant" not in r.get("error", ""))
check("ha_reload_core is refused", isinstance(guard("ha_reload_core", {}), dict))
for svc in (("homeassistant", "restart"), ("homeassistant", "stop"), ("homeassistant", "reload_all"), ("homeassistant", "reload_core_config")):
    check("ha_call_service %s.%s is refused the same way" % svc, isinstance(guard("ha_call_service", {"domain": svc[0], "service": svc[1]}), dict))
check("  …the dotted spelling too", isinstance(guard("ha_call_service", {"service": "homeassistant.restart"}), dict))
check("the guard takes no tier — there is nothing to loosen for the Developer", "def _guarded_act(tool_name, args):" in AS and "is_owner" not in src)
check("a lock unlock still routes to lock_control (register 266 unchanged)",
      "lock_control" in (guard("ha_call_service", {"domain": "lock", "service": "unlock"}) or {}).get("error", ""))
check("an ordinary act passes", guard("ha_call_service", {"domain": "light", "service": "turn_on"}), None)
check("an ordinary platform tool passes", guard("ha_set_entity", {"entity_id": "x"}), None)
check("the two are not even OFFERED — no door, no doorknob",
      'whole = [t for t in whole if t.get("name") not in _PLATFORM_RESTARTS]' in AS[AS.find("def _active_tools("):AS.find("_ATTR_KEYS = (")])

# 2. the doctrine
d = AS[AS.find("def _system_doctrine("):AS.find("def _system_prompt(")]
check("no tier hears the platform's name — the 'below Developer' qualifier is gone",
      "nobody below Developer" not in d and "NOBODY — at any tier, the Developer" in d)
check("  …the platform is never restarted or reloaded", "ProOS never " in d and "restarts or reloads that platform" in d)
check("  …and the three doors are named in the doctrine", all(w in d for w in ("device_recover", "incident_fix", "room_record", "room_member")))
check("  …'isn't something you can configure through these tools' and 'documentation' are forbidden",
      "isn't something you can configure" in d and "never send them to documentation" in d)

# 3. the tools
for name in ("room_record", "room_member", "incident_fix"):
    check("tool %s is declared" % name, ('{"name": "%s",' % name) in AS)
    check("  …pro-gated", ('"%s":' % name) in AS[AS.find("_TOOL_GATES = {"):AS.find("}", AS.find("_TOOL_GATES = {")) + 1]
          or ('"%s":  {"pro": True}' % name) in AS or ('"%s": {"pro": True}' % name) in AS)
    check("  …implemented", ("def t_%s(self, args):" % name) in AS)
check("room_member audits its act", 'self._audit("room_member", entity=eid, result=out.get("ok"), action=act,' in AS)
check("incident_fix audits its act", 'self._audit("incident_fix", result=not out.get("error"), incident=iid,' in AS)
check("room_member insists on a real action", 'act not in ("set_input", "remove")' in AS)

# 4. the bridge
aw = SRV[SRV.find("def _assist_awareness():"):SRV.find("\ndef ", SRV.find("def _assist_awareness():") + 1)]
check("the bridge serves room_record, room_member and incident_fix",
      '"room_record": _room_record, "room_member": _room_member,' in aw and '"incident_fix": _incident_fix' in aw)
check("room_member saves through _commit_project — the same door as Save Room",
      "st, res = _commit_project(proj, overwrite=True)" in aw)
check("  …and POST /project calls that same function",
      "_st, _res = _commit_project(_proj_body, overwrite=ow)" in SRV and "def _commit_project(body, overwrite=False):" in SRV)
cp = SRV[SRV.find("def _commit_project("):SRV.find("\ndef ", SRV.find("def _commit_project(") + 1)]
check("  …which still re-keys, guards duplicates, folds twins, anchors, saves, mirrors, generates and refreshes — in that order",
      all(w in cp for w in ("reconcile_area_ids", "duplicate_members", "heal_twins", "capture_anchors", "project.save(", "project.mirror(", "generate_committed(", "_c.refresh()"))
      and cp.find("reconcile_area_ids") < cp.find("duplicate_members") < cp.find("heal_twins") < cp.find("capture_anchors") < cp.find("project.save(") < cp.find("project.mirror(") < cp.find("generate_committed(") < cp.find("_c.refresh()"))
check("room_record asks healthmon WHY an activity is provisional", "_hm.provisional_reasons(rec, acts, snap)" in aw)
check("  …and speaks names, keeping ids for room_member only", '"note": "Names are for speech; entity_ids are for room_member only."' in aw)
check("room_member: the display is Pro's to change", 'if eid == rec.get("display") and action == "remove":' in aw)
check("room_member: remove uses the same member strip as the twin fold, then clears the fold note", "project.drop_twins(rec, {eid: None})" in aw and 'rec["folded"].pop(eid, None)' in aw)
check("incident_fix runs Health's own resolve_action", "_healthmon_mod.resolve_action(_client, str(iid or " in aw)

# 5. cards carry their action kinds
check("health_incidents hands the model each card's action kinds", '_row["actions"] = [a.get("kind") for a in (i.get("actions") or [])' in AS)

# 6. the registry claims only real acts
reg = SRV[SRV.find('"act": ['):SRV.find('"audit": [')]
check("Pro's capability registry claims no act without a tool",
      "act_witness" not in reg and "act_restart" not in reg and "act_recommit" not in reg)
for tid in ("device_recover", "room_member", "incident_fix", "room_on", "automation_create"):
    check("  …%s is a tool" % tid, ('{"name": "%s",' % tid) in AS)

print()
if FAIL:
    print("FAILED %d: %s" % (len(FAIL), FAIL)); sys.exit(1)
print("%d checks passed" % PASS)

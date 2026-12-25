"""REGISTER 1988 — Core's KNX doors for Pro. SOURCE checks on server.py (the calls need a platform; proven on the box)."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.environ.get("KNX_SERVER", os.path.join(HERE, "..", "server.py")), encoding="utf-8").read()
fails = 0
def check(name, ok):
    global fails
    if not ok: fails += 1
    print(("  ok    " if ok else "  FAIL  ") + name)
check("GET /knx/status and /knx/plan", 'parts == ["knx", "status"]' in SRC and 'parts == ["knx", "plan"]' in SRC)
check("POST /knx/add, /knx/import, /knx/create", 'parts in (["knx", "add"], ["knx", "import"], ["knx", "create"])' in SRC)
check("…all installer-only", re.search(r'_POST_INSTALLER = \([\s\S]*?"knx/"', SRC) is not None)
check("KNX is added on routing with no interface (the setup answered from proos/knx.py)", "_knx_mod.flow_routing_input()" in SRC and '{"connection_type": "routing"}' in SRC)
check("the project goes through the platform's own upload and reader", '"/api/file_upload"' in SRC and '"knx/project_file_process"' in SRC)
check("the plan is the platform's suggestions (never our own mapping)", '"knx/get_entity_suggestions"' in SRC and "_knx_mod.plan(sug, proj, areas, floors)" in SRC)
check("creation uses only the suggestions Pro was shown", "_KNX_PLAN.get(sid)" in SRC and "Read the plan again first." in SRC)
check("a device per suggestion in its room, then its entity as the platform suggested", '"knx/create_device"' in SRC and '"knx/create_entity", **_knx_mod.entity_request(' in SRC)
check("floors and rooms through the platform's registries", '"config/floor_registry/create"' in SRC and '"config/area_registry/create"' in SRC)
print("\n%d failed" % fails)
sys.exit(1 if fails else 0)

"""REGISTER 1988 — THE KNX IMPORT PLAN (Dave 14 Dec 2026: "yes go" on the New Look KNX mocks; 15:11 "okay go" on the split:
the platform suggests the entities, ProOS adds rooms, Decide, Commanded Only and the creation — design §10).
DRIVEN on proos/knx.py with the platform project reader's own sample project (xknxproject 3.12 test stub smart_linking:
a building with a floor, a corridor, two rooms, placed and unplaced devices, one ETS Function) and suggestions shaped as
the platform's 2026.12.2 knx/get_entity_suggestions answers them (id, suggested_name, group_id, group_name,
secondary_info, platform_options, suggestions{platform: {knx, matched_group_addresses, unmatched}}, metadata, source,
existing_entity_ids)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
fails = 0
def check(name, got, want):
    global fails
    ok = got == want
    if not ok: fails += 1
    print(("  ok    " if ok else "  FAIL  ") + name + ("" if ok else "\n        got  %r\n        want %r" % (got, want)))
try:
    from proos import knx as K
except Exception as e:                                           # noqa: BLE001
    print("  FAIL  proos/knx.py imports: %s" % e); print("\n1 failed"); sys.exit(1)
P = json.load(open(os.path.join(HERE, "fixtures", "knx_smart_linking.json"), encoding="utf-8"))
def S(id_, src, gid, name, opts, cfgs, existing=()):
    return {"id": "%s_%s" % (src, id_), "source": src, "suggested_name": name, "group_id": gid, "group_name": gid,
            "secondary_info": "", "platform_options": opts, "metadata": {}, "existing_entity_ids": list(existing),
            "suggestions": {p: {"knx": c, "matched_group_addresses": [{"address": a, "name": ""} for a in addrs], "unmatched": []}
                            for p, (c, addrs) in cfgs.items()}}
ST = {"write": "1/0/1", "state": "1/0/2"}
SUG = {"suggestions": [
    S("F-1", "functions", "P-04FF-0_BP-4", "Licht 1", ["light"], {"light": ({"ga_switch": ST}, ["1/0/1", "1/0/2"])}),
    S("1.0.1_A", "functional_blocks", "1.0.1", "Schaltaktor A", ["switch", "light", "fan"],
      {"switch": ({"ga_switch": ST}, ["1/1/1"]), "light": ({"ga_switch": ST}, ["1/1/1"]), "fan": ({"ga_switch": ST}, ["1/1/1"])}),
    S("1.0.2_J", "functional_blocks", "1.0.2", "Jalousie", ["cover"], {"cover": ({"ga_up_down": {"write": "2/0/1", "state": None}}, ["2/0/1"])}),
    S("1.1.1_H", "functional_blocks", "1.1.1", "Heizung", ["climate"], {"climate": ({"ga_temperature_current": {"state": "3/0/1"}}, ["3/0/1"])}),
    S("1.1.2_L", "functional_blocks", "1.1.2", "LED", ["light"], {"light": ({"ga_switch": ST}, ["1/2/1"])}, existing=["light.led"]),
    S("1.1.3_S", "functional_blocks", "1.1.3", "Schalter 1", ["switch"], {"switch": ({"ga_switch": ST}, ["1/3/1"])}),
    S("x", "functional_blocks", "9.9.9", "No platform", ["light"], {}),
]}
sp = K.spaces(P)
check("the ETS building: corridor Flur sits on floor Etage 1 and is its own room", (sp["P-04FF-0_BP-4"]["floor"], sp["P-04FF-0_BP-4"]["room"]), ("Etage 1", "P-04FF-0_BP-4"))
check("…a building part is not a room", sp["P-04FF-0_BP-2"]["room"], None)
AREAS = [{"area_id": "buero", "name": "büro"}, {"area_id": "bedroom", "name": "Bedroom"}, {"area_id": "living_room", "name": "Living Room"}, {"area_id": "kitchen", "name": "Kitchen"}]
check("room match: exact, case-blind (Büro = büro)", K.match_room("Büro", AREAS)["how"], "exact")
check("room match: close — Master Bed ~ Bedroom, a suggestion", [K.match_room("Master Bed", AREAS)[k] for k in ("area_id", "how")], ["bedroom", "close"])
check("room match: close — Living ~ Living Room", K.match_room("Living", AREAS)["area_id"], "living_room")
check("room match: nothing like it — a new room", K.match_room("Technikraum", AREAS), {"area_id": None, "name": None, "how": "new"})
PL = K.plan(SUG, P, AREAS, [])
D = {d["id"]: d for d in PL["devices"]}
check("a suggestion with no usable platform is dropped, the rest kept", sorted(D), sorted(["functions_F-1", "functional_blocks_1.0.1_A", "functional_blocks_1.0.2_J", "functional_blocks_1.1.1_H", "functional_blocks_1.1.2_L", "functional_blocks_1.1.3_S"]))
check("an ETS Function lands in its space (Flur)", D["functions_F-1"]["room"], "P-04FF-0_BP-4")
check("a channel lands where ETS placed its device (1.0.1 → Technikraum)", D["functional_blocks_1.0.1_A"]["room"], "P-04FF-0_BP-6")
check("a device ETS never placed has no room", D["functional_blocks_1.1.3_S"]["room"], None)
check("more than one platform offered → Decide, the platform's first as the default", [D["functional_blocks_1.0.1_A"][k] for k in ("decide", "platform", "options")], [True, "switch", ["switch", "light", "fan"]])
check("one platform → nothing to decide", D["functions_F-1"]["decide"], False)
check("a blind with no state address is Commanded Only", D["functional_blocks_1.0.2_J"]["commanded_only"], True)
check("…a light with a state address is not; a climate reading its temperature is not", [D["functions_F-1"]["commanded_only"], D["functional_blocks_1.1.1_H"]["commanded_only"]], [False, False])
check("types follow the platform (Health groups the same way)", [D[k]["type"] for k in ("functions_F-1", "functional_blocks_1.0.2_J", "functional_blocks_1.1.1_H", "functional_blocks_1.0.1_A")], ["Lighting", "Blinds", "Climate", "Fans & Switches"])
check("evidence words: Function / Channel", [D["functions_F-1"]["source"], D["functional_blocks_1.0.1_A"]["source"]], ["Function", "Channel"])
check("an entity already on those addresses is named", D["functional_blocks_1.1.2_L"]["existing"], ["light.led"])
R = {r["id"]: r for r in PL["rooms"]}
check("rooms are only those devices land in", sorted(r["name"] for r in PL["rooms"]), ["Büro", "Flur", "Technikraum"])
check("Büro matches the home's büro exactly; Technikraum is new", [R["P-04FF-0_BP-5"]["match"]["how"], R["P-04FF-0_BP-6"]["match"]["how"]], ["exact", "new"])
check("ETS floor Etage 1 is a new ProOS floor", PL["floors_new"], ["Etage 1"])
check("counts: decide 1, unplaced 1, already 1", [PL["decide"], PL["unplaced"], PL["already"]], [1, 1, 1])
check("per type", PL["counts"], {"Lighting": 2, "Blinds": 1, "Climate": 1, "Fans & Switches": 2})
PL2 = K.plan(SUG, P, AREAS, [{"floor_id": "etage_1", "name": "etage 1"}])
check("an existing floor of the same name is used, not a new one", (PL2["floors_new"], {r["floor_id"] for r in PL2["rooms"]}), ([], {"etage_1"}))
ER = K.entity_request(D["functional_blocks_1.0.1_A"], SUG["suggestions"][1], "fan", "dev123")
check("the entity is created as the platform suggested it, named after its device", ER, {"platform": "fan", "data": {"entity": {"name": None, "device_info": "dev123", "entity_category": None}, "knx": {"ga_switch": ST}}})
check("the setup answer for a box with no interface yet: routing on the standard group", K.flow_routing_input(), {"individual_address": "0.0.240", "routing_secure": False, "multicast_group": "224.0.23.12", "multicast_port": 3671})
print("\n%d failed" % fails)
sys.exit(1 if fails else 0)

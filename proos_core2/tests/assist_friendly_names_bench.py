"""
Assist friendly-name payloads — run: python3 tests/assist_friendly_names_bench.py

Summary Review E5 (13 Aug). Dave: "Friendly names across the board, not
entities — the rule means when Assist is communicating it is also using
friendly words and can't leak by mistake." The model USUALLY translates an
entity_id into a name; nothing GUARANTEED it, because some tool payloads
handed back bare ids. The fix is architectural, not vigilance: every state a
tool returns carries the device's friendly NAME beside its id, so the words
are always in the model's hand at the moment it speaks. Ids stay — they are
identity (tool calls run on them); names are speech.

WHAT KIND OF BENCH THIS IS: these checks CALL the code — _slim_state, the
verify checker, get_states, rooms_overview — with a fake client, and read
the payloads that come back. No grepping (register 101).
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


STATES = {
    "light.office_desk": {"entity_id": "light.office_desk", "state": "on",
                          "attributes": {"friendly_name": "Office Desk Lamp",
                                         "brightness": 180}},
    "media_player.office_tv": {"entity_id": "media_player.office_tv",
                               "state": "off",
                               "attributes": {"friendly_name": "Office TV"}},
    # a state with NO friendly_name — the name field must not invent one
    "sensor.bare": {"entity_id": "sensor.bare", "state": "1", "attributes": {}},
}


class FakeClient:
    def snapshot(self, ids):
        return {e: STATES.get(e) for e in ids}

    def area_registry(self):
        return [{"area_id": "office", "name": "Office"}]

    def entity_registry(self):
        return []

    def device_registry(self):
        return []


class FakeProject:
    @staticmethod
    def load():
        return {"areas": {"office": {"area_id": "office", "name": "Office",
                                     "committed": False,
                                     "display": "media_player.office_tv"}}}


runner = assist.ToolRunner(FakeClient(), None, FakeProject,
                           {"id": "u1", "name": "T", "is_admin": True})

# 1 · _slim_state — the ONE mechanism every state payload flows through —
#     promotes the friendly name to a first-class field beside the state.
s = assist._slim_state(STATES["light.office_desk"])
check("_slim_state carries the friendly name as a first-class field",
      s.get("name") == "Office Desk Lamp")
check("  and never invents one when the device has none",
      "name" not in assist._slim_state(STATES["sensor.bare"])
      or assist._slim_state(STATES["sensor.bare"]).get("name") is None)

# 2 · get_states — the payload the model reads most — names ride the ids.
out = runner.t_get_states({"entity_ids": ["light.office_desk",
                                          "media_player.office_tv"]})
check("get_states: every state carries its name beside its id",
      all((v or {}).get("name") for v in out["states"].values()))

# 3 · verify results — a failure sentence needs the device's NAME at hand,
#     or the model reads the entity_id back to the user.
res = runner._check_once(
    [{"entity_id": "light.office_desk", "expect_state": "off"}],
    ["light.office_desk"])
check("verify: a result names the device beside its entity_id",
      res and res[0].get("name") == "Office Desk Lamp")
check("  and still carries the id — identity is not display",
      res and res[0].get("entity_id") == "light.office_desk")

# 4 · rooms_overview members — already named via their live state; pinned so
#     the guarantee cannot regress.
ov = runner.t_rooms_overview({})
mem = ov["rooms"][0]["members"][0]
check("rooms_overview: a member carries its friendly name",
      mem.get("name") == "Office TV")

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

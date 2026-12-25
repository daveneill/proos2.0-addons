"""lock_control · scene_apply · scene_delete — the guarded tools, driven.
Run: python3 tests/assist_lock_apply_delete_bench.py

STAGE 6 BUILD 6 (16 Aug 2026). Next three of the audit's unbenched tools,
picked by stakes: the tool that moves DOOR LOCKS, the tool that fires a
whole scene (devices + music + activity companions), and the destructive
one. Their rails were all code-only with no proof.

RAILS DRIVEN — the real tools with a fake HA:
 lock_control:
  1. only lock.* entities are accepted
  2. a homeowner can NEVER unlock through chat — the classic smart-home
     hole; refused with the words, nothing fired, nothing audited
  3. a homeowner CAN lock (locking is safe); fired + audited
  4. a Pro tier can unlock; fired + audited with the action
  5. an unknown action is refused, nothing fired
 scene_apply:
  6. it delegates to the ONE shared apply path (chat and dashboard taps
     must behave identically — the product's own law), passes the result
     through, audits, and orders verify next
  7. a failed apply passes the error through undressed — no audit, no
     invented success
 scene_delete:
  8. a scene Assist didn't create is refused — DELETE never fires
  9. an Assist scene deletes by its CONFIG id (not the name-derived
     entity id), reloads, clears the music sidecar, and audits
 10. a delete failure is an error, never a false ok
"""
import json
import os
import sys
import tempfile

os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_lad_")
HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import assist                                        # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


class Client:
    def __init__(self):
        self.fired = []

    def _req(self, method, path, data=None):
        self.fired.append((method, path))
        return {}


AUDITS = []
HOME = {"id": "u1", "role": "member"}
PRO = {"id": "t1", "tech": True, "is_admin": True}


def runner(user):
    r = object.__new__(assist.ToolRunner)
    r.client = Client()
    r.user = user
    r.ws_call = None
    r.project = None
    r.ma = None
    r.actions = []
    r._audit = lambda tool, **kw: AUDITS.append((tool, kw))
    r._scene_cfg_id = lambda eid: eid.split("scene.", 1)[-1]
    return r


# ── lock_control ───────────────────────────────────────────────────────────
r = runner(HOME)
out = r.t_lock_control({"entity_id": "switch.door", "action": "lock"})
check("only lock.* entities are accepted",
      "must be a lock" in str(out.get("error", "")))

AUDITS.clear()
# REWRITTEN 23 Aug 2026 (reg 266): the old law said a homeowner may
# NEVER unlock. Dave ruled the consent path — anyone logged in may,
# but the tool refuses to run without the user's explicit yes in this
# conversation. The hole the old pin guarded (a voice or a misread
# opening a door SILENTLY) is still guarded: without the yes, nothing
# fires and nothing is audited.
r = runner(HOME)
out = r.t_lock_control({"entity_id": "lock.front", "action": "unlock"})
check("unlock without the user's explicit yes ASKS — never fires",
      bool(out.get("needs_confirmation")))
check("  …nothing fired", r.client.fired, [])
check("  …nothing audited", AUDITS, [])
r = runner(HOME)
r.consent_ok = True    # 5 Oct 2026: the yes is proven by Core, not only flagged
out = r.t_lock_control({"entity_id": "lock.front", "action": "unlock",
                        "confirmed": True})
check("with the user's yes, a homeowner CAN unlock (Dave's ruling)",
      out.get("ok") is True
      and r.client.fired == [("POST", "/api/services/lock/unlock")])

r = runner(HOME)
out = r.t_lock_control({"entity_id": "lock.front", "action": "lock"})
check("a homeowner CAN lock — locking is safe",
      out.get("ok") is True
      and r.client.fired == [("POST", "/api/services/lock/lock")])
check("  …and it is audited", AUDITS[-1][0], "lock_control")

r = runner(PRO)
out = r.t_lock_control({"entity_id": "lock.front", "action": "unlock"})
check("a Pro tier is asked for the user's yes too — the login is not "
      "the consent", bool(out.get("needs_confirmation"))
      and r.client.fired == [])
r = runner(PRO)
r.consent_ok = True    # 5 Oct 2026: the yes is proven by Core, not only flagged
out = r.t_lock_control({"entity_id": "lock.front", "action": "unlock",
                        "confirmed": True})
check("  …and with it, a Pro tier can unlock",
      out.get("ok") is True
      and r.client.fired == [("POST", "/api/services/lock/unlock")])
check("  …audited with the action", AUDITS[-1][1].get("action"), "unlock")

r = runner(PRO)
out = r.t_lock_control({"entity_id": "lock.front", "action": "toggle"})
check("an unknown action is refused, nothing fired",
      "must be lock or unlock" in str(out.get("error", ""))
      and r.client.fired == [])

# ── scene_apply ────────────────────────────────────────────────────────────
_real_apply = assist.apply_scene
CALLS = []


def fake_apply(client, ws_call, project, ma, eid, user):
    CALLS.append(eid)
    return dict(fake_apply.result)


assist.apply_scene = fake_apply
try:
    fake_apply.result = {"ok": True, "music": True}
    AUDITS.clear()
    r = runner(PRO)
    out = r.t_scene_apply({"scene_entity_id": "scene.proos_assist_dinner"})
    check("scene_apply delegates to the ONE shared apply path",
          CALLS, ["scene.proos_assist_dinner"])
    check("  …passes the result through and audits with the music flag",
          out.get("ok") is True and AUDITS[-1][0] == "scene_apply"
          and AUDITS[-1][1].get("music") is True)
    check("  …and orders verify next",
          "verify" in str(out.get("next", "")))

    fake_apply.result = {"error": "no such scene"}
    AUDITS.clear()
    out = runner(PRO).t_scene_apply({"scene_entity_id": "scene.x"})
    check("a failed apply passes the error through undressed",
          out.get("error"), "no such scene")
    check("  …no audit, no invented success",
          (AUDITS, out.get("ok")), ([], None))
finally:
    assist.apply_scene = _real_apply

# ── scene_delete ───────────────────────────────────────────────────────────
r = runner(PRO)
out = r.t_scene_delete({"scene_entity_id": "scene.hand_made"})
check("a scene Assist didn't create is refused",
      "can only delete scenes ProOS Assist created" in str(out.get("error", "")))
check("  …DELETE never fires", r.client.fired, [])

# seed a music-companion sidecar record for the scene about to die
with open(assist._SCENE_MUSIC_PATH, "w", encoding="utf-8") as fh:
    json.dump({"scene.proos_assist_dinner": {"query": "jazz",
                                             "area_id": "office"}}, fh)
AUDITS.clear()
r = runner(PRO)
out = r.t_scene_delete({"scene_entity_id": "scene.proos_assist_dinner"})
check("an Assist scene deletes by its CONFIG id and reloads",
      r.client.fired,
      [("DELETE", "/api/config/scene/config/proos_assist_dinner"),
       ("POST", "/api/services/scene/reload")])
check("  …reports what it deleted",
      out.get("deleted"), "scene.proos_assist_dinner")
check("  …clears the music sidecar with it",
      "scene.proos_assist_dinner" in assist._scene_music_load(), False)
check("  …and audits", AUDITS[-1][0], "scene_delete")


class BoomClient(Client):
    def _req(self, method, path, data=None):
        raise RuntimeError("storage read-only")


r = runner(PRO)
r.client = BoomClient()
out = r.t_scene_delete({"scene_entity_id": "scene.proos_assist_dinner"})
check("a delete failure is an error, never a false ok",
      "storage read-only" in str(out.get("error", "")) and "deleted" not in out)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

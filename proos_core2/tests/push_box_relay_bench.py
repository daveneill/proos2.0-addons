"""The box may relay an alert to a ProOS phone; nobody else may send to a token.
Run: python3 core/tests/push_box_relay_bench.py

4 Sep 2026 (register 309). Register 237 locked POST /push to signed-in
installers so a stranger could not send to any device token. Right
instinct, wrong door: HOME ASSISTANT ITSELF posts every notification to
/push with no ProOS login — that is the third-party push contract — and was
refused. Dave built his first notification in Pro, deleted the official HA
app, and nothing arrived: "this needs to work."

What is pinned:
  1. the box's POST reaches do_POST (the 401 wall lets a POST to /push by)
  2. the floor verifies the body against HA's own registrations, once
  3. _push_registration, EXTRACTED AND RUN against a fake HA store:
       - a real ProOS phone (webhook + token match, ProOS bundle id) passes
       - a wrong token is refused (a stranger who guessed a webhook id)
       - a wrong webhook id is refused
       - the official HA app's registration is refused (not a ProOS bundle)
       - an empty body is refused; a missing store is refused, not a crash
  4. the Apple topic is the phone's own bundle id; a …ProOS.dev build goes
     to Apple's sandbox, anything else to production (or the configured env)
  5. every outcome is logged as one line the next reader can find
  6. the installer gate is still in the arm (a logged-in stranger without
     installer rights and without a box body is refused)
  7. push/config no longer demands a topic (the phone names it)
"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
SRC = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


def arm(marker, size=2600):
    i = SRC.find(marker)
    return SRC[i:i + size] if i >= 0 else ""


# 1. the wall lets the POST by
# RE-PINNED 21 Oct 2026 (969w), cause recorded: the open room-photo path was added to the wall above the push line,
# pushing it past the old 2200-character window. Same wall, same lines checked; the window is wider.
auth_fn = arm("    def _auth(self):", 3200)
check("the 401 wall lets a POST to /push (and /push/forget) through to do_POST",
      'if path in ("push", "push/forget") and self.command == "POST":' in auth_fn and "return True" in auth_fn)
check("  …and only the POST (a GET is not public)", 'path in ("push", "push/forget") and self.command == "POST"' in auth_fn)

# 2. the floor verifies once
floor = arm("    def do_POST(self):", 1800)
check("the floor verifies an unauthenticated POST /push against HA's registrations",
      'if parts in (["push"], ["push", "forget"]) and getattr(self, "_user", None) is None:' in floor
      and "_push_registration(_pb)" in floor)
check("  …refuses with a reason when it is not a ProOS phone",
      '"not a registered ProOS phone"' in floor and "refused: not a registered ProOS phone" in floor)
check("  …and carries the verified body to the arm instead of reading it twice",
      "self._box_push = (_pb, _reg)" in floor)

# 3. extract and run _push_registration
i = SRC.find("def _push_registration(")
j = SRC.find("\ndef _push_rate_ok(", i)
fn_src = SRC[i:j]
check("_push_registration extracted", bool(fn_src) and "return None" in fn_src)
tmp = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False)
store = {"data": {"entries": [
    {"domain": "mobile_app", "data": {"webhook_id": "wh-proos", "app_id": "au.com.protechsystems.ProOS.dev",
                                       "device_name": "Kitchen iPad", "app_data": {"push_token": "tok-proos"}}},
    {"domain": "mobile_app", "data": {"webhook_id": "wh-ha", "app_id": "io.robbie.HomeAssistant",
                                       "device_name": "Dave's iPad", "app_data": {"push_token": "tok-ha"}}},
    {"domain": "music_assistant", "data": {"url": "x"}},
]}}
json.dump(store, tmp); tmp.close()
ns = {"json": json, "_HA_STORAGE_ENTRIES": tmp.name, "_PUSH_APP_PREFIX": "au.com.protechsystems.ProOS",
      "print": lambda *a, **k: None}
exec(fn_src if i >= 0 else "def _push_registration(b):\n    return 'NOT IN SERVER'", ns)
reg = ns["_push_registration"]
good = reg({"push_token": "tok-proos", "registration_info": {"webhook_id": "wh-proos"}})
check("a real ProOS phone passes", isinstance(good, dict) and good.get("app_id") == "au.com.protechsystems.ProOS.dev")
check("  …and comes back with its name for the log", isinstance(good, dict) and good.get("device_name") == "Kitchen iPad")
check("a wrong token is refused", reg({"push_token": "guess", "registration_info": {"webhook_id": "wh-proos"}}), None)
check("a wrong webhook id is refused", reg({"push_token": "tok-proos", "registration_info": {"webhook_id": "wh-x"}}), None)
check("the official HA app's registration is refused (not a ProOS bundle)",
      reg({"push_token": "tok-ha", "registration_info": {"webhook_id": "wh-ha"}}), None)
check("an empty body is refused", reg({}), None)
ns["_HA_STORAGE_ENTRIES"] = "/nonexistent/store.json"
check("a missing store refuses, it does not crash",
      reg({"push_token": "tok-proos", "registration_info": {"webhook_id": "wh-proos"}}), None)
os.unlink(tmp.name)

# 4. topic and environment from the phone itself
# (Window widened and two pins rewritten, register 893, not weakened: the arm grew a comment and a per-server key.
# The rules are unchanged — a …ProOS.dev build goes to Apple's test server, a shop build to the live one — and the
# key now follows the server; push_one_key_per_server_bench RUNS that choice.)
push_arm = arm('if parts == ["push"]:', 5200)
check("the Apple topic is the phone's own bundle id", 'topic=reg["app_id"]' in push_arm)
check("a …ProOS.dev build goes to Apple's sandbox",
      '_env = "sandbox" if reg["app_id"].endswith(".dev") else "production"' in push_arm)
check("a shop build goes to Apple's live server, signed with that server's key", 'cred = _apns_cred(_env)' in push_arm)

# 5. every outcome logged
for what in ("no Apple push key loaded in Core", "rate limit reached", "delivered to Apple", "Apple rejected", "failed:"):
    check("the log names the outcome: %s" % what, ("push · {who} → " + what) in push_arm or ("→ " + what) in push_arm)

# 6. the installer gate survives for a logged-in caller with no box body
check("a logged-in caller who is not an installer and carries no box body is refused",
      '_bp is None and not (users and _u and' in push_arm and '"installer access required"' in push_arm)
check("  …and an installer's own post is verified the same way",
      "reg = _push_registration(b)" in push_arm)

# 7. push/config no longer demands a topic
cfg = SRC[SRC.rfind('if parts == ["push", "config"]:'):][:2500]  # the POST arm (the GET is a status read)
check("push/config requires the key, key id and team id",
      '("p8", p8), ("key_id", key_id),' in cfg and '("team_id", team_id)) if not v]' in cfg)
check("  …and no longer refuses without a topic", '("team_id", team_id), ("topic", topic)) if not v]' not in cfg)

# 8. one phone, one registration (register 313)
check("a delivered alert sweeps the phone's ghost registrations", "_push_prune_ghosts(reg)" in push_arm)
i8 = SRC.find("def _push_prune_ghosts("); j8 = SRC.find("\ndef _push_forget(", i8)
prune_src = SRC[i8:j8] if i8 >= 0 else ""
check("the sweep keeps the registration just used and only removes OLDER ones of the same device id",
      'e.get("entry_id") == keep' in prune_src and 'd.get("device_id") != dev' in prune_src
      and '(e.get("created_at") or 0) >= (reg.get("created_at") or 0)' in prune_src)
check("  …only ProOS registrations, never the official app's", '.startswith(_PUSH_APP_PREFIX)' in prune_src)
check("  …through Core's own Home Assistant access", '/api/config/config_entries/entry/%s' in prune_src)
check("  …once per phone per run", "_push_pruned.add(keep)" in prune_src)
check("  …and a failure is logged, not raised", "ghost sweep failed" in prune_src)
forget_arm = arm('if parts == ["push", "forget"]:', 1200)
check("a phone signing out can ask the box to forget it", "_push_forget(reg)" in forget_arm)
check("  …verified exactly like an alert (webhook id + device token)", "_push_registration(b)" in forget_arm and '"not a registered ProOS phone"' in forget_arm)
check("  …and the registration check now carries what the sweep needs", '"entry_id": e.get("entry_id")' in fn_src and '"device_id": d.get("device_id")' in fn_src)

print()
if FAIL:
    print("FAILED %d: %s" % (len(FAIL), FAIL)); sys.exit(1)
print("%d checks passed" % PASS)

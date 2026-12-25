"""
Music pairing-admin bench — run: python3 tests/ma_pairing_admin_bench.py

Dave, 9 Aug 2026: "we don't use HA... why is this not standard, will this
happen on every installation?" IT WOULD HAVE: the white-label engine mints
the platform's discovery token with role "user", and the platform's
integration needs an admin call on every play — dead music on every install,
silently. RE-PINNED 13 Sep 2026, register 445 (Build E of the mirror
programme): until 1.0.637 Core promoted that user itself over a forged
ingress channel (X-Remote-User-* headers naming a platform admin). That
channel is deleted. Now Core CONFIRMS on the platform's own link: it asks the
engine for its users; a refusal for want of admin is the finding, printed at
boot and shown in Pro; a promotion (possible only when the link is admin —
a pasted engine token) is READ BACK before it is called done.

RULES PINNED
 1. role "user"  -> promoted via auth/user/update {user_id, role: admin},
    and read back: "promoted" only when the engine then says admin
 2. role "admin" -> untouched (idempotent — safe on every boot forever)
 3. user absent  -> the list answered (admin-only), so the link has admin:
    link_admin_no_pairing_user with the engine's users by name and role,
    nothing invented, no write (re-pinned register 447: the box said
    "no_pairing_user" and nothing more)
 4. the engine refuses for want of admin -> state not_admin with the plain
    sentence, no write, nothing dressed up
 5. Command names are THE CONFIRMED ones from music_assistant_client source
    (auth.py): list "auth/users", update "auth/user/update" — never guessed;
    every admin command runs on the ONE connection — no identity headers,
    no ingress port anywhere in ma.py / ma_ws.py
 6. The boot hook follows the DISCOVERY RECORD, not the music_assistant
    option, and prints the finding either way
"""
import os
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
from proos.ma import MaCommissioner, MaUnavailable              # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


class _Client:
    def __init__(self, mc):
        self.mc = mc

    def __enter__(self):
        return self

    def __exit__(self, *a):
        pass

    def command(self, command, **args):
        self.mc.calls.append((command, args))
        if self.mc.refuse:
            raise RuntimeError("22 Admin access required")
        if command == "auth/users":
            return [dict(u) for u in self.mc.users]
        if command == "auth/user/update":
            for u in self.mc.users:
                if u.get("user_id") == args.get("user_id") and self.mc.take:
                    u["role"] = args.get("role")
            return {}
        return {}


def mk(users, refuse=False, take=True):
    mc = MaCommissioner(lambda: ("h", 8095, "t"))
    mc.calls, mc.users, mc.refuse, mc.take = [], users, refuse, take
    mc._client = lambda: _Client(mc)
    return mc


# 1 · user role -> promoted, read back
mc = mk([{"user_id": "u1", "username": "homeassistant_system", "role": "user"},
         {"user_id": "u2", "username": "dave", "role": "admin"}])
r = mc.pairing_admin()
check("role user -> promoted (read back: admin)", r.get("state") == "promoted" and r.get("ok") is True and r.get("now") == "admin")
check("  via auth/user/update with user_id + role admin",
      ("auth/user/update", {"user_id": "u1", "role": "admin"}) in mc.calls)
check("  list rode the CONFIRMED command name", mc.calls[0] == ("auth/users", {}))
check("  and the users were listed AGAIN after the write — a read-back, not a claim",
      [c[0] for c in mc.calls] == ["auth/users", "auth/user/update", "auth/users"])
mc = mk([{"user_id": "u1", "username": "homeassistant_system", "role": "user"}], take=False)
r = mc.pairing_admin()
check("  a promotion the engine did not take is NOT called done",
      r.get("ok") is False and r.get("state") == "promotion_not_taken")

# 2 · already admin -> idempotent no-op
mc = mk([{"user_id": "u1", "username": "homeassistant_system", "role": "admin"}])
r = mc.pairing_admin()
check("already admin -> untouched (safe on every boot)",
      r.get("state") == "already_admin"
      and all(c[0] != "auth/user/update" for c in mc.calls))

# 3 · absent -> honest, no write
mc = mk([{"user_id": "u2", "username": "dave", "role": "admin"}])
r = mc.pairing_admin()
check("pairing user absent -> the link HAS admin (the list answered), nothing written, the engine's users named (register 447)",
      r.get("state") == "link_admin_no_pairing_user"
      and r.get("users") == [{"username": "dave", "role": "admin"}]
      and all(c[0] != "auth/user/update" for c in mc.calls))

# 4 · refused for want of admin -> the finding, plainly
mc = mk([], refuse=True)
r = mc.pairing_admin()
check("the engine's refusal is the finding: not_admin, the plain sentence, no write",
      r.get("ok") is False and r.get("state") == "not_admin"
      and r.get("fix") == MaCommissioner.NOT_ADMIN and len(mc.calls) == 1)
raised = None
try:
    mc.remove_provider("spotify--1")
except Exception as e:                                            # noqa: BLE001
    raised = e
check("  every admin command says the same sentence when refused",
      isinstance(raised, MaUnavailable) and str(raised) == MaCommissioner.NOT_ADMIN)
check("  the sentence names ProOS Music and the two real doors, never the platform",
      "ProOS Music" in MaCommissioner.NOT_ADMIN and "Home Assistant" not in MaCommissioner.NOT_ADMIN
      and "user management" in MaCommissioner.NOT_ADMIN and "token" in MaCommissioner.NOT_ADMIN)

# 5 · one connection, no second channel
MA = open(os.path.join(HERE, "..", "proos", "ma.py"), encoding="utf-8").read()
WS = open(os.path.join(HERE, "..", "proos", "ma_ws.py"), encoding="utf-8").read()


def bare(src):
    return "\n".join(l for l in src.splitlines() if not l.lstrip().startswith("#"))


check("no identity headers, no ingress port, no ingress_user anywhere in the engine client",
      all(w not in bare(WS) for w in ("X-Remote-User", "ingress_user", "ingress_hdrs"))
      and all(w not in bare(MA) for w in ("X-Remote-User", "ingress_user", "INGRESS_PORT",
                                           "save_provider_admin", "172.30.32.1")))
check("  the client always authenticates with its token when the engine asks",
      "if schema >= AUTH_SCHEMA:" in WS)

# 6 · server wiring pins
S = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
check("boot hook follows the discovery record, NOT the music_assistant option",
      "_music_pairing_boot" in S
      and S.index("_music_pairing_boot") < S.index('ma_enabled = bool(cfg.get("music_assistant"'))
check("  retried + deferred so a slow Music boot never blocks Core",
      "for _n in range(8):" in S and "_t.sleep(45 if _n else 20)" in S)
check("  and prints the finding when the engine refuses",
      '"not_admin"' in S and "NOT ADMIN on the platform's own link" in S)
check("on-demand endpoint exists and is a read-back",
      'parts == ["music", "pairing", "ensure"]' in S and "_ma.pairing_admin()" in S)
check("promotion is journaled as an auto_heal",
      '"action": "music_pairing_promoted"' in S)
check("no server code names the forged identity or the admin-user store",
      all(w not in bare(S) for w in ("_ma_ingress_identity", "_load_ma_admin_user",
                                     "_save_ma_admin_user", '"admin-user"', "ensure_pairing_admin")))
check("  the admin-user object a previous build wrote is dropped at boot",
      "def _strip_ma_admin_user" in S and "\n_strip_ma_admin_user()" in S)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

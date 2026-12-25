"""
Orphan-prune bench — run: python3 tests/orphan_prune_bench.py

When the generator stops producing an activity (e.g. watch_<avr> after the AVR
stopped being a watchable source, 5 Aug), the old script must be REMOVED on
re-commit — not left for the installer to hand-delete (which is what Dave had to
do). generator._prune_orphans deletes ProOS scripts for a room that the current
plan no longer includes, but ONLY when provably unedited (stored proos_hash still
matches content) — a hand-edited orphan is protected, same safety as twin-dedup.
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import generator                                     # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


class FakeClient:
    def __init__(self, scripts):
        self.scripts = dict(scripts)
        self.deleted = []

    def render_template(self, _tmpl):
        return json.dumps(["script." + o for o in self.scripts])

    def get_script(self, oid):
        return self.scripts.get(oid)

    def delete_script(self, oid):
        if oid in self.scripts:
            del self.scripts[oid]
            self.deleted.append(oid)
            return True
        return False


def mkcfg(source, edited=False):
    cfg = {"alias": "Watch " + source,
           "sequence": [{"service": "script.x", "data": {"s": source}}],
           "variables": {"proos_kind": "watch_source", "proos_source": source}}
    cfg["variables"]["proos_hash"] = "EDITED_DIFFERENT" if edited else generator._content_hash(cfg)
    return cfg


off = {"alias": "TV Off", "sequence": [{"service": "script.off"}], "variables": {}}
off["variables"]["proos_hash"] = generator._content_hash(off)

existing = {
    "proos_lr_watch_atv":    mkcfg("media_player.atv"),          # planned, unedited
    "proos_lr_watch_marantz": mkcfg("media_player.marantz"),     # ORPHAN, unedited
    "proos_lr_watch_edited": mkcfg("media_player.old", edited=True),  # ORPHAN, hand-edited
    "proos_lr_tv_off":       off,                                # planned
}
client = FakeClient(existing)
planned = {"proos_lr_watch_atv", "proos_lr_tv_off"}             # marantz + edited are NOT planned

pruned = generator._prune_orphans(client, "TMPL", planned)

check("the unedited orphan (watch_marantz) is pruned", "proos_lr_watch_marantz" in pruned)
check("  and delete_script was actually called for it",
      "proos_lr_watch_marantz" in client.deleted
      and "proos_lr_watch_marantz" not in client.scripts)
check("a planned activity is kept",
      "proos_lr_watch_atv" not in pruned and "proos_lr_watch_atv" in client.scripts)
check("the TV Off activity is kept",
      "proos_lr_tv_off" not in pruned and "proos_lr_tv_off" in client.scripts)
check("a HAND-EDITED orphan is PROTECTED (never clobbered)",
      "proos_lr_watch_edited" not in pruned and "proos_lr_watch_edited" in client.scripts)

# safety: an empty existing list prunes nothing
c2 = FakeClient({})
check("nothing to prune -> no deletes", generator._prune_orphans(c2, "T", set()) == [])

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

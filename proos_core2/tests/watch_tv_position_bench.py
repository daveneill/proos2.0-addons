"""
watch_tv position bench — run: python3 tests/watch_tv_position_bench.py

Dave, 9 Aug 2026: "seems with the displays in each area they can't be
arranged?" The Devices & AV drag IS the activity order (register entry 20) —
but Core always APPENDED watch_tv last, so the display's slot could never
place it. RULES PINNED:
 1. display_pos inserts watch_tv at the display's slot among the WATCHABLE
    source activities.
 2. No slot (None / legacy record / display not a source) -> appended last —
    byte-identical to the old behaviour.
 3. An oversized slot clamps to the end, never crashes.
 4. tv_off ALWAYS stays last, wherever watch_tv lands.
 5. project.py computes the slot from the record: index among sources with
    the avswitch and the display itself not counted.
"""
import os
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import discovery, activities                          # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


D = discovery.Device


def cl(pos, n=2):
    srcs = [D(f"media_player.s{i}", f"S{i}", "apple_tv", None, "certified")
            for i in range(n)]
    return discovery.AVCluster(
        area="X", area_id="x",
        display=D("media_player.tv", "TV", "samsungtv", None, "certified"),
        sources=srcs, display_is_source=pos is not None, display_pos=pos)


def keys(c):
    return [a.key for a in activities.build_watch_activities(c)]


check("slot 0: watch_tv leads", keys(cl(0)),
      ["watch_tv", "watch_s0", "watch_s1", "tv_off"])
check("slot 1: watch_tv between the sources", keys(cl(1)),
      ["watch_s0", "watch_tv", "watch_s1", "tv_off"])
check("no slot (legacy): appended last — old behaviour exactly", keys(cl(None)),
      ["watch_s0", "watch_s1", "watch_tv", "tv_off"])
check("oversized slot clamps to the end, never crashes", keys(cl(9)),
      ["watch_s0", "watch_s1", "watch_tv", "tv_off"])
check("tv_off is last in every case", keys(cl(0))[-1], "tv_off")

# ── the record computes the slot (source-level pins) ────────────────────────
P = open(os.path.join(HERE, "..", "proos", "project.py"), encoding="utf-8").read()
check("project derives display_pos from the record's dragged order",
      "display_pos = len([e for e in _before if e != _aw and e != display_e])" in P,
      True)
check("  avswitch and the display itself don't count as watchable slots",
      'src_list[:src_list.index(display_e)]' in P, True)
check("  and passes it into the cluster", "display_pos=display_pos," in P, True)
A = open(os.path.join(HERE, "..", "proos", "discovery.py"), encoding="utf-8").read()
check("AVCluster documents the field with the None=legacy rule",
      "display_pos: int | None = None" in A, True)

# ── the SERVED list follows the record order too (Dave: "dashboard not
# changing even after recommits" — activities_status listed scripts
# alphabetically, silently overriding the drag on every dashboard) ─────────
check("activities_status orders the served list by the record's activity order",
      "_by_src = {a.source_eid: i" in P
      and "out.sort(key=lambda a: (_pos(a), a.get(\"key\") or \"\"))" in P, True)
check("  JOINED BY IDENTITY (source_eid), never by name — stored keys come",
      "if se and se in _by_src:" in P and "_by_key.get(a.get(\"key\"), 10**9)" in P, True)
check("  fail open: no cluster keeps the old alphabetical list",
      "    except Exception:\n        pass\n    return {\"activities\": out}" in P, True)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

"""The reading was withheld, not the capability — no new lane, no new
rule. Run: python3 tests/assist_source_reading_bench.py

DAVE'S RULING (16 Aug 2026): "we just did a full audit and rescue to
remove rules — using Claude or ChatGPT it should work exactly the same
and go look for an alternative. It seems you're writing rules again,
which is against my rules." He asked Assist for a scene playing the
room's NATIVE Sonos; Assist dead-ended on "music isn't linked". My
first proposed fix — a coded "native lane" — was ANOTHER rule, and he
caught it. Withdrawn.

MEASURED, the real defect was three small dishonesties, not a missing
lane:
 1. `select_source` was ALREADY an allowed generic act — no platform
    named anywhere in the tools;
 2. but the model could not SEE a speaker's `source_list` (where a
    Sonos publishes its favourites) — _ATTR_KEYS withheld the reading,
    so the intelligence had nothing to find;
 3. and the music tools answered "music isn't linked (ProOS Music not
    set up)" — a WALL, when the honest answer carries information the
    model can act on.

DRIVEN — the real _slim_state and tools:
 1. a speaker's source_list is VISIBLE in every state payload
 2. a long source_list is CUT AND SAYS SO (a Sonos can hold dozens of
    favourites; a silent cut reads as "that's all of them")
 3. the music tools' no-engine answer carries INFORMATION, not a wall —
    the optional engine named as optional, the generic path stated as
    fact
 4. select_source is still an allowed generic act (guard)
 5. NO NEW RULE RODE IN: the tools still name no speaker platform —
    no sonos/heos branch anywhere in the tool layer
"""
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_asr_"))
from proos import assist as _assist                              # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


# 1 · the reading is visible
st = _assist._slim_state({"state": "idle", "attributes": {
    "friendly_name": "Office", "source_list": ["Triple M 80s", "Jazz FM"]}})
check("a speaker's source_list is VISIBLE in the state payload",
      (st.get("attributes") or {}).get("source_list"),
      ["Triple M 80s", "Jazz FM"])

# 2 · a long list is cut AND says so
big = ["fav %d" % i for i in range(60)]
st2 = _assist._slim_state({"state": "idle", "attributes": {"source_list": big}})
got2 = (st2.get("attributes") or {}).get("source_list") or []
check("a long source_list is CUT AND SAYS SO",
      (len(got2) <= 41, any("more" in str(x) for x in got2[-1:])),
      (True, True))

# 3 · the refusal carries information, not a wall
r = object.__new__(_assist.ToolRunner)
r.actions, r.trace, r.ma = [], [], None
out = r.t_music_play({"area_id": "office", "media_uri": "x://y"})
blob = str(out)
check("the no-engine answer names the engine as OPTIONAL",
      "optional" in blob.lower(), True)
check("  …and states the generic path as fact (source_list + "
      "select_source), never a platform",
      ("source_list" in blob and "select_source" in blob
       and "sonos" not in blob.lower()), True)
# ALL THREE music tools carry the information (a mutation survived when
# only one was checked — a check that cannot fail is not a check)
for _tool, _args in (("t_music_search", {"query": "triple m"}),
                     ("t_music_playlist_create", {"name": "Sunday"})):
    o = getattr(r, _tool)(_args)
    check("  …%s answers the same way, information included" % _tool,
          ("optional" in str(o).lower() and "source_list" in str(o)
           and "select_source" in str(o)), True)

# 4 · the generic act stands (guard)
check("select_source is still an allowed generic act",
      "select_source" in _assist._DEVICE_ACTIONS, True)

# 5 · no new rule rode in
src = open(os.path.join(HERE, "..", "proos", "assist.py"),
           encoding="utf-8").read()
code = "\n".join(l for l in src.splitlines()
                 if not l.strip().startswith("#"))
import re                                                        # noqa: E402
check("the tool layer still names NO speaker platform (no sonos/heos "
      "branch — the docstring's history note aside)",
      len(re.findall(r'==\s*["\'](?:sonos|heos)["\']', code)), 0)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

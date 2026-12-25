"""PROOS MUSIC IS OPTIONAL — music design stage 6, register 761.
Run: python3 tests/proos_music_is_optional_bench.py

Dave's ruling 4 (11 Oct 2026): ProOS Music is off by default ("not sure it will be needed later") but an
option now. The design: with it off, nothing breaks and nothing tells you it's missing; with it on, it adds
cross-brand grouping and the speakers that can't search. Read on Dave's box (ProOS Music not added): Core
logged "supervisor discovery read failed: HTTP 401" and "no music_assistant entry in HA store yet" every
time anything looked. DRIVEN: the real _ma_where / _ma_token_from_storage / _ma_say_once lifted out of
server.py, with the platform's entry store and the Supervisor stood in; READ: the default and the surfaces.
"""
import ast
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_maopt_"))

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


SRC = open(os.path.join(ROOT, "server.py"), encoding="utf-8").read()
tree = ast.parse(SRC)
want = {"_ma_say_once", "_ma_token_from_storage", "_ma_where"}
code = "\n\n".join(ast.get_source_segment(SRC, n) for n in tree.body
                   if isinstance(n, ast.FunctionDef) and n.name in want)
LOG, ASKED = [], []
store = os.path.join(tempfile.mkdtemp(prefix="proos_ma_"), "core.config_entries")
ns = {"json": json, "_HA_STORAGE_ENTRIES": store, "_MA_SAID": {"last": None},
      "print": lambda *a, **k: LOG.append(" ".join(str(x) for x in a)),
      "_ma_from_discovery": lambda: (ASKED.append(1) or None)}
exec(compile(code, "server.py", "exec"), ns)


def write(entries):
    with open(store, "w") as fh:
        json.dump({"data": {"entries": entries}}, fh)


write([{"domain": "sonos", "data": {}}])
for _ in range(5):
    r = ns["_ma_where"]()
check("1 · ProOS Music not added: nothing to link to", r, None)
check("1 · …and the Supervisor's discovery is NOT asked (the platform's entry is the link; it was refused 401 on the box)", ASKED, [])
check("1 · five looks, ONE line in the log — and it says this is optional, not a fault",
      (len(LOG), "optional" in LOG[0], "nothing to do" in LOG[0]), (1, True, True))
write([{"domain": "music_assistant", "data": {"url": "http://172.30.32.1:8095"}}])
r = ns["_ma_where"]()
check("2 · added later (an entry with the url, no token): found, and discovery asked only to fill the token",
      (r, ASKED), (("http://172.30.32.1:8095", None), [1]))
check("2 · …the change is logged once", (len(LOG), "added" in LOG[-1]), (2, True))
write([{"domain": "music_assistant", "data": {"url": "http://172.30.32.1:8095", "token": "t"}}])
ASKED[:] = []
r = ns["_ma_where"]()
check("2 · an entry with its own token needs no discovery at all", (r, ASKED, len(LOG)), (("http://172.30.32.1:8095", "t"), [], 2))
write([])
ns["_ma_where"]()
check("3 · removed again: said once", (len(LOG), "not added" in LOG[-1]), (3, True))

# READ · the default and what still works without it
cfg = open(os.path.join(ROOT, "config.yaml"), encoding="utf-8").read()
check("READ · new installs: ProOS Music off by default (Dave's ruling 4)", "\n  music_assistant: false" in cfg)
dash = open(os.path.join(ROOT, "apps", "dashboard.html"), encoding="utf-8").read()
check("READ · grouping speakers of one brand needs no ProOS Music — the platform's own join/unjoin",
      ("svc('media_player','join'" in dash, "svc('media_player','unjoin'" in dash), (True, True))
check("READ · a Sonos room's Music page uses the speaker's own services (stage 2), not ProOS Music",
      "else if(_spmCan(eid)) musicSpeakerHome(eid);" in dash)
from proos import healthmon as hm  # noqa: E402
seen = set()
hm.MUSIC_LOG = lambda: (_ for _ in ()).throw(RuntimeError("no such add-on"))
before = set(i["id"] for i in hm.incidents())
hm.music_wedge_check(1e9, seen)
check("READ · Health says nothing about ProOS Music when it isn't there (blind is not broken)",
      set(i["id"] for i in hm.incidents()) - before, set())

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

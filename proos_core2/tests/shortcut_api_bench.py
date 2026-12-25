"""
Shortcut API wiring bench — run: python3 tests/shortcut_api_bench.py

Stage 3: pins that Core exposes the room-shortcut endpoints and that the ones
that CHANGE things (add/remove/reorder/test) are tech/owner gated. Source-level,
like whitelabel_bench — the route logic itself is thin over shortcuts.py, which
is benched directly.
"""
import os
import sys

HERE = os.path.dirname(__file__)
SRC = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


check("shortcuts module is imported", "from proos import shortcuts as _shortcuts" in SRC)
check("GET catalogue route present", 'parts == ["shortcuts", "catalogue"]' in SRC)
check("GET support-matrix route present", 'parts == ["shortcuts", "support"]' in SRC)
check("GET room route present",
      'len(parts) == 2 and parts[0] == "shortcuts"' in SRC)
check("POST add/remove/reorder/test route present",
      'parts[2] in ("add", "remove", "reorder", "test")' in SRC)
check("test fires the real launch path", "_shortcuts.launch(_client, project, area, sc)" in SRC)
check("add persists via the model", "_shortcuts.add(area, sc)" in SRC)
check("platform resolved server-side, not trusted", "_shortcuts.from_request(_client, b)" in SRC)

# the mutating POST block must be tech/owner gated — check the gate sits inside it
i = SRC.find('parts[0] == "shortcuts" \\')
seg = SRC[i:i + 700] if i != -1 else ""
check("the mutating route is tech/owner gated",
      "tech access required" in seg and "is_tech" in seg)
# the GET room read is a homeowner surface (NOT behind the tech gate)
g = SRC.find('len(parts) == 2 and parts[0] == "shortcuts"')
gseg = SRC[g:g + 260] if g != -1 else ""
check("the room read is not tech-gated (homeowner surface)",
      "tech access required" not in gseg)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

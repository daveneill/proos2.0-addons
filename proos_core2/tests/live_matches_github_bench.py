"""LIVE is the product that ships — the gate says so, or closes. REGISTER 1463m.  DRIVEN.
Run: python3 tests/live_matches_github_bench.py

Found 25 Nov 2026 (1463): the folder CLAUDE.md calls the only working copy was a month behind what was on GitHub and on
Dave's box — 19 modules missing, server.py from 4 Nov — because Core had been built in another copy and only some of it
brought back. Nothing noticed, because nothing asked. Dave 13:03: "changes were getting done but no one was updating by
Live"; 13:20 "yes" to: the gate compares LIVE's Core with GitHub on every run and closes if LIVE is behind.

The tool (tools/live_matches_github.py) is run here on a real git repository made in a temp folder:
 1. LIVE the same as GitHub's head                      -> matches
 2. a file on GitHub that LIVE does not have            -> BEHIND
 3. LIVE holds an OLDER version GitHub once had         -> BEHIND
 4. LIVE holds a version GitHub has NEVER had           -> ahead (work not shipped yet) — named, not a failure
 5. a file named in the not-brought list                -> not counted, and named
 6. a file LIVE has that GitHub does not                -> ahead, named
 7. GitHub cannot be read                               -> the check says it could NOT be made, and that is a failure
"""
import importlib.util
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
spec = importlib.util.spec_from_file_location("lmg", os.path.join(ROOT, "tools", "live_matches_github.py"))
LMG = importlib.util.module_from_spec(spec)
spec.loader.exec_module(LMG)

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


def git(repo, *a):
    subprocess.run(["git", "-C", repo, "-c", "user.name=b", "-c", "user.email=b@b"] + list(a), check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def put(root, rel, text):
    p = os.path.join(root, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(text)


T = tempfile.mkdtemp(prefix="lmg_")
repo = os.path.join(T, "github")
os.makedirs(repo)
git(repo, "init", "-q")
put(repo, "proos_core/server.py", "v1\n")
put(repo, "proos_core/proos/a.py", "a\n")
put(repo, "proos_core/tests/old_page_bench.js", "old\n")
git(repo, "add", "-A")
git(repo, "commit", "-q", "-m", "one")
put(repo, "proos_core/server.py", "v2\n")
put(repo, "proos_core/proos/b.py", "b\n")
git(repo, "add", "-A")
git(repo, "commit", "-q", "-m", "two")


def live(files):
    d = tempfile.mkdtemp(prefix="live_", dir=T)
    for rel, text in files.items():
        put(d, rel, text)
    return d


HEAD = {"server.py": "v2\n", "proos/a.py": "a\n", "proos/b.py": "b\n", "tests/old_page_bench.js": "old\n"}

r = LMG.compare(live(HEAD), repo, "proos_core", set())
check("1 · the same as GitHub's head: nothing behind, nothing ahead", (r["behind"], r["ahead"], r["checked"]), ([], [], 4))

f = dict(HEAD); del f["proos/b.py"]
r = LMG.compare(live(f), repo, "proos_core", set())
check("2 · a file GitHub has and LIVE does not is BEHIND, by name", r["behind"], [("proos/b.py", "not in LIVE")])

f = dict(HEAD); f["server.py"] = "v1\n"
r = LMG.compare(live(f), repo, "proos_core", set())
check("3 · an older version GitHub once had is BEHIND", r["behind"], [("server.py", "LIVE holds an older version")])

f = dict(HEAD); f["server.py"] = "v3 — being built\n"
r = LMG.compare(live(f), repo, "proos_core", set())
check("4 · a version GitHub has never had is AHEAD — not behind", (r["behind"], r["ahead"]),
      ([], [("server.py", "changed in LIVE, not on GitHub yet")]))

f = dict(HEAD); del f["tests/old_page_bench.js"]
r = LMG.compare(live(f), repo, "proos_core", {"tests/old_page_bench.js"})
check("5 · a file on the not-brought list is not counted behind, and is named", (r["behind"], r["skipped"]),
      ([], ["tests/old_page_bench.js"]))

f = dict(HEAD); f["proos/new_module.py"] = "new\n"
r = LMG.compare(live(f), repo, "proos_core", set(), also_ahead=("proos", "apps"))
check("6 · a module LIVE has and GitHub does not is AHEAD, named", r["ahead"], [("proos/new_module.py", "only in LIVE")])

rc = LMG.main(["x", "--live", live(HEAD), "--repo", os.path.join(T, "no_such_repo"), "--no-fetch"])
check("7 · GitHub cannot be read: the check says so and FAILS (it never passes unasked)", rc, 2)
rc = LMG.main(["x", "--live", live(HEAD), "--repo", repo, "--no-fetch"])
check("7 · …and with GitHub readable and LIVE the same, it passes", rc, 0)
f = dict(HEAD); f["server.py"] = "v1\n"
rc = LMG.main(["x", "--live", live(f), "--repo", repo, "--no-fetch"])
check("   …and LIVE behind closes it", rc, 1)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)) + ("  " + repr(FAIL) if FAIL else ""))
sys.exit(1 if FAIL else 0)

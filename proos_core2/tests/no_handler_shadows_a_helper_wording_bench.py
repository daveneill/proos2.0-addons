"""No handler shadows a helper it calls — register 657 (found by the staging rig, T6 doors).
Run: python3 tests/no_handler_shadows_a_helper_wording_bench.py

NAMED _wording_ ON PURPOSE (register 101 / 651): this reads server.py's source (its syntax
tree); it does not run it. The behaviour is proven on the staging rig (rig/scenarios/
t6_doors.py: the installer lists the backups → 200).

What it found: register 514 (1.0.692, 19 Sep) unpacked `_se, _sv, _sl = _voice_choice()`
inside do_GET. `_sv` is also the module's Supervisor call. Python treats a name assigned
anywhere in a function as local to the WHOLE function, so every other `_sv(...)` in do_GET
raised "cannot access local variable '_sv'" — Pro's Backups list (GET /backups) has
answered 500 on every box since 1.0.692.
CHECKS:
 1. no function in server.py assigns a name that is a module-level function it also calls
 2. the voice status keeps its words under its own name
"""
import ast
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
T = ast.parse(SRC)
PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


module_fns = {n.name for n in T.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
clashes = []
for node in ast.walk(T):
    if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        continue
    bound = set()
    for sub in ast.walk(node):
        if isinstance(sub, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
            for tgt in (sub.targets if isinstance(sub, ast.Assign) else [sub.target]):
                bound |= {n.id for n in ast.walk(tgt) if isinstance(n, ast.Name)}
        elif isinstance(sub, (ast.For, ast.AsyncFor, ast.With)):
            tg = getattr(sub, "target", None)
            if tg is not None:
                bound |= {n.id for n in ast.walk(tg) if isinstance(n, ast.Name)}
    called = {s.func.id for s in ast.walk(node) if isinstance(s, ast.Call) and isinstance(s.func, ast.Name)}
    for name in sorted(bound & called & module_fns):
        clashes.append("%s (line %d) binds and calls %s" % (node.name, node.lineno, name))
check("1 · no function binds a module helper's name and also calls it", clashes, [])
check("2 · the voice status keeps its words under its own name",
      "_se, _svoice, _sl = _voice_choice()" in SRC)
print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

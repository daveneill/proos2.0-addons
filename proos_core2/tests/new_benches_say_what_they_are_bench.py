"""New benches say what they are — plan item 9, register 101, register 651.
Run: python3 tests/new_benches_say_what_they_are_bench.py

Register 101: "a bench asserting a phrase exists in a prompt is a SPELLING TEST, not a
behaviour test, and must say so in its own name." It was written down on 11 Aug and the
gate went on counting spelling tests as behaviour: 168 of 502 benches only read source.
This makes it a mechanism, not a memory. BEHAVIOUR, driven on files written here:
 1. a bench that imports Core's modules is classed as driving the code
 2. a bench that only opens a source file and looks for characters is classed as reading it
 3. a page bench that executes page code (vm / Function) drives it; a regex-only one reads it
 4. a bench named _wording_ is wording, whatever it does
 5. THE RULE: every bench that reads the source is either on the frozen legacy list or
    named _wording_ — a new spelling test cannot pass itself off as behaviour
 6. the legacy list never grows (168, frozen 2 Oct 2026)
"""
import importlib.util
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
spec = importlib.util.spec_from_file_location("bench_class", os.path.join(ROOT, "tools", "bench_class.py"))
BC = importlib.util.module_from_spec(spec)
spec.loader.exec_module(BC)

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


T = tempfile.mkdtemp(prefix="bc_")


def w(name, body):
    p = os.path.join(T, name)
    open(p, "w").write(body)
    return p


check("1 · imports Core's modules → drives the code",
      BC.classify(w("a_bench.py", "from proos import healthmon\nhealthmon.scan({})\n")), "drives")
check("2 · only opens a file and looks for characters → reads the source",
      BC.classify(w("b_bench.py", "src = open('server.py').read()\nassert 'x' in src\n")), "reads")
check("3 · page bench that executes page code → drives it",
      BC.classify(w("c_bench.js", "const vm = require('vm');\nvm.runInNewContext(src, ctx);\n")), "drives")
check("3 · page bench that only matches a regex → reads it",
      BC.classify(w("d_bench.js", "const src = fs.readFileSync(p,'utf8');\nok(/foo/.test(src));\n")), "reads")
check("4 · named _wording_ → wording, whatever it does",
      BC.classify(w("e_wording_bench.py", "from proos import x\n")), "wording")

legacy = set()
for ln in open(os.path.join(HERE, "LEGACY_SOURCE_BENCHES.txt"), encoding="utf-8"):
    ln = ln.strip()
    if ln and not ln.startswith("#"):
        legacy.add(ln)
unnamed = [os.path.basename(p) for p in BC.benches()
           if BC.classify(p) == "reads" and os.path.basename(p) not in legacy]
check("5 · every source-reading bench is on the frozen list or named _wording_", unnamed, [])
check("6 · the legacy list never grows (168, frozen 2 Oct 2026)", len(legacy) <= 168)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

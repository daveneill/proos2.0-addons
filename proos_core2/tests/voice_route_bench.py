"""The voice route — who may use it, what it refuses, what it writes down.
Run: python3 tests/voice_route_bench.py

STAGE 6, 19 Aug 2026 (register 240). `stt_stream_bench.py` drives the
conversation with the platform. THIS pins the door it comes through.

WHAT IT GUARDS:
 1. TIER. Speaking to Assist is a household power in every tier — the
    same as typing to it. So the route is NOT on the installer floor, and
    it is NOT open to an anonymous caller either.
 2. THE SIZE CAP IS REAL AND IS STATED. `_raw_body` is EXTRACTED AND RUN
    here, not read: no body, an unstated length, a body one byte over the
    cap, and a body exactly at it. A recording that is too long is
    REFUSED WITH ITS SIZE — never truncated into half a sentence, which
    would be the product inventing what somebody said.
 3. THE REASON REACHES THE PERSON. A voice button that goes grey teaches
    an installer nothing; the platform's own sentence ("no speech-to-text
    engine set") sends him to the right screen.
 4. THE AUDIT TRAIL SAYS AUDIO LEFT THE HOUSE — AND NOT WHAT WAS SAID.
    Where a client's voice went is the installer's business. What they
    said is not, and the journal entry must not carry it.
 5. CORE NEVER KEEPS THE AUDIO. Nothing writes the bytes to disk.
"""
import ast
import os
import sys

HERE = os.path.dirname(__file__)
SRC = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
TREE = ast.parse(SRC)

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


ARM = SRC[SRC.find('if parts == ["assist", "transcribe"]:'):]
ARM = ARM[:ARM.find('if parts == ["assist", "chat"]:')]
check("the voice route exists", len(ARM) > 200, True)

# ── 1 · TIER ─────────────────────────────────────────────────────────────
check("an anonymous caller is turned away",
      '"sign in required"' in ARM, True)
FLOOR = None
for node in ast.walk(TREE):
    if isinstance(node, ast.Assign):
        for t in node.targets:
            if isinstance(t, ast.Name) and t.id == "_POST_INSTALLER":
                FLOOR = [e.value for e in node.value.elts]
check("the installer floor was found", bool(FLOOR), True)
check("  …and speaking to Assist is NOT behind it — every tier may talk",
      any("assist/transcribe".startswith(p) for p in (FLOOR or [])), False)
check("  …the route does not gate on installer either",
      "installer access required" in ARM, False)

# ── 2 · THE CAP, EXTRACTED AND RUN ───────────────────────────────────────
# Read as SOURCE this would be a claim about a number. Run, it is the
# behaviour: the refusal has to actually happen, and has to say the size.
_fn = None
for node in ast.walk(TREE):
    if isinstance(node, ast.FunctionDef) and node.name == "_raw_body":
        _fn = ast.get_source_segment(SRC, node)
_max = None
for node in ast.walk(TREE):
    if isinstance(node, ast.Assign):
        for t in node.targets:
            if isinstance(t, ast.Name) and t.id == "VOICE_MAX":
                _max = eval(compile(ast.Expression(node.value), "<m>", "eval"))
check("the cap and the reader were both found", bool(_fn) and bool(_max), True)


class _Rfile:
    def __init__(self, data):
        self.data = data

    def read(self, n):
        return self.data[:n]


_ns = {}
exec("class H:\n    VOICE_MAX = %d\n%s" % (
    _max, "\n".join("    " + l for l in _fn.split("\n"))), _ns)


def body(length, data=b"", raw_len=None):
    h = _ns["H"]()
    h.headers = {"Content-Length": (raw_len if raw_len is not None
                                    else str(length))}
    h.rfile = _Rfile(data)
    return h._raw_body()


check("no recording at all is refused, and says so",
      body(0)[1], "no recording arrived")
check("a body that never stated its length is refused too",
      body(0, raw_len="")[1], "no recording arrived")
check("  …and gibberish where the length should be does not crash it",
      body(0, raw_len="banana")[1],
      "the recording did not say how long it was")
_over = body(_max + 1)
check("one byte over the cap is REFUSED, not truncated", bool(_over[1]), True)
check("  …and the refusal states the size AND the limit",
      ("%d KB" % ((_max + 1) // 1024)) in _over[1]
      and ("%d KB" % (_max // 1024)) in _over[1], True)
check("  …in words a person can act on, not a code",
      "longer than ProOS accepts" in _over[1], True)
_ok = body(4, b"abcd")
check("a recording within the cap is read whole", _ok, (b"abcd", None))
_edge = body(_max, b"x" * 8)
check("EXACTLY the cap is allowed — the boundary is not off by one",
      _edge[1], None)
check("the cap is about a minute of speech at the format we send",
      55 <= _max / 32000.0 <= 70, True)

# ── 3 · THE REASON REACHES THE PERSON ────────────────────────────────────
check("the platform's own sentence is passed back, not swallowed",
      '{"error": str(e)}' in ARM, True)
check("  …and it is not replaced by a generic failure",
      "voice unavailable" in ARM or "try again" in ARM, False)

# ── 4 · THE AUDIT TRAIL, WITHOUT THE WORDS ───────────────────────────────
_j = ARM[ARM.find('_journal_mod.emit('):]
_j = _j[:_j.find("return self._send")]
# A MUTATION SURVIVED the first spelling of this: turning the guard into
# `if False:` left the emit sitting there unreached, and a pin that only
# looked at the emit's CONTENTS passed. The same dead-branch trick that
# has now survived four times across this suite. Pin the guard as well.
check("the record is actually reached — the guard is the module, not a flag",
      "if _journal_mod is not None:\n                        _journal_mod.emit"
      in ARM, True)
check("the journal records that audio left the house",
      '"transcribe"' in _j and '"engine"' in _j, True)
check("  …how long it was, computed from the format, not guessed",
      '"seconds": round(len(audio) / 32000.0, 1)' in _j, True)
check("  …and WHO asked", '"by"' in _j, True)
check("THE WORDS THEMSELVES ARE NOT WRITTEN DOWN",
      'out.get("text")' in _j and '"text":' in _j, False)
check("  …only how many there were",
      '"heard_words": len((out.get("text") or "").split())' in _j, True)
check("a journal failure can never break the answer",
      "except Exception:" in _j or "except Exception" in ARM, True)

# ── 5 · CORE NEVER KEEPS THE AUDIO ───────────────────────────────────────
check("nothing in the arm writes the recording anywhere",
      any(x in ARM for x in ("open(", "write(", ".save(", "PROOS_DATA_DIR")),
      False)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

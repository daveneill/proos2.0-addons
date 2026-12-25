"""
White-label bench — run: python3 tests/whitelabel_bench.py

RULE (memory / doctrine): never expose "Home Assistant" / "HASS" to installers or
homeowners — only "ProOS" / "ProCore". UniFi and Protect branding are intentional.

Audit 2026-08-05 found the platform name leaking into USER-FACING message strings
(worst: the watch-activity failure advisory a homeowner can see —
generator._WATCH_ADVISORY_MSG — which named Home Assistant twice). This bench pins
that no user-facing STRING LITERAL in the message-producing modules says "Home
Assistant". Comments and docstrings are internal (developers only) and are excluded
— a docstring may still describe the platform truthfully.

The rule pinned: the phrase "Home Assistant" appears in NO non-docstring string
literal of these modules. ("HASS" as the literal default HomeKit bridge name that
ProOS renames — 'HASS Bridge' — is an internal identifier, not covered here.)
"""
import ast
import os
import sys

HERE = os.path.dirname(__file__)
CORE = os.path.join(HERE, "..")

# Modules that emit user-facing text (errors, summaries, advisories).
MODULES = [
    "proos/generator.py",
    "proos/ma_ws.py",
    "proos/music.py",
    "proos/unifi.py",
    "proos/proauth.py",
    "server.py",
    "proos/platformlog.py",        # register 1027: the platform's integration log reaches the Master Log
]
BANNED = "Home Assistant"

PASS, FAIL = 0, []


def _docstring_ids(tree):
    """Constant nodes that are module/class/function docstrings — excluded."""
    ids = set()
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.FunctionDef,
                          ast.AsyncFunctionDef, ast.ClassDef)):
            body = getattr(n, "body", None) or []
            if body and isinstance(body[0], ast.Expr) \
                    and isinstance(body[0].value, ast.Constant) \
                    and isinstance(body[0].value.value, str):
                ids.add(id(body[0].value))
    return ids


for rel in MODULES:
    path = os.path.join(CORE, rel)
    src = open(path, encoding="utf-8").read()
    tree = ast.parse(src)
    doc = _docstring_ids(tree)
    hits = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) \
                and id(node) not in doc and BANNED in node.value:
            hits.append((getattr(node, "lineno", "?"),
                         node.value.strip()[:60]))
    name = "%s has no user-facing '%s'" % (rel, BANNED)
    if not hits:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)
        for ln, snip in hits:
            print("        line %s: %r" % (ln, snip))

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

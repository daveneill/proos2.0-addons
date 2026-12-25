"""
Local brand store bench (C1) — run: python3 tests/app_brands_bench.py

Dave, 8 Aug 2026: an installer must be able to teach the box an app ProOS has
never heard of, on site, without waiting for a Core release.

Everything ProOS KNOWS about an app — display name, sort rank, brand domain
(what artwork is fetched by), Android package id — ships inside the read-only
add-on image (CANONICAL_APPS, domains.json, aliases.json, packages.json). This
adds a LOCAL store, /data/appart_brands.json, that overlays the shipped tables
exactly the way appart_hidden.json / appart_origin.json already do.

RULES PINNED
------------
1. LOCAL WINS, SHIPPED SURVIVES. A local entry overlays the bundled table for
   that slug; every other shipped entry is untouched. The bundled files are
   NEVER written.
2. FAIL-OPEN. Absent, unreadable or corrupt store == behaves exactly like
   today. An unknown app keeps its raw name; nothing is renamed by guesswork.
3. CURATED ORDER IS SACRED. Locally-added apps rank AFTER every curated app, so
   the deliberate arrangement of the shipped sheet never shifts.
4. IDENTITY KEYS OFF IDS (5 Aug ruling). A local brand's package id resolves it,
   and the package id beats the typed name.
5. ATOMIC WRITE. tmp + os.replace, like _set_hidden — a half-written store must
   never be possible.
6. A BRAND NEEDS A DOMAIN THAT WAS CHOSEN, NEVER GUESSED (domains() doctrine:
   a wrong domain fetches another company's logo, worse than no tile).
"""
import json
import re
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))

# Point the module's data dir at a scratch dir BEFORE importing it.
_TMP = tempfile.mkdtemp(prefix="proos_brands_")
os.environ["PROOS_DATA_DIR"] = _TMP

from proos import appart                                        # noqa: E402

# THE CURATED PACK WAS NEVER LOADED IN THIS BENCH (19 Aug 2026, register
# 236). appart._BUNDLED points at /app/appart — the path INSIDE the shipped
# container — which does not exist when the gate runs from a checkout. So
# appart.domains() returned {} and every check derived from it was vacuous:
# `all(... for k, v in {}.items())` is True, `{} == {}` is True, and
# `None == None` is True. Four checks guarding "a brand needs a domain that
# was CHOSEN, never guessed — a wrong domain fetches another company's
# logo" could not fail. The pack lives in the repo at core/appart; point the
# module at it, and assert it actually loaded before relying on it.
appart._BUNDLED = os.path.join(os.path.dirname(__file__), "..", "appart")

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


def reset():
    """Empty the store between cases."""
    p = getattr(appart, "_BRANDS", os.path.join(_TMP, "appart_brands.json"))
    try:
        os.remove(p)
    except OSError:
        pass
    appart._CANON_INDEX = None          # rebuild identity after a store change


def write_raw(text):
    p = getattr(appart, "_BRANDS", os.path.join(_TMP, "appart_brands.json"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as fh:
        fh.write(text)
    appart._CANON_INDEX = None


# ── 0 · the store exists and is separate from the bundled pack ───────────────
check("a local brand store path is defined",
      isinstance(getattr(appart, "_BRANDS", None), str), True)
check("  it lives in the DATA dir, not the read-only image",
      appart._BRANDS.startswith(_TMP), True)
for fn in ("brands", "add_brand", "remove_brand"):
    check(f"appart.{fn}() exists", callable(getattr(appart, fn, None)), True)

# ── 1 · fail-open: absent / corrupt store behaves like today ─────────────────
reset()
check("absent store -> no local brands", appart.brands(), {})
_curated_domains = dict(appart.domains())
# The curated map must be REAL before anything is compared against it —
# without this, every check below passes on an empty dict.
check("the curated domain pack actually loaded (not an empty map)",
      len(_curated_domains) > 20 and _curated_domains.get("netflix") == "netflix.com",
      True)
# The old line here compared appart.domains() to a snapshot of
# appart.domains() taken on the line above, with nothing in between: a
# tautology. What it MEANT to say is that an absent store leaves the
# curated map untouched — which is a claim about the CURATED FILE, so it
# is now checked against the file on disk.
with open(os.path.join(os.path.dirname(__file__), "..", "appart",
                       "domains.json"), encoding="utf-8") as _fh:
    _ON_DISK = {k: v for k, v in json.load(_fh).items()
                if not str(k).startswith("_")}
check("absent store -> domains() is exactly the curated file on disk",
      appart.domains(), _ON_DISK)

write_raw("{ this is not json")
check("corrupt store -> no local brands (fail-open)", appart.brands(), {})
check("corrupt store -> domains() still the curated map",
      appart.domains(), _curated_domains)

write_raw('["a list, not a map"]')
check("wrong-shape store -> no local brands", appart.brands(), {})
reset()

# ── 2 · adding a brand ProOS has never heard of ──────────────────────────────
NEW = "a_brand_new_streamer"
check("the new app is unknown before we add it",
      appart.canonical("A Brand New Streamer"), None)
check("  and has no brand domain", appart.brand_domain(NEW), "")

res = appart.add_brand("A Brand New Streamer", "brandnewstreamer.tv",
                       packages=["com.bns.app"], aliases=["bns"])
check("add_brand reports ok", bool(res.get("ok")), True)
check("  and derives the slug from the name", res.get("slug"), NEW)

check("brand_domain now resolves", appart.brand_domain(NEW), "brandnewstreamer.tv")
check("domains() now includes it", appart.domains().get(NEW), "brandnewstreamer.tv")
c = appart.canonical("A Brand New Streamer")
check("canonical() now names it", (c or {}).get("name"), "A Brand New Streamer")
check("  with its own slug", (c or {}).get("slug"), NEW)

# rule 4 — the package id resolves it, and beats a mistyped name
c2 = appart.canonical("whatever the installer typed", package="com.bns.app")
check("package id resolves the app (id beats name)", (c2 or {}).get("slug"), NEW)
check("alias resolves too", (appart.canonical("bns") or {}).get("slug"), NEW)
check("packages() includes the local package id",
      appart.packages().get("com.bns.app"), NEW)

# ── 3 · shipped entries survive; curated order is sacred ─────────────────────
check("a curated app still resolves", (appart.canonical("Netflix") or {}).get("slug"),
      "netflix")
check("  every curated domain survives",
      all(appart.domains().get(k) == v for k, v in _curated_domains.items()), True)
idx = appart.identity_table()
curated_ranks = [v["rank"] for k, v in idx.items() if v["slug"] in appart.CANONICAL_APPS]
check("locally-added app ranks AFTER every curated app",
      idx[NEW]["rank"] > max(curated_ranks), True)

# ── 3b · BRAND-AGNOSTIC IDS (Dave, 8 Aug): "package id" is Android wording,
#         but the mechanism must serve Apple TV, Tizen, webOS, Roku equally.
#         ctlbridge calls canonical(app, appid) with whatever the platform
#         reports, so every id kind must resolve — raw and slugged.
reset()
appart.add_brand("Multi Platform App", "multiplatform.example",
                 packages=["com.mpa.android",        # Android / Fire
                           "com.MPA.AppleTV",        # Apple TV / tvOS (mixed case)
                           "3201907018807",          # Samsung Tizen (numeric)
                           "mpa-webos",              # LG webOS (plain id)
                           "12345"])                 # Roku (numeric)
MPA = "multi_platform_app"
for label, appid in [
        ("Android / Fire reverse-DNS", "com.mpa.android"),
        ("Apple TV / tvOS reverse-DNS", "com.MPA.AppleTV"),
        ("Apple TV id is case-insensitive", "com.mpa.appletv"),
        ("Samsung Tizen numeric id", "3201907018807"),
        ("LG webOS plain id", "mpa-webos"),
        ("Roku numeric id", "12345")]:
    got = appart.canonical("whatever the device typed", package=appid) or {}
    check(f"resolves on {label}", got.get("slug"), MPA)
check("every platform id lands in packages() -> one slug",
      {appart.packages().get(i) for i in
       ("com.mpa.android", "com.mpa.appletv", "3201907018807",
        "mpa-webos", "12345")}, {MPA})
check("ids= is accepted as a brand-neutral synonym for packages=",
      bool(appart.add_brand("Synonym App", "syn.example",
                            ids=["com.syn.tv"]).get("ok")), True)
check("  and an ids= entry resolves",
      (appart.canonical("x", package="com.syn.tv") or {}).get("slug"),
      "synonym_app")

# ── 3c · NOTHING CURRENTLY SUPPORTED BREAKS ─────────────────────────────────
# The curated identities are the product's existing support surface. Adding
# local brands must leave every one of them resolving exactly as before.
for nm, want in [("Netflix", "netflix"), ("Disney+", "disney"),
                 ("Prime Video", "prime_video"), ("ABC iview", "abc_iview"),
                 ("7plus", "7plus")]:
    check(f"curated app still resolves: {nm}",
          (appart.canonical(nm) or {}).get("slug"), want)
check("a curated PACKAGE id still resolves",
      (appart.canonical("x", package="com.netflix.ninja") or {}).get("slug"),
      "netflix")
check("an app nobody knows is still passed through untouched (fail-open)",
      appart.canonical("Totally Unknown Thing 9000"), None)

# ── 4 · local WINS over a shipped entry for the same slug ────────────────────
appart.add_brand("Netflix", "not-really-netflix.example")
check("local domain overrides the curated one for that slug",
      appart.domains().get("netflix"), "not-really-netflix.example")
check("  but the OTHER curated domains are untouched",
      all(appart.domains().get(k) == v for k, v in _curated_domains.items()
          if k != "netflix"), True)

# ── 5 · the bundled files are never written ─────────────────────────────────
check("the store is the ONLY file written (bundled dir untouched)",
      os.path.abspath(appart._BRANDS).startswith(os.path.abspath(_TMP)), True)
check("  _BUNDLED is not inside the data dir",
      os.path.abspath(appart._BUNDLED).startswith(os.path.abspath(_TMP)), False)

# ── 6 · a domain is required — never guessed from the name ──────────────────
reset()
bad = appart.add_brand("Some App", "")
check("adding without a domain is refused", bool(bad.get("error")), True)
check("  and nothing was stored", appart.brands(), {})
bad2 = appart.add_brand("", "example.com")
check("adding without a name is refused", bool(bad2.get("error")), True)

# ── 7 · atomic write + round-trip through the file ──────────────────────────
reset()
appart.add_brand("Round Trip", "roundtrip.example", packages=["com.rt"])
with open(appart._BRANDS) as fh:
    on_disk = json.load(fh)
check("the store round-trips as a slug-keyed map",
      on_disk.get("round_trip", {}).get("domain"), "roundtrip.example")
check("  and records the display name",
      on_disk.get("round_trip", {}).get("name"), "Round Trip")
check("no .tmp file is left behind",
      os.path.exists(appart._BRANDS + ".tmp"), False)

# ── 8 · C2 REMOVAL — "remove from this system" (Dave, 8 Aug) ────────────────
# Two honest cases, mirroring delete_tile(): a locally-added app is deleted
# outright; a SHIPPED app cannot be deleted (it lives in the read-only image and
# returns with every update) so it is SUPPRESSED here instead. Either way the
# app stops being offered, and either way it is reversible. The bundled tables
# are never written.
reset()
appart.add_brand("Local Only App", "localonly.example", ids=["com.lo.tv"])
LO = "local_only_app"
check("(setup) the local app resolves", (appart.canonical("Local Only App") or {}).get("slug"), LO)

r = appart.remove_brand(LO)
check("removing a LOCALLY-ADDED app deletes it outright",
      r.get("action"), "removed")
check("  it no longer resolves", appart.canonical("Local Only App"), None)
check("  its domain is gone", appart.brand_domain(LO), "")
check("  and its device id no longer maps", appart.packages().get("com.lo.tv"), None)
check("removing something that was never here is refused",
      bool(appart.remove_brand("never_existed").get("error")), True)

# a SHIPPED app: suppressed, not deleted
reset()
r = appart.remove_brand("netflix")
check("removing a SHIPPED app is allowed", bool(r.get("ok")), True)
check("  and reports it was suppressed, not deleted", r.get("action"), "suppressed")
check("  it stops resolving on this box", appart.canonical("Netflix"), None)
check("  it stops offering a brand domain", appart.brand_domain("netflix"), "")
check("  its curated package id stops resolving too",
      appart.canonical("x", package="com.netflix.ninja"), None)
check("  OTHER curated apps are untouched",
      (appart.canonical("Disney+") or {}).get("slug"), "disney")
check("removed_brands() lists it", "netflix" in appart.removed_brands(), True)

# reversible, and an update cannot resurrect it
check("restore_brand puts a suppressed app back",
      appart.restore_brand("netflix").get("action"), "restored")
check("  it resolves again", (appart.canonical("Netflix") or {}).get("slug"), "netflix")
check("  and its curated domain is back",
      appart.domains().get("netflix"), _curated_domains.get("netflix"))
check("restoring something not suppressed is refused",
      bool(appart.restore_brand("disney").get("error")), True)

# the suppression record is local and survives an update by construction
reset()
appart.remove_brand("disney")
check("suppression is recorded in the DATA dir, not the image",
      os.path.abspath(appart._REMOVED).startswith(os.path.abspath(_TMP)), True)
write_raw_removed = None
check("a corrupt suppression list fails open (nothing suppressed)",
      (lambda: (open(appart._REMOVED, "w").write("{oops"),
                setattr(appart, "_CANON_INDEX", None),
                appart.removed_brands())[-1])(), set())
check("  and the app resolves again after the corrupt read",
      (appart.canonical("Disney+") or {}).get("slug"), "disney")
reset()

# ── 9 · C3 ENDPOINTS — the endpoint is the truth, not the UI ────────────────
# Dave's ruling: ADDING must reach an INSTALLER (they meet unknown apps on the
# room page mid-commission); REMOVING stays Toolbox-only (retiring an app is
# curation, and an installer mid-job must not be able to remove a brand other
# rooms rely on). Toolbox's existing gate is tech/owner, so removal carries the
# SAME tech gate at the endpoint — the UI placement is not the enforcement.
SRV = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()

TECH_GATE = 'u.get("is_owner") or (users and users.is_tech(u.get("id")))'


def route(anchor, span=900):
    i = SRV.find(anchor)
    return SRV[i:i + span] if i >= 0 else ""


add_b = route('parts == ["apps", "brands", "add"]')
rem_b = route('parts == ["apps", "brands", "remove"]')
res_b = route('parts == ["apps", "brands", "restore"]')

check("POST apps/brands/add exists", bool(add_b), True)
check("POST apps/brands/remove exists", bool(rem_b), True)
check("POST apps/brands/restore exists", bool(res_b), True)

check("ADD is reachable by an installer (NOT tech-only)",
      TECH_GATE in add_b, False)
check("  and it calls add_brand", "add_brand(" in add_b, True)
check("REMOVE is tech/owner only (Toolbox-only, enforced at the endpoint)",
      TECH_GATE in rem_b, True)
check("  and it calls remove_brand", "remove_brand(" in rem_b, True)
check("RESTORE is tech/owner only too", TECH_GATE in res_b, True)
check("  and it calls restore_brand", "restore_brand(" in res_b, True)

# the default-deny floor must still require installer tier for every brand write
inst = re.findall(r'"([^"]+)"',
                  (re.search(r"_POST_INSTALLER = \(([\s\S]*?)\)\n", SRV)
                   or type("m", (), {"group": lambda *a: ""})()).group(1) or "")
check("the POST floor puts apps/brands/ at installer tier (no anonymous writes)",
      any("apps/brands" in p for p in inst), True)

# the manager listing must expose what was added / retired here, so the UI can
# show and filter them (Dave: a global index will be "quite large")
tiles_route = route('out = _appart.list_tiles()', 1400)
check("the tile listing exposes locally-added brands", "brands()" in tiles_route, True)
check("  and the apps retired on this system",
      "removed_brands()" in tiles_route, True)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

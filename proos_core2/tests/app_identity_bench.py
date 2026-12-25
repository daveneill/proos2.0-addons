"""
Canonical app identity bench — run: python3 tests/app_identity_bench.py

SPEC (Dave, 1 Aug 2026 — app shortcut review, improvement 1)
------------------------------------------------------------
One app = ONE display name + ONE tile, whatever the device calls it. Live
evidence: the Bedroom Samsung reports "Spotify - Music and Podcasts" and
"Tubi - Free Movies ＆ TV"; a Shield says "Spotify" (com.spotify.tv.android);
an Apple TV differs again — same app, different label and sometimes different
artwork per device.

RULES PINNED
------------
1. Every observed variant (name slug or package id) resolves to one
   canonical {name, slug}.
2. Package id wins over the name — it is the device-independent identity.
3. Unknown apps return None: the caller keeps the raw name. Nothing is
   renamed by guesswork (fail-open like everything else).
4. DISPLAY-ONLY: this module never touches launching; select_source keeps
   the device's raw string.
5. Every Core-shipped default app set (Android package ids) resolves —
   the table can never lag the product's own defaults.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from proos.appart import canonical, identity_table, slug       # noqa: E402
# RE-PINNED 13 Sep 2026 (register 442): appctl.ANDROID_APPS (a hardcoded
# fallback list) is gone — the platform's entry holds a box's apps. The
# identity table is checked against the names Core curates for Android
# package ids instead (server._ATV_NAMES), which is what a learned app is
# called on the glass.
import re as _re                                                # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(f"{name}: wanted {want!r} got {got!r}")
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


# ── 1. the motivating variants, verbatim from the live house ───────────────
check("Samsung's long Spotify name folds to Spotify",
      canonical("Spotify - Music and Podcasts"),
      {"name": "Spotify", "slug": "spotify"})
check("Samsung's Tubi variant folds to Tubi",
      canonical("Tubi - Free Movies ＆ TV"),
      {"name": "Tubi", "slug": "tubi"})
check("Shield package id folds to Spotify (id wins)",
      canonical("whatever the installer typed", "com.spotify.tv.android"),
      {"name": "Spotify", "slug": "spotify"})
check("Disney+ name is stable through its own slug",
      canonical("Disney+"), {"name": "Disney+", "slug": "disney"})
check("Prime Video vs Amazon Prime Video agree",
      canonical("Amazon Prime Video"), canonical("Prime Video"))

# ── 2. canonical names round-trip (idempotent) ─────────────────────────────
for canon_name in ("Netflix", "YouTube", "Kayo", "ABC iview", "9Now"):
    check(f"{canon_name} resolves to itself",
          (canonical(canon_name) or {}).get("name"), canon_name)

# ── 3. unknown apps pass through untouched ─────────────────────────────────
check("an unknown app returns None (raw name kept)",
      canonical("Some Obscure App"), None)
check("empty input is safe", canonical("", ""), None)

# ── 4. every curated Android package name resolves ─────────────────────────
_srv = open(os.path.join(os.path.dirname(__file__), "..", "server.py"), encoding="utf-8").read()
_blk = _srv[_srv.index("_ATV_NAMES = {"):_srv.index("}", _srv.index("_ATV_NAMES = {"))]
_names = _re.findall(r'"([^"]+)":\s*"([^"]+)"', _blk)
check("the curated Android names exist to check", len(_names) >= 10, True)
# The identity table (appart) covers the streaming services a tile pack ships
# for; these curated names are known NOT to be in it today and are pinned as
# such so a change either way is a decision, not drift.
_NOT_IN_TABLE = {"YouTube Music", "Foxtel Now", "HBO Max", "Twitch", "F1 TV",
                 "UniFi Protect", "Kodi", "Play Store", "NVIDIA Games"}
unresolved = sorted({n for pkg, n in _names if canonical(n, pkg) is None})
check("every curated Android name outside the pinned set resolves to one identity",
      sorted(set(unresolved) - _NOT_IN_TABLE), [])
check("  …and the pinned set is exactly what is not in the table today",
      sorted(_NOT_IN_TABLE - set(unresolved)), [])

# ── 5. the flat table serves every alias with a name and a slug ────────────
t = identity_table()
check("table entry shape (with curated rank, review 3e)",
      t.get("spotify_music_and_podcasts"),
      {"name": "Spotify", "slug": "spotify",
       "rank": list(__import__("proos.appart", fromlist=["x"]).CANONICAL_APPS
                    ).index("spotify")})
check("package ids present in the table",
      t.get("com.netflix.ninja", {}).get("name"), "Netflix")
bad = [k for k, v in t.items()
       if not (v.get("name") and v.get("slug")
               and isinstance(v.get("rank"), int))]
check("no half-formed entries", bad, [])

# -- house-wide favourites store (review 3c) --------------------------------
import tempfile as _tf
os.environ["PROOS_DATA_DIR"] = _tf.mkdtemp()
import importlib
from proos import appfavs
importlib.reload(appfavs)
appfavs.set_fav("bedroom", "Netflix", appid="com.netflix.ninja",
                device="media_player.shield")
appfavs.set_fav("bedroom", "Kayo")
check("favourites round-trip",
      appfavs.list_for("bedroom"),
      [{"app": "Netflix", "appid": "com.netflix.ninja",
        "device": "media_player.shield"},
       {"app": "Kayo", "appid": None, "device": None}])
appfavs.set_fav("bedroom", "Netflix", device="media_player.shield")
check("re-adding the same (app, device) does not duplicate",
      len(appfavs.list_for("bedroom")), 2)
appfavs.set_fav("bedroom", "Netflix", device="media_player.shield",
                remove=True)
check("remove works by (app, device)",
      [f["app"] for f in appfavs.list_for("bedroom")], ["Kayo"])
check("unknown area is empty, never an error", appfavs.list_for("ghost"), [])
check("missing app errors cleanly",
      "error" in appfavs.set_fav("bedroom", ""), True)
appfavs.clear()
check("factory clear empties the store", appfavs.list_for("bedroom"), [])

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

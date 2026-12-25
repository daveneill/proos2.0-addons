"""
Content-aware verdict bench — run: python3 tests/media_enrich_bench.py

MOTIVATING EVIDENCE (recorder, 1 Aug 2026 19:12, Family Room)
-------------------------------------------------------------
Dave watched live broadcast television all evening through the Channels app
on the Apple TV. The Apple TV reported it plainly — app_id
com.getchannels.dvr, app_name "Channels", media_title "9News Saturday" —
and the verdict said only "Watch Apple TV": the awareness existed and was
thrown away. ("Live tv state was non existent in knowing that's what the
TV was doing.")

RULES PINNED
------------
1. The active source's app + title ride the verdict attrs, verbatim-honest
   (canonical display name when the app is known, raw when not).
2. An app in appart.LIVE_TV_APPS marks the room content:'live_tv' — the
   dashboards can finally SAY Live TV.
3. Additive only: decide() untouched; no source / no attrs / unknown app
   degrade to {} or partial — never invented, never an error.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from proos.ctlbridge import ActivityPublisher                  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(f"{name}: wanted {want!r} got {got!r}")
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


enrich = ActivityPublisher._media_enrich
ATV = "media_player.family_room_family_room_apple_tv"


def snap(attrs):
    return {ATV: {"state": "playing", "attributes": attrs}}


# ── 1. the recorder scenario, verbatim (live_tv WITHDRAWN 2 Aug: Live TV
# is the tuner, a place — Channels on the Apple TV is just the Apple TV) ───
check("Channels playing 9News: app + title ride the attrs, NO live claim",
      enrich(ATV, snap({"app_id": "com.getchannels.dvr",
                        "app_name": "Channels",
                        "media_title": "9News Saturday"})),
      {"media_app": "Channels", "media_title": "9News Saturday"})

# ── 2. a streaming app carries app + title but is NOT live tv ──────────────
check("Netflix is content but not live_tv",
      enrich(ATV, snap({"app_id": "com.netflix.ninja", "app_name": "Netflix",
                        "media_title": "Some Film"})),
      {"media_app": "Netflix", "media_title": "Some Film"})

# ── 3. unknown HUMAN-READABLE app passes through raw ───────────────────────
check("unknown app kept verbatim",
      enrich(ATV, snap({"app_name": "Obscure Player",
                        "media_title": "x"})),
      {"media_app": "Obscure Player", "media_title": "x"})

# ── 3b. a PACKAGE ID is a machine name, never a display name (2 Aug: the
#        home summary read "com.google.android.tvlauncher in Family Room").
#        Unknown package-shaped strings are DROPPED; a canonical-known
#        package still resolves to its display name (case 2 above). ────────
check("unknown package id never renders",
      enrich(ATV, snap({"app_name": "com.google.android.tvlauncher"})), {})
check("package-shaped title dropped too",
      enrich(ATV, snap({"app_name": "com.some.vendor.player",
                        "media_title": "com.some.vendor.player"})), {})
check("real title survives a package app name",
      enrich(ATV, snap({"app_name": "com.some.vendor.player",
                        "media_title": "Cricket"})),
      {"media_title": "Cricket"})

# ── 4. partial and empty evidence degrade, never invent ────────────────────
check("title only", enrich(ATV, snap({"media_title": "Cricket"})),
      {"media_title": "Cricket"})
check("no attrs -> empty", enrich(ATV, snap({})), {})
check("missing entity -> empty", enrich("media_player.ghost", {}), {})
check("null snapshot -> empty", enrich(ATV, None), {})

# ── 5. no app ever classes as live tv (the tuner activity owns that word) ──
check("Foxtel is just an app, never live_tv",
      enrich(ATV, snap({"app_name": "Foxtel"})).get("content"), None)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

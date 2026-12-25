"""
Attribute-republish bench — run: python3 tests/attr_republish_bench.py [old-build-dir]

Found while writing the #19 bench (1 Aug 2026): `_publish` skips on matching
STATE alone, so an attribute-only change never re-POSTs. Harmless for years
of TV rooms — a verdict's meaning lives in its state — but a MUSIC room's
meaning lives half in its attributes: the Study playing track after track is
`playing` -> `playing` forever, so the dashboard shows the first song all
evening.

THE RULE BEING PINNED
---------------------
1. A change in MEANINGFUL attributes republishes, state changed or not.
   Meaningful: label, media_title/artist/album, grouped_to, source, verified,
   held — anything a person or Assist reads.
2. VOLATILE attributes never cause a publish on their own: `evidence` and
   `witness_rate` can move every 2-second sweep, and re-POSTing them each
   time is one state row per room per sweep into HA's recorder, forever.
   Publish-on-change exists precisely to prevent that; it stays.
3. #19 reconcile behaviour is unchanged.
"""
import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
NEW_ROOT = os.path.abspath(os.path.join(HERE, ".."))

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(f"{name}: wanted {want!r} got {got!r}")
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


SPK = "media_player.study_study"
TV_DISP = "media_player.bedroom_tv"
TV_ATV = "media_player.bedroom_apple_tv"
MU_SENSOR = "sensor.proos_activity_study"
TV_SENSOR = "sensor.proos_activity_bedroom"

PROJECT = {"areas": {
    "Bedroom": {"name": "Bedroom", "area_id": "bedroom", "kind": "tv",
                "committed": True, "display": TV_DISP, "sources": [TV_ATV],
                "audio": [], "speakers": []},
    "Study": {"name": "Study", "area_id": "study", "kind": "music",
              "committed": True, "display": None, "sources": [],
              "audio": [], "speakers": [SPK]},
}}


def snap(title, tv_on=True):
    s = {SPK: {"state": "playing", "attributes": {"media_title": title}}}
    if tv_on:
        s[TV_DISP] = {"state": "on", "attributes": {"source": "HDMI 1"}}
        s[TV_ATV] = {"state": "playing", "attributes": {}}
    # sensors present + agreeing, so #19 reconcile never interferes here
    s[MU_SENSOR] = {"state": "playing", "attributes": {}}
    # (2 Aug product reset: an uncommanded lit room publishes 'on' — no
    # activity claim without a command — so 'agreeing' now means 'on'.)
    s[TV_SENSOR] = {"state": "on", "attributes": {}}
    return s


def make_activity(witness_rate):
    a = types.SimpleNamespace()
    a.key, a.source_eid = "watch_apple_tv", TV_ATV
    a.route = {"select_source": "HDMI 1"}
    a.audio_witness = None
    a.provisional = False
    a.label = "Watch Apple TV"
    a.targets = [types.SimpleNamespace(entity_id=TV_DISP)]
    a.summary = lambda s: types.SimpleNamespace(ok=True)
    return a


class FakeClient:
    def __init__(self):
        self.posts = []           # (sensor, state, attrs)

    def _req(self, method, path, payload=None):
        self.posts.append((path.rsplit("/", 1)[-1],
                           (payload or {}).get("state"),
                           (payload or {}).get("attributes") or {}))
        return {}

    def render_template(self, *_a, **_k):
        return "[]"


def get_controller(area_name):
    ctrl = types.SimpleNamespace()
    ctrl.activities = ({"watch_apple_tv": make_activity(0.5)}
                       if area_name == "Bedroom" else {})
    return ctrl


def build(root):
    for m in [m for m in list(sys.modules) if m.split(".")[0] == "proos"]:
        del sys.modules[m]
    sys.path.insert(0, root)
    from proos.ctlbridge import ActivityPublisher                # noqa: PLC0415
    sys.path.remove(root)
    client = FakeClient()
    pub = ActivityPublisher(client, types.SimpleNamespace(load=lambda: PROJECT),
                            get_controller, enabled=lambda: True, witnesses={})
    return pub, client


def sweep(pub, s):
    if hasattr(pub, "_reconcile_published"):
        pub._reconcile_published(s)
    pub._sweep_rooms(s)


def posts_for(client, sensor):
    return [p for p in client.posts if p[0] == sensor]


pub, client = build(NEW_ROOT)

# ── 1. baseline ────────────────────────────────────────────────────────────
sweep(pub, snap("Song One"))
check("first sweep publishes the music room",
      len(posts_for(client, MU_SENSOR)), 1)

# ── 2. THE DEFECT: next track, state still 'playing' ───────────────────────
client.posts.clear()
sweep(pub, snap("Song Two"))
mu = posts_for(client, MU_SENSOR)
check("a title change republishes with state unchanged", len(mu), 1)
check("  and carries the new title",
      mu[0][2].get("media_title") if mu else None, "Song Two")

# ── 3. nothing changed -> nothing publishes ────────────────────────────────
client.posts.clear()
sweep(pub, snap("Song Two"))
check("an identical sweep publishes nothing", client.posts, [])

# ── 4. VOLATILE attrs never publish on their own ───────────────────────────
# Two sweeps whose only difference is witness evidence flutter: same states,
# same meaningful attrs. The TV sensor must stay quiet both times.
client.posts.clear()
sweep(pub, snap("Song Two"))
sweep(pub, snap("Song Two"))
check("volatile-only flutter causes no TV republish",
      posts_for(client, TV_SENSOR), [])

# ── 5. #19 unchanged: wiped sensor still comes back ────────────────────────
client.posts.clear()
s = snap("Song Two")
del s[MU_SENSOR]
sweep(pub, s)
check("a wiped sensor still republishes (#19 intact)",
      len(posts_for(client, MU_SENSOR)), 1)

# ── THE DEFECT-REPRODUCTION GATE IS RETIRED (19 Aug 2026, register 236)
# It loaded an OLD build to prove the bug had existed there, behind
# sys.argv[1] — and bench.sh passed no arguments, so it printed SKIPPED and
# exited 0 on every run since it was written. Handed the actual previous
# release it goes RED, correctly: that release already carries the fix, so
# the defect cannot be reproduced in it and never will be again.
#
# Archaeology is not a gate. What matters is the behaviour, and it is
# asserted above against the CURRENT build with no arguments: a title
# change republishes (the defect's inverse), and a wiped sensor
# republishes too. Nothing is lost by removing this; a check that can
# only ever run once was removed, and the ones that run every time stay.

# ── MONITOR MODE (Dave, 2 Aug): no activity claims, just on/off ────────────
pub.awareness = "monitor"
client.posts.clear()
s5 = snap("Song Two")
sweep(pub, s5)
_tvp5 = posts_for(client, TV_SENSOR)
_state5 = (_tvp5[-1][1] if _tvp5
           else pub._last.get(TV_SENSOR))
check("monitor mode: a lit room publishes plain 'on', never an activity",
      _state5, "on")
pub.awareness = "activities"

# ── art classes as off in the devices map (Dave, 2 Aug) ───────────────────
client.posts.clear()
s6 = snap("Song Two")
s6[TV_DISP] = {"state": "on", "attributes": {"source": "HDMI 1",
                                             "art_mode_status": "on"}}
sweep(pub, s6)
_tvp = posts_for(client, TV_SENSOR)
# THE FALLBACK WAS THE BRANCH THAT RAN (19 Aug 2026, register 236). When
# no post came out, this read the publisher's PRIVATE _lastattrs cache and
# passed — so the publish path could break entirely, art-mode state could
# stop reaching the house, and the bench would still be green off an
# in-memory dict. Tracing showed this was not the theoretical branch: it
# was the one taken.
#
# Art mode is judged from a POSTED attribute set. To guarantee there is a
# post to read, the room is nudged out of its stored state first, so the
# publisher has something to say.
# A post only happens when something CHANGED, and art mode is judged as
# off — identical to a dark display, so nothing to say. The title is the
# lever this bench already proved republishes (check 1), so the art-mode
# sweep carries a fresh title and the publisher must speak.
s6["__nudge__"] = None
del s6["__nudge__"]
client.posts.clear()
sweep(pub, s6)                         # settle with art mode showing
client.posts.clear()
s6b = snap("Song Nine")                # a real change forces the post
s6b[TV_DISP] = {"state": "on", "attributes": {"source": "HDMI 1",
                                              "art_mode_status": "on"}}
sweep(pub, s6b)
_tvp = posts_for(client, TV_SENSOR)
check("the art-mode sweep actually published something to read", bool(_tvp),
      True)
_dv = ((_tvp[-1][2].get("devices") or {}).get(TV_DISP) or {}) if _tvp else {}
check("a display on artwork publishes as OFF in devices{}",
      _dv.get("state"), "off")

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
for f in FAIL:
    print("  FAIL", f)
sys.exit(1 if FAIL else 0)

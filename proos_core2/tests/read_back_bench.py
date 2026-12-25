"""CONFIRMED MEANS CONFIRMED — read back after acting.
Run: python3 tests/read_back_bench.py

13 Sep 2026, register 446 (Build E of the mirror programme, second half).
Dave: "confirm, don't assume". The audit counted at least eight places where
Core said "done" the moment the platform accepted a service call: the
power cycle and PoE cycle (the most physical acts in the product, the least
confirmed), Assist's room_volume / room_media / device_control, the app
launcher, shortcuts and channels; and an activity with no witness produced
the identical "watching X" verdict as a two-signal confirmation.

RULES DRIVEN (the real modules, the platform faked):
 1. readback.confirm answers one of THREE things — True (the platform now
    shows it), False (read, and it does not), None (cannot be read: missing
    entity, no answer, a row that cannot answer) — with what was read, and
    it waits only while the answer is False
 2. the readers: state_is / attr_is / attr_near / attr_moved / attr_changed
    / attr_text_is answer None when the row cannot answer, never a guess
 3. a power cycle is True only when the plug read back OFF and then ON; a
    half that does not read back is False and the log says which
 4. Assist room_volume, room_media and device_control read the player back
    and answer `confirmed` beside `ok`; `ok` is never turned into confirmed
 5. the app launcher and a shortcut read the target back (source /
    app_id); a URL play is unverified, said so
 6. an activity with NO reachability witness and NO audio witness reaches
    its verdict on the source's own word and says so (Check.unverified); the
    room ladder then publishes verified=False with evidence source_state;
    with a witness the verdict stays verified
"""
from __future__ import annotations

import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
os.environ.setdefault("PROOS_DATA_DIR", "/tmp/proos_rb_bench")

PASS = 0
FAIL = []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  %s  wanted %r got %r" % (name, want, got))


from proos import readback as rb  # noqa: E402

rb.WAIT_FAST = 0.3
rb.WAIT_SLOW = 0.3
rb.STEP_REST = 0.05


class Client:
    """A faked platform: rows per entity, a script of rows per read."""

    def __init__(self, rows=None, script=None):
        self.rows = dict(rows or {})
        self.script = dict(script or {})     # eid -> [row, row, ...] consumed per read
        self.calls = []
        self.reads = 0

    def snapshot(self, ids):
        self.reads += 1
        out = {}
        for e in ids:
            seq = self.script.get(e)
            if seq:
                self.rows[e] = seq.pop(0)
            out[e] = self.rows.get(e) or {"state": "unavailable", "attributes": {},
                                           "last_changed": None, "missing": True}
        return out

    def call_service(self, domain, service, entity_id, data=None):
        self.calls.append((domain, service, entity_id, data))

    def _req(self, method, path, payload=None):
        if method == "POST" and path.startswith("/api/services/"):
            d, s = path.split("/")[3:5]
            self.calls.append((d, s, (payload or {}).get("entity_id"), payload))
            return {}
        if method == "GET" and path.startswith("/api/states/"):
            e = path.split("/")[-1]
            r = self.rows.get(e) or {}
            return {"entity_id": e, "state": r.get("state"), "attributes": r.get("attributes") or {}}
        return {}


def row(state, **attrs):
    return {"state": state, "attributes": attrs, "last_changed": None, "missing": False}


# 1 · confirm: three answers
c = Client({"switch.plug": row("on")})
r = rb.confirm(c, "switch.plug", rb.state_is("on"))
check("True when the platform shows it — with the reading", (r["confirmed"], r["state"]), (True, "on"))
c = Client({"switch.plug": row("on")})
r = rb.confirm(c, "switch.plug", rb.state_is("off"))
check("False when it was read and does not — after waiting the bound", (r["confirmed"], r["state"], c.reads > 1), (False, "on", True))
c = Client(script={"switch.plug": [row("on"), row("on"), row("off")]})
r = rb.confirm(c, "switch.plug", rb.state_is("off"))
check("  …and a state that arrives within the bound is read as True", (r["confirmed"], c.reads), (True, 3))
c = Client({})
r = rb.confirm(c, "switch.nothere", rb.state_is("off"))
check("None when the platform has no such entity — at once, with the reason",
      (r["confirmed"], r["missing"], c.reads, "no such entity" in r["note"]), (None, True, 1, True))


class Dead:
    def snapshot(self, ids):
        raise RuntimeError("platform down")


r = rb.confirm(Dead(), "switch.plug", rb.state_is("off"))
check("None when the platform did not answer — never False", (r["confirmed"], "did not answer" in r["note"]), (None, True))
c = Client({"media_player.tv": row("on")})
r = rb.confirm(c, "media_player.tv", rb.attr_text_is("source", "HDMI 2"))
check("None when the row cannot answer the question (no such attribute) — at once", (r["confirmed"], c.reads), (None, 1))
c = Client({"media_player.tv": row("unavailable")})
r = rb.confirm(c, "media_player.tv", rb.state_is("off"))
check("  …an 'unavailable' state answers no question", r["confirmed"], None)
check("words: a person reads the reading, not a feeling",
      ("confirmed (read back: on)" in rb.words({"confirmed": True, "state": "on"}, "Cut power"),
       "still reads on" in rb.words({"confirmed": False, "state": "on"}, "Cut power"),
       "unverified" in rb.words({"confirmed": None, "note": "unverified: x"}, "Cut power")), (True, True, True))

# 2 · the readers
check("attr_is / attr_near / attr_moved / attr_changed / attr_text_is",
      (rb.attr_is("is_volume_muted", True)(row("on", is_volume_muted=True)),
       rb.attr_is("is_volume_muted", True)(row("on")),
       rb.attr_near("volume_level", 0.30)(row("on", volume_level=0.31)),
       rb.attr_near("volume_level", 0.30)(row("on", volume_level=0.5)),
       rb.attr_moved("volume_level", 0.3, +1)(row("on", volume_level=0.35)),
       rb.attr_moved("volume_level", 0.3, +1)(row("on", volume_level=0.3)),
       rb.attr_moved("volume_level", None, +1)(row("on", volume_level=0.3)),
       rb.attr_changed("media_content_id", "a")(row("playing", media_content_id="b")),
       rb.attr_text_is("source", "hdmi 2")(row("on", source="HDMI  2")),
       rb.attr_text_is("source", "HDMI 1")(row("on", source="HDMI 10"))),
      (True, None, True, False, True, False, None, True, True, False))

# 3 · the power cycle, read out of server.py and driven
SRV = open(os.path.join(ROOT, "server.py"), encoding="utf-8").read()
src = SRV[SRV.index("def _cycle(entity, target, domain, off_time, word):"):SRV.index("def _reload_integration(")]
ns = {"time": types.SimpleNamespace(sleep=lambda s: None), "print": lambda *a, **k: LOG.append(a[0])}
LOG = []
c = Client(script={"switch.plug": [row("off"), row("on")]})
ns["_client"] = c
exec(src, ns)  # noqa: S102 — the real function, its globals faked
ok = ns["_cycle"]("media_player.tv", "switch.plug", "homeassistant", 5, "power")
check("a power cycle is True only when the plug read back off, then on",
      (ok, [x[:2] for x in c.calls]), (True, [("homeassistant", "turn_off"), ("homeassistant", "turn_on")]))
check("  …and the log says both halves were read back",
      ("read back off" in LOG[0], "read back on" in LOG[1]), (True, True))
LOG.clear()
c = Client({"switch.plug": row("on")})       # never goes off
ns["_client"] = c
ok = ns["_cycle"]("media_player.tv", "switch.plug", "homeassistant", 5, "power")
check("  …a plug that never reads off: False, power NOT restored blindly, the log says what it read",
      (ok, len(c.calls), "NOT read back: plug reads on" in LOG[0]), (False, 1, True))
LOG.clear()
c = Client({})
ns["_client"] = c
ok = ns["_cycle"]("media_player.tv", "switch.gone", "switch", 3, "PoE")
check("  …a port the platform does not have: False, unverified said", (ok, "no such entity" in LOG[0]), (False, True))
check("_power_cycle and _poe_cycle both go through _cycle",
      SRV.count("return _cycle(entity, ") == 2)

# 4 · Assist tools
from proos import assist  # noqa: E402

def runner(client):
    r = object.__new__(assist.ToolRunner)
    r.client = client
    r.actions = []
    r.trace = []
    return r


assist._room_vol_targets = lambda self, area: (["media_player.sonos"], {"basis": "playing"})
c = Client({"media_player.sonos": row("playing", volume_level=0.3, is_volume_muted=False)})
c.script = {"media_player.sonos": [row("playing", volume_level=0.3, is_volume_muted=False),
                                   row("playing", volume_level=0.3, is_volume_muted=True)]}
rn = runner(c)
rn._resolve_area_id = lambda a: a
out = rn.t_room_volume({"area_id": "office", "action": "mute"})
check("room_volume mute reads is_volume_muted back", (out["ok"], out["confirmed"], out["read_back"][0]["attributes"]["is_volume_muted"]), (True, True, True))
c = Client({"media_player.sonos": row("playing", volume_level=0.3)})
rn = runner(c); rn._resolve_area_id = lambda a: a
out = rn.t_room_volume({"area_id": "office", "action": "up"})
check("  …volume up that the platform does not show: ok True, confirmed False — never the same word",
      (out["ok"], out["confirmed"]), (True, False))
c = Client({"media_player.sonos": row("playing", volume_level=0.3)})
c.script = {"media_player.sonos": [row("playing", volume_level=0.3), row("playing", volume_level=0.5)]}
rn = runner(c); rn._resolve_area_id = lambda a: a
out = rn.t_room_volume({"area_id": "office", "action": "set", "level": 50})
check("  …set 50% reads 0.5 back", (out["confirmed"], c.calls[0][3]), (True, {"volume_level": 0.5}))
c = Client(script={"media_player.sonos": [row("playing", media_content_id="a"), row("paused", media_content_id="a")]})
rn = runner(c); rn._resolve_area_id = lambda a: a
out = rn.t_room_media({"area_id": "office", "action": "pause"})
check("room_media pause reads 'paused' back", (out["ok"], out["confirmed"]), (True, True))
c = Client(script={"media_player.sonos": [row("playing", media_content_id="a"), row("playing", media_content_id="b")]})
rn = runner(c); rn._resolve_area_id = lambda a: a
out = rn.t_room_media({"area_id": "office", "action": "next"})
check("  …next reads a changed track back", out["confirmed"], True)
c = Client(script={"light.hall": [row("off"), row("on")]})
rn = runner(c)
out = rn.t_device_control({"entity_id": "light.hall", "action": "turn_on"})
check("device_control turn_on reads 'on' back", (out["ok"], out["confirmed"], out["read_back"]["state"]), (True, True, "on"))
c = Client({"light.hall": row("off")})
rn = runner(c)
out = rn.t_device_control({"entity_id": "light.hall", "action": "turn_on"})
check("  …a light that stays off: ok True, confirmed False", (out["ok"], out["confirmed"]), (True, False))
c = Client({"cover.blind": row("open")})
rn = runner(c)
out = rn.t_device_control({"entity_id": "cover.blind", "action": "stop_cover"})
check("  …an action this pipe cannot read back is unverified, never 'done'", out["confirmed"], None)
check("  …every acting tool records its read-back in the run record",
      all("read_back" in a for a in rn.actions))
check("ok is never turned into confirmed: the helper answers None for no readings, False for any False",
      (assist._rb_all([]), assist._rb_all([{"confirmed": True}, {"confirmed": False}]),
       assist._rb_all([{"confirmed": True}, {"confirmed": None}]), assist._rb_all([{"confirmed": True}])),
      (None, False, None, True))

# 5 · launcher, shortcut, channel
from proos import appctl, shortcuts  # noqa: E402

AP = open(os.path.join(ROOT, "proos", "appctl.py"), encoding="utf-8").read()
check("the launcher reads the device's source / app_id back and no longer tells the caller to",
      ("_rb.confirm(client, target[\"entity_id\"]" in AP and '"next": "verify' not in AP))
c = Client(script={"media_player.shield": [row("on", source="Netflix")]})
sc = {"method": "select_source", "target": "media_player.shield", "token": "Netflix", "app": "Netflix", "name": "Netflix"}
shortcuts._rec_for_area = lambda project, a: {}
out = shortcuts.launch(c, types.SimpleNamespace(load=lambda: {}), "lounge", sc, power=False) if "power" in shortcuts.launch.__code__.co_varnames else None
if out is None:
    out = shortcuts.launch(c, types.SimpleNamespace(load=lambda: {}), "lounge", sc)
check("a shortcut reads the source back", (out.get("ok"), out.get("confirmed")), (True, True))
c = Client({"media_player.shield": row("on", source="Netflix")})
sc = {"method": "play_media_url", "target": "media_player.shield", "token": "https://x", "app": "x", "name": "x"}
out = shortcuts.launch(c, types.SimpleNamespace(load=lambda: {}), "lounge", sc, power=False) if "power" in shortcuts.launch.__code__.co_varnames else shortcuts.launch(c, types.SimpleNamespace(load=lambda: {}), "lounge", sc)
# RE-PINNED, register 871 (Dave's ruling 14 Oct 14:11): a launch is DONE when the device is on and the platform took the command —
# "confirmed" is that, for every method; what the device shows is carried as information ("shows"), never the verdict.
check("  …a URL play: taken by the platform = done (871); nothing claimed about what is on screen", (out.get("ok"), out.get("confirmed"), out.get("taken")), (True, True, True))
# (a channel tune's read-back was pinned here; proos/channels.py was dead —
#  no route, no tool, no page called it — and was deleted, register 451)

# 6 · the third state
from proos.activities import make_watch_activity  # noqa: E402
from proos.ctlbridge import decide  # noqa: E402

DISP, ATV, REACH = "media_player.tv", "media_player.atv", "binary_sensor.atv_reach"
snap = {DISP: row("on", source="HDMI 2"), ATV: row("playing"), REACH: row("on")}
with_w = make_watch_activity(area="Lounge", key="watch_atv", source_label="Apple TV", display_eid=DISP,
                             source_eid=ATV, reachability_sensor=REACH)
no_w = make_watch_activity(area="Lounge", key="watch_atv", source_label="Apple TV", display_eid=DISP,
                           source_eid=ATV)
ck1, ck2 = with_w.summary(snap), no_w.summary(snap)
check("with a reachability witness the verdict is verified", (ck1.ok, ck1.unverified), (True, False))
check("with NO witness the verdict is reached on the source's own word and SAYS so",
      (ck2.ok, ck2.unverified, "own word" in ck2.detail), (True, True, True))
aud = make_watch_activity(area="Lounge", key="watch_atv", source_label="Apple TV", display_eid=DISP,
                          source_eid=ATV, audio_witness={"entity": "media_player.avr", "source": "Apple TV"})
snap2 = dict(snap); snap2["media_player.avr"] = row("on", source="Apple TV")
ck3 = aud.summary(snap2)
check("  …an audio witness that corroborates is the second signal", (ck3.ok, ck3.unverified), (True, False))
snap3 = dict(snap); snap3[REACH] = row("off")
check("  …a witness that says not-home still denies the verdict", with_w.summary(snap3).ok, False)
o1 = decide("lounge", snap, [with_w], None, {}, {"last": "off"})
o2 = decide("lounge", snap, [no_w], None, {}, {"last": "off"})
check("the room ladder: witnessed → verified; unwitnessed → the same state, verified False, evidence source_state",
      ((o1["state"], o1["verified"]), (o2["state"], o2["verified"], o2["evidence"])),
      (("watch_atv", True), ("watch_atv", False, "source_state")))

print("\n%d checks passed, %d failed%s" % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

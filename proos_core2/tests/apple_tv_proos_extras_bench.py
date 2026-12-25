"""The certified Apple TV additions answer from the Apple TV, and say when they can't (register 1034) — DRIVEN.
Run: python3 tests/apple_tv_proos_extras_bench.py

Drives the real core/drivers/apple_tv/proos_extras.py against a stand-in Apple TV (pyatv's facade, its Companion API and
its MRP sender replaced by recorders; pyatv's constants stood in with the same numbers):
 1. display state follows the Apple TV's pushed system status (1 asleep · 2 screensaver · 3 awake · 4 idle); an unknown
    number is "not known", never a guess
 2. a held key is a real press: down sends the press, up sends the release
 3. a press whose release never arrives is released by itself after the maximum hold — nothing stays held
 4. release_all (the connection closed) cancels every pending hold
 5. taps, doubles and 1-second holds go through pyatv's own remote with the right action
 5b. (register 1038) keys pyatv takes no press style for (Play/Pause, volume…) are sent without one — the stand-in has
    pyatv's real signatures
 6. profiles come back as id + name; switching passes the id
 7. skip-by is clamped to ±600 s; scrubbing sends begin then end
 8. the touch surface clamps to the Apple TV's 0–1000 pad
 9. the play queue is read into titles, chapter counts and the app's own language groups — not re-labelled
10. with no Companion pairing a held key / touch answers "needs the remote (Companion) pairing"; with no AirPlay pairing
    what's playing answers "needs the AirPlay pairing"
"""
import asyncio
import enum
import importlib.util
import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
DRV = os.path.join(HERE, "..", "drivers", "apple_tv")
PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


# ── pyatv stand-ins (same names and numbers as pyatv 0.18.0) ──────────────────────────────────────────────────────
def mod(name, **kw):
    m = types.ModuleType(name)
    m.__dict__.update(kw)
    sys.modules[name] = m
    return m


class Protocol(enum.Enum):
    MRP = 2
    Companion = 4


class InputAction(enum.Enum):
    SingleTap = 0
    DoubleTap = 1
    Hold = 2


class TouchAction(enum.Enum):
    Press = 1
    Hold = 3
    Release = 4
    Click = 5


HidCommand = enum.Enum("HidCommand", {n: i for i, n in enumerate(
    ["Up", "Down", "Left", "Right", "Menu", "Select", "Home", "VolumeUp", "VolumeDown", "Siri", "Screensaver", "Sleep",
     "Wake", "PlayPause", "ChannelIncrement", "ChannelDecrement", "Guide", "PageUp", "PageDown"], start=1)})
MediaControlCommand = enum.Enum("MediaControlCommand", {n: i for i, n in enumerate(
    ["Play", "Pause", "NextTrack", "PreviousTrack", "GetVolume", "SetVolume", "SkipBy", "FastForwardBegin",
     "FastForwardEnd", "RewindBegin", "RewindEnd", "GetCaptionSettings", "SetCaptionSettings"], start=1)})

mod("pyatv")
mod("pyatv.const", Protocol=Protocol, InputAction=InputAction, TouchAction=TouchAction)
mod("pyatv.protocols")
mod("pyatv.protocols.companion")
mod("pyatv.protocols.companion.api", HidCommand=HidCommand, MediaControlCommand=MediaControlCommand)

spec = importlib.util.spec_from_file_location("proos_extras", os.path.join(DRV, "proos_extras.py"))
X = importlib.util.module_from_spec(spec)
spec.loader.exec_module(X)

LOG = []


class Api:
    def __init__(self):
        self.listeners = {}

    def listen_to(self, ev, fn):
        self.listeners.setdefault(ev, []).append(fn)

    async def fetch_attention_state(self):
        raise RuntimeError("No request handler")               # tvOS 26.5+: the initial fetch fails

    async def hid_command(self, down, cmd):
        LOG.append(("hid", down, cmd.name))

    async def mediacontrol_command(self, cmd, args=None):
        LOG.append(("mcc", cmd.name, args))
        return {"_c": {"captions": True}} if cmd.name == "GetCaptionSettings" else {}

    async def swipe(self, *a):
        LOG.append(("swipe",) + a)

    async def action(self, x, y, mode):
        LOG.append(("action", x, y, mode.name))

    async def click(self, a):
        LOG.append(("click", a.name))


class Remote:
    def __init__(self, protos):
        self.protos = protos

    def get(self, p):
        return self.protos.get(p)

    def __getattr__(self, name):
        # register 1038: the stand-in has pyatv's REAL signatures — only up/down/left/right/select/menu/home take a press
        # style (pyatv interface.RemoteControl). Up to proos.8 every key here took one, so the bench passed a Play/Pause
        # the Apple TV refused ("got an unexpected keyword argument 'action'")
        if name in ("up", "down", "left", "right", "select", "menu", "home"):
            async def fn(action=None):
                LOG.append(("remote", name, action.name if action else None))
        else:
            async def fn():
                LOG.append(("remote", name, None))
        return fn


class Accounts:
    async def account_list(self):
        return [types.SimpleNamespace(identifier="u1", name="Dave"), types.SimpleNamespace(identifier="u2", name="Bec")]

    async def switch_account(self, aid):
        LOG.append(("switch", aid))


def atv(companion=True, mrp=False):
    protos = {}
    if companion:
        protos[Protocol.Companion] = types.SimpleNamespace(api=Api())
    if mrp:
        protos[Protocol.MRP] = mrp
    return types.SimpleNamespace(remote_control=Remote(protos), user_accounts=Accounts())


async def main():
    changes = []
    a = atv()
    px = X.ProOSExtras(a, lambda: changes.append(px.display_state))
    await px.start()
    api = a.remote_control.get(Protocol.Companion).api
    check("1 · the initial fetch failing leaves the display state not known (no guess)", px.display_state, None)
    for st in (1, 2, 3, 4):
        await api.listeners["SystemStatus"][0]({"state": st})
    check("1 · pushed statuses read asleep → screensaver → awake → idle", changes, ["asleep", "screensaver", "awake", "idle"])
    await api.listeners["TVSystemStatus"][0]({"state": 9})
    check("1 · an unknown number is 'not known'", px.display_state, None)

    LOG.clear()
    await px.key("right", "down")
    await px.key("right", "up")
    check("2 · a held key is a real press: down, then up", [x for x in LOG if x[0] == "hid"], [("hid", True, "Right"), ("hid", False, "Right")])

    X.MAX_HOLD_S = 0.05
    LOG.clear()
    await px.key("select", "down")
    await asyncio.sleep(0.12)
    check("3 · a press with no release is released by itself after the maximum hold",
          [x for x in LOG if x[0] == "hid"], [("hid", True, "Select"), ("hid", False, "Select")])

    X.MAX_HOLD_S = 5.0
    LOG.clear()
    await px.key("left", "down")
    await px.release_all()
    await asyncio.sleep(0.02)
    check("4 · release_all cancels the pending hold (connection closed)", px._held, {})

    LOG.clear()
    await px.key("menu", "tap")
    await px.key("home", "double")
    await px.key("select", "hold")
    await px.key("control_center")
    check("5 · taps, doubles and holds go through pyatv's own remote",
          [x for x in LOG if x[0] == "remote"],
          [("remote", "menu", "SingleTap"), ("remote", "home", "DoubleTap"), ("remote", "select", "Hold"), ("remote", "control_center", None)])

    LOG.clear()
    await px.key("play_pause")
    await px.key("play_pause", "tap")
    await px.key("volume_up")
    check("5b · (register 1038) Play/Pause and volume reach pyatv with no press style — as pyatv accepts them",
          [x for x in LOG if x[0] == "remote"], [("remote", "play_pause", None), ("remote", "play_pause", None), ("remote", "volume_up", None)])
    try:
        await px.key("play_pause", "hold")
        got = "no error"
    except X.NotOffered as err:
        got = str(err)
    check("5b · …and holding a key pyatv cannot hold says so in words", "play_pause has no hold", got)

    check("6 · profiles come back as id + name", await px.accounts(), [{"id": "u1", "name": "Dave"}, {"id": "u2", "name": "Bec"}])
    LOG.clear()
    await px.switch_account("u2")
    check("6 · switching passes the profile's id", LOG, [("switch", "u2")])

    LOG.clear()
    await px.media("skip_by", 900)
    await px.media("scrub_forward_begin")
    await px.media("scrub_forward_end")
    check("7 · skip-by clamped to 600 s; scrub sends begin then end",
          [(x[1], x[2]) for x in LOG], [("SkipBy", {"_skpS": 600.0}), ("FastForwardBegin", None), ("FastForwardEnd", None)])

    LOG.clear()
    await px.touch("swipe", -50, 500, 1400, 500, 5)
    check("8 · the touch surface clamps to the 0–1000 pad (and a 50 ms minimum swipe)", LOG, [("swipe", 0, 500, 1000, 500, 50)])

    # 9 · the queue parser over objects shaped like pyatv's protobuf messages
    class PB(types.SimpleNamespace):
        def HasField(self, n):
            return getattr(self, n, None) is not None
    opt = lambda t, tag, name, i: PB(type=t, languageTag=tag, displayName=name, identifier=i, characteristics=["public.main-program-content"])  # noqa: E731
    item = PB(identifier="ep4", metadata=PB(title="Northern Line", trackArtistName=None, seriesName="The Long Coast",
                                             seasonNumber=2, episodeNumber=4, duration=3131.0, chapterCount=5),
              availableLanguageOptions=[PB(allowEmptySelection=False, defaultLanguageOption=None, languageOptions=[opt(1, "en", "English 5.1", "a1"), opt(1, "ja", "Japanese", "a2")]),
                                        PB(allowEmptySelection=True, defaultLanguageOption=None, languageOptions=[opt(0, "en", "English CC", "s1")])],
              currentLanguageOptions=[opt(1, "en", "English 5.1", "a1")])
    q = X.parse_queue(PB(contentItems=[item, PB(identifier="ep5", metadata=PB(title="Low Tide", chapterCount=None),
                                                 availableLanguageOptions=[], currentLanguageOptions=[])]), 0)
    first = q["items"][0]
    check("9 · the queue reads titles, series / season / episode and the chapter count",
          (first["title"], first["series"], first["season"], first["episode"], first["chapter_count"], q["items"][1]["title"]),
          ("Northern Line", "The Long Coast", 2, 4, 5, "Low Tide"))
    check("9 · language options keep the app's own groups (two groups, the second may be empty)",
          [(len(g["options"]), g["allow_empty"]) for g in first["language_groups"]], [(2, False), (1, True)])
    check("9 · …and the current choice as the app gave it", first["current_language"][0]["displayName"], "English 5.1")

    bare = X.ProOSExtras(atv(companion=False))
    for label, coro, want in [("held key", bare.key("up", "down"), "Companion"), ("touch", bare.touch("click"), "Companion"),
                              ("what's playing", bare.now_playing(), "AirPlay")]:
        try:
            await coro
            got = "no error"
        except X.NotOffered as err:
            got = str(err)
        check("10 · without the pairing, %s says which pairing it needs" % label, want in got)


asyncio.run(main())
print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

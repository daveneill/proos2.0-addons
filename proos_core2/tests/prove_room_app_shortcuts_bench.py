"""PROVE THE ROOM RUNS THE ROOM'S APP SHORTCUTS TOO — register 916 (17 Oct 2026).
Run: python3 tests/prove_room_app_shortcuts_bench.py

Dave, 06:20: "Possibly add the App shortcuts to prove the room"; 07:05: "yes to the app shortcuts".
DRIVEN — proofrun.run_proof with fire/read/launch stood in (no devices, no clock):
  1  shortcuts run AFTER every activity and BEFORE Off, whatever order the plan arrived in — Off is still last
  2  a shortcut passes when its device took the command (Dave's 14 Oct rule, register 871); what it shows is carried
  3  a shortcut the device refused fails with the device's own reason — and the run carries on to Off
  4  a launcher that raises fails that step only
  5  no launcher wired: shortcut steps fail honestly, the activities and Off still run
  6  (spelling) the server adds the room's shortcuts to the plan and launches each the dashboard's way (shortcuts.launch)
  7  (spelling) Pro's result says "shows …" for a passed shortcut and the reason for a failed one, and its first card says so
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import proofrun as PR  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


class Room:
    def __init__(self):
        self.state, self.src, self.log = "off", None, []

    def fire(self, script):
        self.log.append(("fire", script))
        if script == "script.watch_atv":
            self.state, self.src = "watch_apple_tv", "media_player.atv"
        elif script == "script.tv_off":
            self.state, self.src = "off", None

    def read(self):
        return {"state": self.state, "source": self.src, "verified": True}


PLAN = [{"script": "script.tv_off", "alias": "TV Off", "kind": "tv_off"},
        {"script": "shortcut:netflix@media_player.atv", "alias": "Netflix on Living Room Apple TV", "kind": "shortcut",
         "sc": {"app": "netflix", "target": "media_player.atv"}},
        {"script": "script.watch_atv", "alias": "Watch Apple TV", "kind": "watch_source", "source": "media_player.atv"},
        {"script": "shortcut:youtube@media_player.shield", "alias": "YouTube on Living Room Shield", "kind": "shortcut",
         "sc": {"app": "youtube", "target": "media_player.shield"}}]
CLK = [0.0]


def now():
    return CLK[0]


def sleep(s):
    CLK[0] += s


def run(launch, room=None):
    room = room or Room()
    order = []

    def _launch(step):
        order.append(("launch", step["sc"]["app"]))
        return launch(step)

    def _fire(s):
        order.append(("fire", s))
        room.fire(s)
    out = PR.run_proof(PLAN, _fire, room.read, now=now, sleep=sleep, timeout_s=5, settle_s=0, poll_s=1.0,
                       launch=(_launch if launch else None))
    return out, order


# 1 + 2
out, order = run(lambda st: {"ok": True, "shows": "Netflix" if st["sc"]["app"] == "netflix" else None})
check("1 · activities first, then the shortcuts, then Off last",
      order, [("fire", "script.watch_atv"), ("launch", "netflix"), ("launch", "youtube"), ("fire", "script.tv_off")])
sc = [s for s in out["steps"] if s["kind"] == "shortcut"]
# RE-PINNED 1084 (Dave 30 Oct: "if a device can not confirm then it can only send" — replaces 871 for the proof): this
# stand-in launcher never reports the app in front, so each shortcut is SENT, not passed
check("2 · a shortcut the device took but can't show is SENT, not a pass", ([s["ok"] for s in sc], [s.get("sent") for s in sc]), ([False, False], [True, True]))
check("2 · …what it shows is carried as information", sc[0]["final"]["shows"], "Netflix")
check("2 · …the run counts confirmed steps as passed and sent ones apart", (out["passed"], out["sent"], out["total"]), (2, 2, 4))
# 3
out, order = run(lambda st: {"ok": True} if st["sc"]["app"] == "netflix" else {"error": "couldn't launch YouTube: Entity does not support select_source"})
yt = [s for s in out["steps"] if s.get("alias", "").startswith("YouTube")][0]
check("3 · a refused shortcut fails with the device's own reason", (yt["ok"], yt["final"]["error"]),
      (False, "couldn't launch YouTube: Entity does not support select_source"))
check("3 · …and the run still ends with Off", order[-1], ("fire", "script.tv_off"))
# 4
def boom(st):
    if st["sc"]["app"] == "netflix":
        raise RuntimeError("no route")
    return {"ok": True}
out, _ = run(boom)
check("4 · a launcher that raises fails that step only (the other shortcut is sent, 1084)", ([s["ok"] for s in out["steps"]], [s.get("sent", False) for s in out["steps"]]), ([True, False, False, True], [False, False, True, False]))
# 5
out, order = run(None)
check("5 · no launcher wired: shortcuts fail honestly, activities and Off still run",
      ([s["ok"] for s in out["steps"]], order[0], order[-1]), ([True, False, False, True], ("fire", "script.watch_atv"), ("fire", "script.tv_off")))
# 6
SRV = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
arm = SRV[SRV.index('if len(parts) == 3 and parts[0] == "rooms" and parts[2] == "prove":', SRV.index("def do_POST")):]
arm = arm[:arm.index('if parts and parts[0] == "project":')]
check("6 · (spelling) the room's shortcuts join the plan, launched the dashboard's way",
      ('_sc_mod.room(slug)' in arm, '"kind": "shortcut"' in arm, '_sc_mod.launch(_client, project, slug, step["sc"], power=True)' in arm,
       'launch=_launch' in arm), (True, True, True, True))
# 7
PRO = open(os.path.join(HERE, "..", "apps", "pro.html"), encoding="utf-8").read()
check("7 · (spelling) Pro shows 'shows …' for a passed shortcut and the reason for a failed one",
      # (re-pinned with cause, register 917: "shows …" moved to its own line under the time — Dave: "allow second line")
      ("s.kind==='shortcut'" in PRO and "'<br>shows '+esc(s.final.shows)" in PRO and "'the device did not take it'" in PRO))
check("7 · (spelling) the first card says the shortcuts are opened",
      "opens each of the room’s app shortcuts on its device" in PRO)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

"""Proactive notification — the RED row, driven at last.
Run: python3 tests/proactive_notify_bench.py

STAGE 4, 19 Aug 2026. ProOS's own Awareness Claims Matrix has carried
proactive notification as **RED — never benched** since 9 August. The
product tells a household "we will tell you when something breaks, and
tell you again when it comes back", and nothing in the gate had ever
made it do so.

Recovery is the smallest pillar in Core (9.4%, 3,032 lines) and the
least proven. This is the claim being earned rather than asserted.

DRIVEN — the real Proactive, a fake watcher and a fake phone:
 1. a CONFIRMED fault reaches the household's phones, once
 2. it is NOT repeated on the next sweep, or the next hour — one notice
    per episode, not a nag
 3. quiet hours QUEUE rather than wake anyone
 4. a fault that heals overnight is NEVER announced — the morning flush
    drops it, and nobody is told about a thing that fixed itself
 5. a fault that is STILL broken in the morning IS announced then
 6. recovery closes the episode, says so, and says whether ProOS did it
 7. a phone that cannot be reached does not mark the episode announced —
    a notice nobody received is not a notice
 8. with the feature off, nothing is sent and nothing is recorded
 9. the state survives a restart: a device already announced is not
    re-announced by a fresh process
"""
import os
import sys
import tempfile

_DATA = tempfile.mkdtemp(prefix="proos_pn_")
os.environ["PROOS_DATA_DIR"] = _DATA
HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import proactive as P                                # noqa: E402

# REGISTER 1022 (critical only by default): this bench drives the delivery MACHINERY — episodes, cooldown, quiet
# hours, close-outs — for devices whose notifications switch is ON. WHO may notify is pinned, driven, in
# tests/notifications_critical_only_bench.py.
P.Proactive._item_allowed = lambda self, it: True

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


class Phone:
    """One registered handset, and a switch to make it unreachable."""

    def __init__(self, reachable=True):
        self.sent = []
        self.reachable = reachable

    def _req(self, method, path, data=None):
        if path == "/api/services":
            return [{"domain": "notify", "services": {"mobile_app_dave": {}}}]
        if path.startswith("/api/services/notify/"):
            if not self.reachable:
                raise RuntimeError("phone unreachable")
            self.sent.append((path.rsplit("/", 1)[-1], data or {}))
            return {}
        return {}


class Watcher:
    def __init__(self, items):
        self.items = items

    def report(self):
        return {"items": self.items}


def fault(name="Lounge Apple TV", **kw):
    d = {"name": name, "status": "fault", "kind": "device",
         "headline": "%s is not answering" % name}
    d.update(kw)
    return d


def healthy(name="Lounge Apple TV", **kw):
    d = {"name": name, "status": "ok"}
    d.update(kw)
    return d


def make(items, phone=None, enabled=True, quiet=False):
    P._quiet = (lambda: quiet)
    ph = phone or Phone()
    pr = P.Proactive(ph, Watcher(items), enabled=lambda: enabled)
    pr._state = {}
    return pr, ph


# 1-2 · one notice per episode, not a nag
pr, ph = make([fault()])
r1 = pr.sweep()
check("a confirmed fault reaches the household's phones",
      (r1["notified"], len(ph.sent)), (["Lounge Apple TV"], 1))
check("  …and the message names the device",
      "Lounge Apple TV" in str(ph.sent[0][1]), True)
r2 = pr.sweep()
check("the same fault is NOT announced again on the next sweep",
      (r2["notified"], r2["skipped"], len(ph.sent)),
      ([], ["Lounge Apple TV"], 1))

# 3-4 · quiet hours queue, and a fault that heals overnight is never told
pr, ph = make([fault()], quiet=True)
rq = pr.sweep()
check("in quiet hours the fault is QUEUED, not delivered",
      (rq["queued"], len(ph.sent)), (["Lounge Apple TV"], 0))
pr.watcher = Watcher([healthy()])
P._quiet = lambda: False
rm = pr.sweep()
check("a fault that healed overnight is never announced at all",
      (len(ph.sent), rm["notified"], rm["recovered"]), (0, [], []))
check("  …and the episode is forgotten, not left pending",
      pr._state, {})

# 4b · a queued fault whose device is GONE from the report by morning is
# forgotten too. (A mutation survived without this: the healthy path and
# the morning flush both clean up, but only the healthy path was driven,
# so deleting the flush's cleanup changed nothing the bench could see.
# The uncovered case is a device that disappears from the watcher
# entirely — decommissioned, renamed, or dropped — leaving a queued
# episode that would surface later as news about a device nobody has.)
pr, ph = make([fault()], quiet=True)
pr.sweep()
check("a fault queued overnight is pending before morning",
      (pr._state.get("Lounge Apple TV") or {}).get("stage"), "queued")
pr.watcher = Watcher([])                    # the device is simply gone
P._quiet = lambda: False
rg = pr.sweep()
check("a queued device that vanished by morning is forgotten, not announced",
      (rg["notified"], len(ph.sent), pr._state), ([], 0, {}))

# 5 · still broken in the morning IS announced
pr, ph = make([fault()], quiet=True)
pr.sweep()
P._quiet = lambda: False
rm2 = pr.sweep()
check("a fault still broken when quiet hours end IS announced then",
      (rm2["notified"], len(ph.sent)), (["Lounge Apple TV"], 1))

# 6 · recovery closes the episode and says who fixed it
pr, ph = make([fault()])
pr.sweep()
pr.watcher = Watcher([healthy(recovery="recovered")])
rr = pr.sweep()
check("recovery is announced and the episode closed",
      (rr["recovered"], len(ph.sent)), (["Lounge Apple TV"], 2))
check("  …and it says ProOS fixed it when ProOS did",
      any("proos" in str(m[1]).lower() or "fixed" in str(m[1]).lower()
          for m in ph.sent[1:]), True)
check("  …leaving nothing pending", pr._state, {})

# 7 · a notice nobody received is not a notice
pr, ph = make([fault()], phone=Phone(reachable=False))
rn = pr.sweep()
check("an undeliverable notice does not count as delivered",
      (rn["notified"], len(ph.sent)), ([], 0))
check("  …and the episode is NOT marked announced, so it retries",
      pr._state.get("Lounge Apple TV"), None)

# 8 · off means off
pr, ph = make([fault()], enabled=False)
check("with the feature off, nothing is sent",
      (pr.sweep(), len(ph.sent)), ({"enabled": False}, 0))

# 9 · the record survives a restart
pr, ph = make([fault()])
pr.sweep()
pr2 = P.Proactive(ph, Watcher([fault()]), enabled=lambda: True)
r9 = pr2.sweep()
check("a device already announced is not re-announced after a restart",
      (r9["notified"], r9["skipped"]), ([], ["Lounge Apple TV"]))

# 10 · REGISTER 1012 — two things with ONE display name are two episodes (Dave, 26 Oct: "when i unplugged a Office
# camera I am getting flooded with notifications"). On his box the Office camera (fault) and the Office Sonos (ok) are
# both "Office": kept by name, every pass opened "Office needs attention" and closed it "Office is back".
cam = fault("Office", entity="camera.office_high_resolution_channel", kind="camera")
sonos = healthy("Office", entity="media_player.office_office")
pr, ph = make([cam, sonos])
for _ in range(3):
    pr.sweep()
titles = [d.get("title") for _, d in ph.sent]
check("the unplugged Office camera is announced once over three sweeps, while the Office Sonos stays healthy",
      titles, ["Office needs attention"])
check("  …and nothing says \"Office is back\" while the camera is still down",
      any("is back" in (t or "") for t in titles), False)
pr.watcher = Watcher([healthy("Office", entity="camera.office_high_resolution_channel"), sonos])
r10 = pr.sweep()
check("  …and when the camera itself comes back, its own episode closes once",
      (r10["recovered"], [d.get("title") for _, d in ph.sent][-1]), (["camera.office_high_resolution_channel"], "Office is back"))

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

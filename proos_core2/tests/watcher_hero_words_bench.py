"""The hero's every word is served by Core — the glass has no ladder.
Run: python3 tests/watcher_hero_words_bench.py

STAGE 4 BUILD 1 (16 Aug 2026). Pro's home-screen hero composed its own
verdict ladder ON THE GLASS: "All Systems Normal" as a DEFAULT over shapes
it did not recognise, "N issues — self-healing" for faults nothing was
healing (including failed recoveries), and a bare, anonymous "Checking…" —
the words Dave watched while HA's own activity log showed the dead switch
inside 9 seconds. Words are verdicts; verdicts belong where the readings
are. report() now serves a `hero` block — every word, every count, the pin,
the tone — and the glass only places them (pro_hero_mirror_bench.js pins
that side; a payload without `hero` renders as ABSENCE, never as calm).

RUNGS DRIVEN — the real Watcher, a fake HA, the clock in hand:
 1. all quiet -> "All Systems Normal", calm, and the counts served
 2. a change inside the confirmation window -> "Confirming <name>…" — a
    NAMED device (several: counted), never an anonymous "Checking…"
 3. a safe auto-recovery in flight -> "Restoring <name>…" + the pin — and
    only while an attempt is actually RUNNING; "self-healing" may never
    again be claimed for a fault nothing is healing
 4. recovery observed -> the pin says so, with its timestamp
 5. one fault -> named, with the verdict's own tail (integration vs
    attention); several -> counted; tone attention either way
 6. the recovered pin dies with its evidence (RECOVERED_TTL)
 7. no watches committed -> "No devices are being watched yet" — never a
    manufactured calm over an empty list
"""
import os
import sys
import tempfile
import time as _time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos.watcher import Watcher                             # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


class Client:
    def __init__(self):
        self.states = {"media_player.tv": "on",
                       "device_tracker.tv": "home",
                       "media_player.stb": "on",
                       "device_tracker.stb": "home",
                       "media_player.amp": "on"}

    def snapshot(self, eids):
        return {e: {"state": self.states.get(e)} for e in eids}


def watch(name, ent, tracker=None, recover=None, kind="media"):
    w = {"name": name, "kind": kind, "entity": ent,
         "healthy_when": "available", "ignore_states": [], "fault_after": 30,
         "power_aware": bool(tracker), "platform": "apple_tv",
         "guidance": "g", "guidance_wedged": "gw"}
    if tracker:
        w["reach"] = {"sensor": tracker}
    if recover:
        w["recover"] = recover
    return w


c = Client()
t = {"now": 4_000_000.0}
w = Watcher(c, watches=[
    watch("TV", "media_player.tv", "device_tracker.tv",
          recover={"tier": "safe", "action": "reload"}),
    watch("STB", "media_player.stb", "device_tracker.stb"),
    watch("AMP", "media_player.amp"),
], now=lambda: t["now"])
w.audit_path = os.path.join(tempfile.mkdtemp(prefix="proos_hero_"), "audit.log")
w.recover_fn = lambda ent, action: True


def hero():
    return w.report().get("hero") or {}


# 1 · all quiet: the calm is EARNED, and the counts come with it
w.tick()
h = hero()
check("all quiet: the headline is Core's, and it is All Systems Normal",
      h.get("headline"), "All Systems Normal")
check("  …tone calm", h.get("tone"), "calm")
check("  …the sub-line is served whole: watched / confirmed / state-alone",
      h.get("sub"), "3 devices watched · 2 confirmed two ways · 1 on state alone")
check("  …the three counts are served, with their tones",
      h.get("stats"),
      [{"n": 3, "label": "healthy", "tone": "good"},
       {"n": 0, "label": "standby", "tone": "dim"},
       {"n": 0, "label": "faults", "tone": "dim"}])
check("  …no pin when nothing happened", h.get("pin"), None)

# 2 · inside the confirmation window: a NAMED device, never "Checking…"
c.states["media_player.tv"] = "unavailable"
t["now"] += 5
w.tick()
h = hero()
check("a change inside the window says WHO is being confirmed",
      h.get("headline"), "Confirming TV…")
check("  …tone noticing", h.get("tone"), "noticing")

# 3 · past the window with a safe recovery: restoring, and the pin says so
t["now"] += 31
w.tick()
h = hero()
check("an auto-recovery in flight: 'Restoring TV…' — a fact, not a promise",
      h.get("headline"), "Restoring TV…")
check("  …tone noticing", h.get("tone"), "noticing")
check("  …the pin narrates the attempt, from Core",
      (h.get("pin") or {}).get("kind") == "restoring"
      and (h.get("pin") or {}).get("text") == "TV — restarting its connection")

# 4 · the device comes back: the pin records the recovery, with its time
_time.sleep(0.05)          # let the recovery thread finish its audit write
c.states["media_player.tv"] = "on"
t["now"] += 5
w.tick()
h = hero()
check("recovered: the headline returns to All Systems Normal",
      h.get("headline"), "All Systems Normal")
check("  …and the pin states the recovery with a timestamp",
      (h.get("pin") or {}).get("kind") == "recovered"
      and (h.get("pin") or {}).get("text") == "TV recovered on its own"
      and bool((h.get("pin") or {}).get("since")))

# 5 · faults: named with the verdict's own tail; several are counted
c.states["media_player.stb"] = "unavailable"     # tracker still 'home'
t["now"] += 5
w.tick()
t["now"] += 31
w.tick()
h = hero()
check("one wedged integration: named, with the integration tail",
      h.get("headline"), "STB — integration needs a restart")
check("  …tone attention — 'self-healing' is never claimed for a fault "
      "nothing is healing", h.get("tone"), "attention")
c.states["media_player.amp"] = "unavailable"     # no witness -> offline
t["now"] += 5
w.tick()
t["now"] += 31
w.tick()
h = hero()
check("two faults: counted", h.get("headline"), "2 devices need attention")
check("  …the fault stat is served red",
      (h.get("stats") or [{}, {}, {}])[2],
      {"n": 2, "label": "faults", "tone": "alert"})

# 6 · the recovered pin dies with its evidence
t["now"] += 1801                                 # past RECOVERED_TTL
w.tick()
check("the recovered pin dies with its evidence (RECOVERED_TTL)",
      hero().get("pin"), None)

# 7 · nothing committed: say so — never a manufactured calm
w2 = Watcher(Client(), watches=[], now=lambda: t["now"])
w2.tick()
h2 = w2.report().get("hero") or {}
check("no watches: the headline says so", h2.get("headline"),
      "No devices are being watched yet")
check("  …tone empty, not calm — a green light over nothing is a lie",
      h2.get("tone"), "empty")
check("  …the sub tells the installer what to do",
      h2.get("sub"), "commit a room to start watching")
check("  …counts all zero",
      [s.get("n") for s in (h2.get("stats") or [])], [0, 0, 0])

# 2b · several inside the window: counted, still named as confirming
w3 = Watcher(Client(), watches=[
    watch("TV", "media_player.tv", "device_tracker.tv"),
    watch("STB", "media_player.stb", "device_tracker.stb"),
], now=lambda: t["now"])
w3.client.states["media_player.tv"] = "unavailable"
w3.client.states["media_player.stb"] = "unavailable"
w3.tick()
check("several inside the window: 'Confirming 2 devices…'",
      (w3.report().get("hero") or {}).get("headline"), "Confirming 2 devices…")

# 8 · A-1/A-3/A-13, RELOCATED FROM THE GLASS (pro_two_signal_honesty_bench
# drove these against Pro's OLD client-side counting; the counting now lives
# HERE, so the pins moved here with it — never deleted, re-homed):
# only a signal that has ANSWERED is counted "confirmed two ways"; silent
# (bound but mute), unasked (deliberately not probed) and none (nothing
# bound) are all named "on state alone" — counted OUT LOUD, never hidden,
# and the two numbers reconcile to the watched total.
w4 = Watcher(Client(), watches=[
    watch("TV", "media_player.tv", "device_tracker.tv"),          # confirmed
    watch("CAM", "media_player.stb", "device_tracker.stb",
          kind="camera"),          # healthy camera: deliberately NOT probed
    watch("SHIELD", "media_player.amp", "device_tracker.amp"),    # mute witness
    watch("AMP", "media_player.avr"),                             # nothing bound
], now=lambda: t["now"])
w4.client.states.update({"media_player.amp": "on",
                         "device_tracker.amp": "unavailable",     # says nothing
                         "media_player.avr": "on"})
w4.tick()
check("counting is a served WORD now: answered=1 counted, silent/unasked/"
      "none all named on state alone, and the numbers reconcile",
      (w4.report().get("hero") or {}).get("sub"),
      "4 devices watched · 1 confirmed two ways · 3 on state alone")

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

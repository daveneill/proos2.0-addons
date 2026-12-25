"""
Assist FALSE-FAILURE bench — run: python3 tests/assist_false_failure_bench.py

THE DEFECT THIS EXISTS FOR — Dave, 12 Aug, 4:06pm, in the Bedroom:

    "Even though it turned the TV on, went to Apple TV and launched Netflix,
     it said there is a problem!!!"

WHAT ACTUALLY HAPPENED. app_launch worked — Core's own log shows the launch,
and the room's verdict sensor said `watch_bedroom_bedroom_apple_tv` the whole
time, republished every 2 seconds. But `verify` was pointed at the Apple TV
driver's RAW STATE, and that driver cannot see app playback: it sat at 'idle'
while Netflix played, past verify's full 15-second wait. verify said "failed";
Assist honestly relayed a witness that could not see the answer.

The Office bug (register 105) was a tool telling the truth about an HTTP call
and a lie about the house. This is a tool telling the truth about one driver
and a lie about the room. Same fault class, mirrored: THERE, success was
claimed without evidence; HERE, failure was. Both directions of a claim must
be earned.

THE FIX IS INFORMATION, NOT A SCENARIO. The model now learns, at every surface
it actually touches (app_launch result, verify's failure note, the tool
descriptions, doctrine 6), that: a raw device state is ONE witness, not the
machine; activities are judged by the room's verdict sensor; and when
witnesses disagree, the user's eyes outrank every sensor — ask what they SEE.

WHAT KIND OF BENCH THIS IS. The t_verify and t_app_launch checks CALL CODE and
pin the payloads those tools hand the model — behaviour of the tools' output
contract. The final three checks are SPELLING PINS on tool descriptions and
doctrine, named as such per the register-101 rule: they assert the words
exist, not that the model obeys them. Whether the model obeys is the manual
gate at the foot.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import assist                                        # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


# ── verify: a media_player that NEVER confirms (the driver's blindness) ────
class _BlindClient:
    """A driver that reports 'idle' forever, exactly like the Bedroom Apple TV
    while Netflix played."""
    def snapshot(self, ids):
        return {e: {"entity_id": e, "state": "idle", "attributes": {}}
                for e in ids}

    def area_registry(self):
        return [{"area_id": "bedroom", "name": "Bedroom"}]


_orig_wait = assist.ToolRunner._VERIFY_WAIT
assist.ToolRunner._VERIFY_WAIT = 0            # the bench must not sleep 15s
try:
    r = assist.ToolRunner.__new__(assist.ToolRunner)
    r.client = _BlindClient()
    r.actions = []
    out = r.t_verify({"checks": [{"entity_id": "media_player.bedroom_atv",
                                  "expect_state": "playing"}]})
    check("a never-confirming media_player still fails the check (honesty kept)",
          out.get("all_pass") is False)
    note = out.get("note") or ""
    check("  …but the failure note names the ROOM'S VERDICT SENSOR as the "
          "witness to consult",
          "proos_activity" in note)
    check("  …says the driver may be BLIND, so idle is not proof of failure",
          "idle" in note and ("cannot" in note.lower() or "blind" in note.lower()))
    check("  …and sends the model to the user's eyes when witnesses disagree",
          "SEE" in note or "see" in note.split("ask the user")[-1]
          if "ask the user" in note else "SEE" in note)
finally:
    assist.ToolRunner._VERIFY_WAIT = _orig_wait

# ── app_launch: success must carry WHICH witness judges the outcome ────────
# RE-PINNED, register 867: the launch is the room's SHORTCUT's (shortcuts.launch), so the stand-in is that and a shortcut is set up
from proos import shortcuts as _shortcuts                       # noqa: E402
import tempfile as _tempfile                                    # noqa: E402
os.environ["PROOS_DATA_DIR"] = _tempfile.mkdtemp(prefix="proos_ff_")
_shortcuts.set_room("bedroom", [{"app": "netflix", "name": "Netflix", "target": "media_player.bedroom_atv", "method": "select_source", "token": "Netflix", "platform": "apple_tv"}])
_orig_launch = _shortcuts.launch
_shortcuts.launch = lambda client, project, aid, sc, power=True: {
    "ok": True, "app": "netflix", "target": "media_player.bedroom_atv", "confirmed": True}
try:
    r2 = assist.ToolRunner.__new__(assist.ToolRunner)
    r2.client = _BlindClient()
    r2.project = None
    r2.user = {"id": "u1", "name": "T"}
    r2.actions = []
    res = r2.t_app_launch({"area_id": "bedroom", "app": "Netflix"})
    check("a successful app_launch names the verdict sensor to verify by",
          res.get("verify_by") == "sensor.proos_activity_bedroom")
    n = res.get("note") or ""
    check("  …and its note says raw 'idle' is NOT evidence of failure",
          "idle" in n and "NOT evidence" in n)
    check("  …and offers the user's own screen as the final witness",
          "screen" in n)
finally:
    _shortcuts.launch = _orig_launch

# ── SPELLING PINS (register-101 rule: named as what they are) ──────────────
# These assert the words exist where the model reads them — nothing more.
_desc = {t["name"]: t["description"] for t in assist.TOOLS}
check("SPELLING PIN: app_launch's description points at the verdict sensor, "
      "never raw state",
      "verdict_sensor" in _desc["app_launch"] and "idle" in _desc["app_launch"])
check("SPELLING PIN: verify's description says a failed check is ONE witness",
      "ONE WITNESS" in _desc["verify"])
doc = assist._system_doctrine({"id": "u1", "name": "T", "is_admin": True},
                              "Test Home")
check("SPELLING PIN: doctrine 6 — a failure must be as earned as a success",
      "as earned as a success" in doc and "verdict wins" in doc)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
print("""
MANUAL GATE — the sentence that started this:
  From the Bedroom, ask for Netflix. When the TV comes on and Netflix appears,
  Assist must SAY it's on — never announce a problem the user can refute by
  looking at the screen. If its sensors genuinely disagree, the right words
  are a question ("is Netflix showing on the TV?"), not a failure report.
""")
sys.exit(1 if FAIL else 0)

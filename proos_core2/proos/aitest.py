"""TEST THE ROOM, RUN BY ASSIST — register 2315 (Dave 2 Jan 2027 17:28/17:32/17:46).

Dave: "The whole point of test the room is have AI run all scenarios and if it cant confirm ask to confirm" — the fixed
checklist (activitytest.prove) cannot cover every home. Stage 1:

  1 Assist plans the test for THIS room from how it is set up (the brief below hands it the room, its activities and their
    steps, its devices and what each reports), and runs every scenario through its own tools.
  2 A PASS IS ALWAYS A READING. Assist's activity_test reads every device back; the report may call a scenario passed only
    when this run saw that reading pass, or "witnessed" only when the installer said yes to it. Anything else is
    unconfirmed, whatever the model writes.
  3 On a failure Assist finds why, fixes that activity (activity_rewrite — which refuses to turn it into a different
    activity, 2314) and tests again, a few tries, before asking.
  4 It asks the installer only what it cannot read (ask_installer): one question at a time, on the Test the Room screen,
    with its time left. No answer in ASK_WAIT_S → "no answer", and it carries on.
  5 It ends with a plain report (test_report): what it tested, what it changed and why, what is still unconfirmed.
  6 Stop ends it at the next step and the room is turned off (the room's own TV Off).

LIMITS, enforced here at Assist's one dispatch (ToolRunner.run), not left to the model: while a test runs Assist may READ
anything, change only THIS room's ProOS activities, run them, and send commands to THIS room's own devices to find out what
works. Nothing else: no automations, scenes, integrations, settings, other rooms.
"""
from __future__ import annotations

import json
import threading
import time

ASK_WAIT_S = 180
MAX_TURNS = 8
LOG_KEEP = 120

_local = threading.local()

# what a test may do beyond reading (ToolRunner's own tool names; the platform's acts arrive as ha_call_service)
TEST_TOOLS = ("test_note", "ask_installer", "test_report")
ACTIVITY_ACTS = ("activity_rewrite", "activity_test", "room_activity")
ROOM_ACTS = ("room_off", "device_control")
DEVICE_DOMAINS = ("media_player", "remote", "switch", "select", "button", "number")
RESULTS = ("passed", "witnessed", "fixed", "unconfirmed", "failed")


def current(runner=None):
    """The test this Assist turn is running inside (it travels on Assist's ToolRunner — a round of reads runs on several
    threads, so it is never looked up per thread), or None."""
    return getattr(runner, "aitest", None) if runner is not None else None


def _entities_in(args):
    out = []

    def add(x):
        if isinstance(x, str):
            out.append(x)
        elif isinstance(x, list):
            out.extend(i for i in x if isinstance(i, str))
    a = args or {}
    add(a.get("entity_id"))
    add(a.get("script_entity_id"))
    t = a.get("target")
    if isinstance(t, dict):
        add(t.get("entity_id"))
    d = a.get("data") or a.get("service_data")
    if isinstance(d, dict):
        add(d.get("entity_id"))
    return out


def refusal(job, name, args, is_read):
    """None when a test may make this call; else the refusal the model reads."""
    if job.get("stop") and name != "test_report":
        return {"error": "the installer pressed Stop — end now: call test_report with what you have"}
    if name in TEST_TOOLS or is_read:
        return None
    mine = "script.%s_" % job["prefix"]
    if name in ACTIVITY_ACTS:
        eid = str((args or {}).get("script_entity_id") or "")
        if not eid.startswith(mine):
            return {"error": "Test the Room changes and runs only this room's activities (%s…)" % mine}
        return None
    if name == "room_off":
        aid = str((args or {}).get("area_id") or "")
        return None if aid in ("", job["area_id"]) else {"error": "Test the Room works in %s only" % job["room"]}
    if name in ("device_control", "ha_call_service"):
        dom = str((args or {}).get("domain") or "")
        ents = _entities_in(args)
        if name == "ha_call_service" and dom and dom not in DEVICE_DOMAINS:
            return {"error": "Test the Room may only send commands to this room's own devices "
                             "(%s), not %s services" % (", ".join(DEVICE_DOMAINS), dom)}
        if not ents or any(e not in job["entities"] for e in ents):
            return {"error": "Test the Room may only send commands to this room's own devices: %s"
                             % ", ".join(sorted(job["entities"]))[:600]}
        return None
    return {"error": "Test the Room may only change this room's ProOS activities and send commands to this room's own "
                     "devices — %s is not allowed while a test runs" % name}


def log(job, kind, text):
    with job["_lock"]:
        rows = job["run"].setdefault("log", [])
        rows.append({"t": time.time(), "kind": kind, "text": str(text)[:400]})
        del rows[:-LOG_KEEP]


def record_test(job, eid, out):
    """activity_test's result, as the READING the report is held to."""
    passed = bool((out or {}).get("passed"))
    bad = [r.get("what", "") + " → " + str(r.get("reading")) for r in (out or {}).get("readings") or [] if not r.get("pass")]
    with job["_lock"]:
        job["readings"][eid] = passed
        steps = job["run"].setdefault("steps", [])
        steps.append({"alias": (out or {}).get("alias") or eid, "script": eid,
                      "status": "passed" if passed else "unconfirmed", "failed": bad[:6],
                      "seconds": (out or {}).get("seconds")})
        job["run"]["passed"] = sum(1 for s in steps if s.get("status") == "passed")
        job["run"]["current"] = (out or {}).get("alias") or eid
    log(job, "tested", "%s — %s%s" % ((out or {}).get("alias") or eid, "passed" if passed else "not confirmed",
                                      (": " + "; ".join(bad[:3])) if bad else ""))


def ask(job, question, eid=None):
    """One question on the screen; waits for the installer. 'yes' / 'no' / 'no answer' / 'stopped'."""
    ev = threading.Event()
    with job["_lock"]:
        r = job["run"]
        n = int(r.get("asked") or 0) + 1
        r["asked"] = n
        r["asking"] = {"id": n, "question": str(question)[:300], "step": eid or "", "until": time.time() + ASK_WAIT_S,
                       "_ev": ev, "_ans": None}
    log(job, "asked", question)
    t0, ans = time.time(), "no answer"
    while time.time() - t0 < ASK_WAIT_S:
        if ev.wait(1.0):
            with job["_lock"]:
                ans = (job["run"].get("asking") or {}).get("_ans") or "no answer"
            break
        if job.get("stop"):
            ans = "stopped"
            break
    with job["_lock"]:
        job["run"].pop("asking", None)
        if eid and ans == "yes":
            job["witnessed"].add(eid)
    log(job, "answered", "%s → %s" % (question, ans))
    return ans


def report(job, summary, results):
    """The end report, held to what this run actually saw."""
    fixed_by = set(job.get("rewritten") or ())
    out = []
    for x in results if isinstance(results, list) else []:
        if not isinstance(x, dict):
            continue
        eid = str(x.get("script_entity_id") or "")
        want = str(x.get("result") or "unconfirmed")
        want = want if want in RESULTS else "unconfirmed"
        seen = job["readings"].get(eid)
        if want in ("passed", "fixed") and seen is not True:
            want = "witnessed" if eid in job["witnessed"] else "unconfirmed"
        if want == "witnessed" and eid not in job["witnessed"] and seen is not True:
            want = "unconfirmed"
        if want == "passed" and eid in fixed_by:
            want = "fixed"
        out.append({"scenario": str(x.get("scenario") or eid)[:160], "script": eid, "result": want,
                    "note": str(x.get("note") or "")[:300]})
    with job["_lock"]:
        job["run"]["report"] = {"summary": str(summary or "")[:1500], "results": out}
    log(job, "report", summary or "")
    return {"ok": True, "results": out}


def brief(room, area_id, display, activities, devices):
    """What Assist is handed: the room as it is set up, and the rules of the test."""
    lines = ["TEST THE ROOM — %s (area %s). The installer pressed Start: you have their yes to run this room's "
             "activities (the TV and sound will turn on, change and turn off) — call activity_test with consented=true."
             % (room, area_id),
             "",
             "THE ROOM: display %s." % (display or "none saved"),
             "Activities (what each IS — never turn one into another; a Watch TV is the TV's OWN live TV tuner, never an "
             "app or another source):"]
    for a in activities:
        lines.append("- %s · %s · kind %s%s — steps: %s" % (
            a.get("script"), a.get("alias"), a.get("kind"),
            (" · source %s" % a["source"]) if a.get("source") else (" · TV tuner input %s" % a["tv_input"]
                                                                   if a.get("tv_input") else ""),
            "; ".join(a.get("steps") or [])[:500]))
    lines.append("Devices in the room (what each reports now):")
    for d in devices:
        lines.append("- %s" % json.dumps(d, ensure_ascii=False)[:700])
    lines += ["",
              "YOUR JOB: plan the scenarios THIS room needs, run every one, and prove each by reading the devices.",
              "- FIRST call test_note with your whole plan: every scenario you will run, in order, in one short line each.",
              "- Fix the activity that fails. If you must change a shared step (Display On), every Watch activity that "
              "uses it must be tested again before you report — earlier passes no longer count.",
              "- Cover each activity from rest (the room off — its TV Off first), switching between activities, and TV "
              "Off. Add the start states that matter here: the TV fully off, in Art Mode, already on another source.",
              "- Say what you are about to do with test_note before each scenario, in a few plain words.",
              "- A pass is ONLY a reading: activity_test reads every device back. Never call something passed on your "
              "own judgement.",
              "- When a reading is wrong, find out why from the devices themselves (read them; send a command to THIS "
              "room's device and read it back), fix the activity with activity_rewrite (say why), then test it again. "
              "Up to three tries per activity before you ask.",
              "- Ask the installer (ask_installer) ONLY what no reading can tell you — a picture, the sound — one short "
              "yes/no question at a time, naming the activity.",
              "- Change only this room's ProOS activities; never devices' settings, automations, scenes or other rooms.",
              "- Finish with test_report: one result per scenario (passed / fixed / witnessed / unconfirmed / failed) and "
              "a short plain summary of what you changed and why. Then leave the room off."]
    return "\n".join(lines)


def start(runs, lock, room, area_id, prefix, entities, chat_fn, rest_fn, brief_text, who="installer"):
    """Start the test in the background. (ok, error)."""
    with lock:
        cur = runs.get(room)
        if cur and cur.get("state") == "running":
            return False, "a test is already running in %s" % room
        run = {"state": "running", "mode": "ai", "started": time.time(), "room": room, "area_id": area_id,
               "log": [], "steps": [], "passed": 0, "who": who}
        runs[room] = run
    job = {"run": run, "_lock": lock, "room": room, "area_id": area_id, "prefix": prefix,
           "entities": set(entities or ()), "readings": {}, "witnessed": set(), "rewritten": set(), "stop": False}
    _JOBS[room] = job

    def _go():
        session = "aitest-%s-%d" % (area_id, int(time.time()))
        text = brief_text
        try:
            log(job, "note", "Assist is reading the room and planning the test")
            for turn in range(MAX_TURNS):
                out = chat_fn(text, session, job) or {}
                if out.get("reply"):
                    _r = str(out["reply"])
                    if _r.startswith(("I have been at this longer", "I ran out of steps")):
                        log(job, "note", "Assist finished a round of work — carrying on")   # 2315b: a pause, not the end
                    else:
                        log(job, "assist", _r)
                if out.get("error"):
                    log(job, "error", out["error"])
                if run.get("report") or job["stop"]:
                    break
                text = ("Carry on with Test the Room in %s from where you are. When every scenario is done, call "
                        "test_report." % room)
            else:
                log(job, "note", "The test reached its limit of %d rounds" % MAX_TURNS)
        except Exception as e:                            # noqa: BLE001
            log(job, "error", str(e))
            with lock:
                run["error"] = str(e)[:300]
        finally:
            try:
                log(job, "note", "Turning the room off")
                rest_fn()
            except Exception as e:                        # noqa: BLE001
                log(job, "error", "TV Off: %s" % e)
            with lock:
                run["state"] = "stopped" if job["stop"] else ("done" if run.get("report") else "error")
                if run["state"] == "error" and not run.get("error"):
                    run["error"] = "Assist ended without a report"
                run["finished"] = time.time()
                run.pop("asking", None)
            _JOBS.pop(room, None)

    threading.Thread(target=_go, daemon=True, name="aitest-%s" % area_id).start()
    return True, None


_JOBS: dict = {}


def stop(room):
    job = _JOBS.get(room)
    if not job:
        return False
    job["stop"] = True
    log(job, "note", "Stop pressed — finishing the step in hand, then turning the room off")
    return True

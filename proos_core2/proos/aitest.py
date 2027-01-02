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

ASK_WAIT_S = 45          # 2321b (Dave 2 Jan 21:06), was 180
MAX_TURNS = 8
MAX_TRIES = 3          # 2321: tests of one activity in the fixing phase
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
        return {"error": "the installer pressed Stop — end now"}
    if job.get("phase") == "devices":
        # 2321: getting to know the devices — reads only, and the notes
        if is_read or name in ("device_note", "test_note"):
            return None
        return {"error": "while getting to know the devices Assist only reads — %s is not allowed" % name}
    if name in TEST_TOOLS or name == "device_note" or is_read:
        return None
    if name == "activity_test":
        eid = str((args or {}).get("script_entity_id") or "")
        if job.setdefault("tries", {}).get(eid, 0) >= MAX_TRIES:
            return {"error": "three tries at %s are used — stop and let the report say what is still wrong" % eid}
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
        src = ((args or {}).get("data") or (args or {}).get("service_data") or {})
        src = src.get("source") if isinstance(src, dict) else None
        svc = str((args or {}).get("service") or (args or {}).get("action") or "")
        if job.get("display") in ents and src and "select_source" in svc + dom:
            allowed = set((job.get("inputs") or {}).values()) | {job.get("tv_input") or "TV"}
            if src not in allowed:
                return {"error": "AV Setup says the display's inputs are %s — Test the Room keeps to AV Setup's "
                                 "connections and does not search other inputs. If one looks wrong, ask the installer "
                                 "to check AV Setup." % ", ".join(sorted(allowed))}
        if not ents or any(e not in job["entities"] for e in ents):
            return {"error": "Test the Room may only send commands to this room's own devices: %s"
                             % ", ".join(sorted(job["entities"]))[:600]}
        return None
    return {"error": "Test the Room may only change this room's ProOS activities and send commands to this room's own "
                     "devices — %s is not allowed while a test runs" % name}


def _display_selects(seq, display):
    """Every input an activity's steps (nested too) select on the display."""
    out = []

    def walk(n):
        if isinstance(n, list):
            for x in n:
                walk(x)
        elif isinstance(n, dict):
            act = str(n.get("action") or n.get("service") or "")
            if act == "media_player.select_source":
                t = n.get("target") or {}
                e = (t.get("entity_id") if isinstance(t, dict) else None) or n.get("entity_id")
                e = e if isinstance(e, list) else [e]
                if display in e and isinstance(n.get("data"), dict) and n["data"].get("source"):
                    out.append(str(n["data"]["source"]))
            for v in n.values():
                if isinstance(v, (list, dict)):
                    walk(v)
    walk(seq)
    return out


def wrong_input(job, variables, sequence):
    """2319 (Dave 2 Jan 19:53 "The av setup should be just advising how it's connected"): AV Setup's connections are the
    facts. A rewrite may not put an activity on an input other than the one AV Setup gives it. None when it keeps to them."""
    disp, v = job.get("display"), variables or {}
    if not disp:
        return None
    kind = v.get("proos_kind")
    want = None
    if kind == "watch_source":
        want = (job.get("inputs") or {}).get(v.get("proos_source"))
    elif kind == "watch_tv":
        want = v.get("proos_tv_input") or job.get("tv_input")
    if not want:
        return None
    bad = [x for x in _display_selects(sequence, disp) if x != want]
    if bad:
        return ("AV Setup says this is on %s — Test the Room keeps to AV Setup's connections and may not put it on %s. "
                "Fix how it gets to %s (timing, a retry); if AV Setup itself is wrong, ask the installer to check it there."
                % (want, ", ".join(sorted(set(bad))), want))
    return None


def log(job, kind, text):
    with job["_lock"]:
        rows = job["run"].setdefault("log", [])
        rows.append({"t": time.time(), "kind": kind, "text": str(text)[:400]})
        del rows[:-LOG_KEEP]


def record_test(job, eid, out):
    """activity_test's result, as the READING the report is held to."""
    tries = job.setdefault("tries", {})
    tries[eid] = tries.get(eid, 0) + 1
    passed = bool((out or {}).get("passed"))
    bad = [r.get("what", "") + " → " + str(r.get("reading")) for r in (out or {}).get("readings") or [] if not r.get("pass")]
    with job["_lock"]:
        job["readings"][eid] = passed
        steps = job["run"].setdefault("steps", [])
        if job.get("phase") == "fixing":      # 2321: a retest goes on the activity's own row, not a new one
            for st in steps:
                if st.get("script") == eid:
                    st.setdefault("tries", []).append({"passed": passed, "seconds": (out or {}).get("seconds"),
                                                       "failed": bad[:6]})
            job["run"]["current"] = (out or {}).get("alias") or eid
            steps = None
    if steps is None:
        log(job, "tested", "%s — %s%s" % ((out or {}).get("alias") or eid, "passed" if passed else "not yet",
                                          (": " + "; ".join(bad[:3])) if bad else ""))
        return
    with job["_lock"]:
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


def brief(room, area_id, display, activities, devices, connections=None):
    """What Assist is handed: the room as it is set up, and the rules of the test."""
    lines = ["TEST THE ROOM — %s (area %s). The installer pressed Start: you have their yes to run this room's "
             "activities (the TV and sound will turn on, change and turn off) — call activity_test with consented=true."
             % (room, area_id),
             "",
             "THE ROOM: display %s." % (display or "none saved"),
             "AV SETUP — HOW IT IS CONNECTED (the installer's facts; never search for an input, never change one): %s"
             % (json.dumps(connections or {}, ensure_ascii=False)),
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
              "- Keep to AV Setup: each source is on the input AV Setup gives it. When the TV does not land there, fix HOW "
              "it gets there (timing, a retry). If it still cannot, ask the installer once to check AV Setup — never try "
              "other inputs.",
              "- Ask the installer (ask_installer) ONLY what no reading can tell you — a picture, the sound — one short "
              "yes/no question at a time, naming the activity.",
              "- Change only this room's ProOS activities; never devices' settings, automations, scenes or other rooms.",
              "- Finish with test_report: one result per scenario (passed / fixed / witnessed / unconfirmed / failed) and "
              "a short plain summary of what you changed and why. Then leave the room off."]
    return "\n".join(lines)


def start(runs, lock, room, area_id, prefix, entities, chat_fn, rest_fn, brief_text, who="installer",
          display=None, inputs=None, tv_input=None):
    """Start the test in the background. (ok, error)."""
    with lock:
        cur = runs.get(room)
        if cur and cur.get("state") == "running":
            return False, "a test is already running in %s" % room
        run = {"state": "running", "mode": "ai", "started": time.time(), "room": room, "area_id": area_id,
               "log": [], "steps": [], "passed": 0, "who": who}
        runs[room] = run
    job = {"run": run, "_lock": lock, "room": room, "area_id": area_id, "prefix": prefix,
           "entities": set(entities or ()), "readings": {}, "witnessed": set(), "rewritten": set(), "stop": False,
           "display": display, "inputs": dict(inputs or {}), "tv_input": tv_input}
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
    with job["_lock"]:
        job["run"]["stop"] = True          # 2321: the runner's standing question sees Stop too
    log(job, "note", "Stop pressed — finishing the step in hand, then turning the room off")
    return True



# ── REGISTER 2321 (Dave 2 Jan 2027 20:11/20:17/20:24 — "Test the Room — worked out", agreed with the mocks) ──────────
# ONE job, three phases on one screen: 1 Assist gets to know the room's devices (reads only; every note says where it came
# from); 2 1.0's Prove the Room runs every scenario (activitytest.prove — readings, ProOS's verdict, asked at the moment,
# Stop); 3 every activity that did not pass goes to Assist WITH its readings and the platform's trace of that run, which
# fixes how it gets there (never AV Setup, never what the activity is) and tests it again — three tries at most. The
# report is ProCore's, from the readings, never the AI's words. The room always ends off.

def device_note(job, device, text, source):
    src = str(source or "Reading")[:40]
    with job["_lock"]:
        job["run"].setdefault("devices", []).append({"device": str(device or "")[:80], "text": str(text or "")[:240],
                                                     "source": src})
    return {"ok": True}


def devices_brief(room, devices, connections):
    return "\n".join([
        "TEST THE ROOM — %s — STEP 1 OF 3: GET TO KNOW THE DEVICES. Nothing is run yet." % room,
        "AV Setup (how it is connected — the installer's facts): %s" % json.dumps(connections or {}, ensure_ascii=False),
        "The room's devices as they read now: %s" % json.dumps(devices, ensure_ascii=False)[:5000],
        "Read each device with your tools (its integration, what it supports, its source list, the platform's recent "
        "traces of this room's activities). For each thing that matters to turning it on, switching its input or sound, "
        "or turning it off, call device_note(device, text, source) — one short plain line; source = \"Reading\", "
        "\"Trace <time>\" or \"Documentation\". Only what you read — never a guess. At most 4 notes a device. Then stop."])


def fix_brief(room, step, tries_left, trace, notes, connections):
    bad = ["%s read %s" % (r.get("what"), r.get("reading")) for r in (step.get("failed") or []) + (step.get("rest_failed") or [])]
    return "\n".join([
        "TEST THE ROOM — %s — STEP 3 OF 3: FIX WHAT DID NOT PASS." % room,
        "Activity: %s (%s). It did not pass: %s." % (step.get("alias"), step.get("script"),
                                                   "; ".join(bad) or (step.get("final") or {}).get("error") or "not confirmed"),
        ("The installer answered \"%s\" to \"%s\"." % (step.get("answer"), step.get("question"))) if step.get("question") else "",
        "The platform's trace of that run (which step did what): %s" % json.dumps(trace or [], ensure_ascii=False)[:3500],
        "What is known about the devices: %s" % json.dumps(notes or [], ensure_ascii=False)[:2000],
        "AV Setup (facts — never change them, never try other inputs): %s" % json.dumps(connections or {}, ensure_ascii=False),
        "Find WHY from the trace and the readings, in one line. Change HOW the activity gets there (order, a wait, a retry, a "
        "command the integration documents) with activity_rewrite, saying why. Then activity_test it (the installer's "
        "Start is their yes). %d tests left for this activity. If a shared step (Display On) changes, say so. Keep to AV "
        "Setup and to what the activity is. When it passes, or the tests are used, stop." % tries_left])


def commission(runs, lock, room, area_id, prefix, entities, plan_labels, chat_fn, prove_fn, trace_fn, rest_fn,
               devices, connections, who="installer", display=None, inputs=None, tv_input=None):
    """Start Test the Room (the three phases) in the background. (ok, error)."""
    with lock:
        cur = runs.get(room)
        if cur and cur.get("state") == "running":
            return False, "a test is already running in %s" % room
        run = {"state": "running", "mode": "ai", "phase": "devices", "started": time.time(), "room": room,
               "area_id": area_id, "plan": list(plan_labels), "log": [], "steps": [], "devices": [], "who": who}
        runs[room] = run
    job = {"run": run, "_lock": lock, "room": room, "area_id": area_id, "prefix": prefix,
           "entities": set(entities or ()), "readings": {}, "witnessed": set(), "rewritten": set(), "stop": False,
           "display": display, "inputs": dict(inputs or {}), "tv_input": tv_input, "phase": "devices", "tries": {}}
    _JOBS[room] = job

    def _phase(name, line):
        job["phase"] = name
        with lock:
            run["phase"] = name
        log(job, "note", line)

    def _go():
        sess = "aitest-%s-%d" % (area_id, int(time.time()))
        try:
            _phase("devices", "Getting to know this room's devices")
            try:
                chat_fn(devices_brief(room, devices, connections), sess + "-d", job)
            except Exception as e:                        # noqa: BLE001 — the test runs without the notes
                log(job, "error", "Couldn't read the devices: %s" % str(e)[:160])
            if not job["stop"]:
                _phase("testing", "Testing every activity")
                out = prove_fn(job) or {}
                with lock:
                    run["steps"] = out.get("steps") or run.get("steps") or []
            todo = []
            for st in list(run.get("steps") or []):
                if st.get("status") in ("unconfirmed", "failed") and st.get("kind") in ("watch_source", "watch_tv", "tv_off") \
                        and st.get("script") and st["script"] not in [t["script"] for t in todo]:
                    todo.append(st)
            if todo and not job["stop"]:
                _phase("fixing", "Assist is fixing what didn't pass")
                for st in todo:
                    if job["stop"]:
                        break
                    eid = st["script"]
                    log(job, "note", "Fixing %s" % st.get("alias"))
                    try:
                        chat_fn(fix_brief(room, st, MAX_TRIES, trace_fn(eid), run.get("devices"), connections),
                                sess + "-f-" + eid.split(".")[-1], job)
                    except Exception as e:                # noqa: BLE001
                        log(job, "error", "Assist couldn't fix %s: %s" % (st.get("alias"), str(e)[:160]))
                    if job["readings"].get(eid):
                        with lock:
                            for s2 in run["steps"]:
                                if s2.get("script") == eid and s2.get("status") in ("unconfirmed", "failed"):
                                    if s2.get("phase") == "switch":
                                        # Assist's test ran it from the room's off, not from another activity — say so
                                        s2["final"] = {"error": "Assist's fix was tested from off — test again to check "
                                                                "it from another activity"}
                                    else:
                                        s2.update(status="fixed", ok=True)
                if job.get("shared_changed") and not job["stop"]:
                    # a shared step (Display On) changed — the passes before it no longer count: prove the room again
                    job["shared_changed"] = False
                    _phase("testing", "A shared step changed — testing every activity again")
                    fixed = {s2["script"] for s2 in run.get("steps") or [] if s2.get("status") == "fixed"}
                    out = prove_fn(job) or {}
                    with lock:
                        run["steps"] = out.get("steps") or []
                        for s2 in run["steps"]:
                            if s2.get("script") in fixed and s2.get("status") == "passed":
                                s2["status"] = "fixed"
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
                steps = run.get("steps") or []
                results = [{"scenario": s.get("alias"), "script": s.get("script"), "result": s.get("status"),
                            "note": "; ".join("%s read %s" % (r.get("what"), r.get("reading"))
                                              for r in (s.get("failed") or []))[:300]} for s in steps]
                changed = [l["text"] for l in run.get("log") or [] if l.get("kind") == "changed"]
                ok = sum(1 for s in steps if s.get("status") in ("passed", "witnessed", "fixed"))
                run["report"] = {"summary": "%d of %d passed.%s" % (ok, len(steps), (" Assist changed: " + " · ".join(changed))
                                                                  if changed else ""), "results": results,
                                 "changed": changed}
                run["passed"], run["total"] = ok, len(steps)
                run["state"] = "stopped" if job["stop"] else "done"
                run["phase"] = "done"
                run["finished"] = time.time()
                run.pop("asking", None)
            _JOBS.pop(room, None)

    threading.Thread(target=_go, daemon=True, name="aitest-%s" % area_id).start()
    return True, None

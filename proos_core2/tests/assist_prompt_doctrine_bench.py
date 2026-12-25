"""
Assist prompt doctrine bench — run: python3 tests/assist_prompt_doctrine_bench.py

Assist Redesign A4 (6 Aug): the system prompt must (a) tell the agent to LOOK
before it speaks — call room_status and act via room_volume/room_media rather
than guess, the fix for "already muted" on the wrong speaker; and (b) name the
caller's ROLE tier and what that tier may do, so capability is doctrine not
scattered code. Homeowner gets plain-language + no commissioning; installer/tech
get the pro capabilities.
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


HOME = {"id": "u1", "name": "Dave", "is_admin": True}            # installer tier
OWNER = {"id": "u2", "name": "Sam"}                              # homeowner tier
TECH = {"id": "u3", "name": "Pat", "tech": True, "is_admin": True}   # tech tier (a Tech is always a platform admin — register 721)

p_home = assist._system_prompt(OWNER, "Test Home")
p_inst = assist._system_prompt(HOME, "Test Home")
p_tech = assist._system_prompt(TECH, "Test Home")

# (a) LOOK BEFORE YOU SPEAK — the confirm-not-assume doctrine, pointing at tools
check("prompt names room_status (the LOOK tool)", "room_status" in p_home)
check("prompt names room_volume (endpoint-resolved act)", "room_volume" in p_home)
check("prompt names room_media", "room_media" in p_home)
check("prompt forbids assuming state / 'already muted'",
      "already muted" in p_home.lower() or "never assume" in p_home.lower()
      or "look before" in p_home.lower())

# (b) the caller's tier is named in every prompt
check("homeowner tier named", "homeowner" in p_home.lower())
check("installer tier named", "installer" in p_inst.lower())
check("tech tier named", "tech" in p_tech.lower())

# capability doctrine: homeowner cannot commission; pro can
check("homeowner told they cannot commission",
      "commission" in p_home.lower())
check("homeowner plain-language rule present",
      "plain" in p_home.lower() and "homeowner" in p_home.lower())

# an installer/tech prompt does NOT carry the homeowner-only restriction block
check("installer prompt has no homeowner restriction",
      "You are talking with a HOMEOWNER" not in p_inst)
check("tech prompt has no homeowner restriction",
      "You are talking with a HOMEOWNER" not in p_tech)

# ── THE PROMPT SAYS WHAT THE CODE DOES (12 Sep 2026, register 424) ──────
# This check used to be titled "unlock stays pro-only" and tested only that
# the word "unlock" appeared — which was true of a sentence that had been
# WRONG since 23 Aug (reg 266): the code lets every tier unlock with an
# explicit yes, and the prompt kept telling the model only pros could. A
# bench that pins a word rather than a law goes green while the product
# lies. It pins the law now, and it reads the law off the CODE: if
# t_lock_control ever stops asking the homeowner for a yes, or starts
# refusing them outright, the prompt must change with it and this fails.
import inspect as _inspect                                        # noqa: E402
_lock_src = _inspect.getsource(assist.ToolRunner.t_lock_control)
check("code: unlock is consent-gated, not tier-gated",
      'action == "unlock" and not args.get("confirmed")' in _lock_src
      and "_is_pro(" not in _lock_src and "_tier(" not in _lock_src)
check("prompt: every tier may unlock WITH an explicit yes — same law as the code",
      "explicit yes" in p_home and "unlock" in p_home.lower()
      and "Installer, tech and Developer may unlock" not in p_home)
check("prompt: disarm carries the same consent law",
      "disarm" in p_home.lower())
check("prompt no longer promises settings/integrations/network — no Assist tool does them",
      "integrations and the network" not in p_tech)

# ── RE-ANCHORED BY THE CUT (19 Aug 2026, register 227) ──────────────────
# The doctrine was 3,216 words. Everything TOPIC-specific in it — true
# only when that subject arises — moved to the knowledge store (register
# 226), read when relevant instead of recited before every question. The
# rulings did not change and were not dropped: the pin follows the
# content. Delete one from the store and these fail.
from proos import knowledge as _kstore                            # noqa: E402

STORE = " ".join(" ".join(d["body"].lower().split())
                 for d in _kstore.shipped())

# device signals — the remote./tracker is CONNECTIVITY, not power (7 Aug,
# brand-agnostic): Assist reads the media_player for state, never the remote.
for label, p in (("homeowner", p_home), ("installer", p_inst)):
    low = p.lower()
    check("%s: the remote/tracker is connectivity, not power (store)" % label,
          "connectivity" in STORE and "not power" in STORE)
    check("%s: reads the media_player for real state (store)" % label,
          "read the media_player" in STORE)

# SPEAK THE HOME'S WORDS — EVERY TIER (Summary Review, 13 Aug; Dave: "friendly
# names across the board, not entities — when Assist is communicating it is
# also using friendly words and can't leak by mistake"). The found gap
# (register 119): the "name devices the way the home does, never entity ids"
# rule rode ONLY the homeowner suffix — installers never got it. The rule
# governs SPEECH at every tier; ids stay legal inside tool calls. These
# checks CALL _system_prompt per tier and read what each tier is actually
# told.
for label, p in (("homeowner", p_home), ("installer", p_inst), ("tech", p_tech)):
    low = p.lower()
    check("%s: told to speak friendly names, never ids" % label,
          "never an entity id" in low and "speak the home's words" in low)
    check("%s: told ids stay legal inside tool calls" % label,
          "stay in tool calls" in low)

# ── THE RULE I WROTE AT 18:10 AEST, AND TOOK BACK OUT (19 Aug 2026) ─────
# Assist handed Dave a limitation instead of doing the job, so I added 80
# words of instruction telling it not to. He read it and said the obvious
# thing: "how have we gone from Assist using the HA MCP with our ProOS as
# additional tools, to you writing rules again."
#
# He was right. The direction is FEWER instructions and MORE of the
# platform's own tools. A rule telling the model not to give up is a worse
# fix than removing the ProOS tool that failed it. The clause is gone; the
# tool cull is the fix. This pin exists so it cannot quietly come back.
for label, p in (("homeowner", p_home), ("installer", p_inst), ("tech", p_tech)):
    check("%s: no rule telling the model not to give up" % label,
          "a tool that failed is not a thing this home cannot do"
          not in p.lower())
# The method it should reach for lives in the knowledge store, where it is
# READ when it is relevant instead of recited before every question.
check("the by-hand method is in the knowledge store, not the prompt",
      "read the devices" in STORE and "a saved thing you have not run" in STORE)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)

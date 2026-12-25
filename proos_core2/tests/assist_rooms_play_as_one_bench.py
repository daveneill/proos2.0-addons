"""ROOMS THAT PLAY AS ONE — Assist can group, because the product always could.
Run: python3 tests/assist_rooms_play_as_one_bench.py

Register 516, 19 Sep 2026. Dave: "I asked it to play triple m 80s in all the
rooms and it just played the same in every room, not one room and then grouped
it, and when I asked it to group it it said it does not have control of
grouping or zoning — we have that I believe with the native audio players and
ProOS Music, can you confirm that also."

CONFIRMED, off his own box, before a line was written:

    media_player.office       supported_features 8322623   (the GROUPING bit set)
    media_player.family_room  group_members [ryans_room, family_room]

Two of his rooms were grouped AT THAT MOMENT. And the homeowner app has grouped
rooms for months — dashboard.html's group sheet calls media_player.join and
unjoin directly, with its own optimistic state and a "Playing in X + Y" label.

THE PRODUCT COULD ALWAYS DO IT. ASSIST HAD NO VERB FOR IT. So Assist told the
truth about itself, and the person heard "ProOS cannot do this" about something
ProOS does on its own glass. That is the worst kind of gap: not a missing
capability, a missing sentence.

So this adds NO mechanism (register 495 — if the platform already does it, use
the platform). It is the same two service calls the glass has always made,
reachable by speech, read back rather than assumed.

PINNED:
 1. the verb exists, and it is offered to EVERY tier — grouping is ordinary
    control of the committed home, like volume
 2. it is the PLATFORM's join/unjoin, not a ProOS zoning scheme
 3. a room with no speaker, or one this box cannot name, is NAMED BACK — "I
    grouped three of the four" is a lie by omission
 4. the result is read from group_members, and an unsettled group says so
 5. the model is TOLD that more than one room is one answer, not a loop
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import assist as A                                    # noqa: E402

PASS = 0
FAIL = []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


# ── 1 · THE VERB EXISTS, AND EVERY TIER MAY USE IT ──────────────────────────
TOOLS = {t["name"]: t for t in A._TOOLS} if hasattr(A, "_TOOLS") else {}
if not TOOLS:
    for _n in dir(A):
        _v = getattr(A, _n)
        if isinstance(_v, list) and _v and isinstance(_v[0], dict) and _v[0].get("name"):
            TOOLS = {t["name"]: t for t in _v if isinstance(t, dict) and t.get("name")}
            if "room_media" in TOOLS:
                break
check("the tool list was found", "room_media" in TOOLS)
check("ROOMS CAN BE GROUPED BY SPEECH", "room_group" in TOOLS)
check("  ...and it is ungated, like volume and transport — grouping is "
      "ordinary control of the committed home",
      "room_group" not in (getattr(A, "_TOOL_GATES", {}) or {}))
check("  ...the runner has the verb", hasattr(A.ToolRunner, "t_room_group"))

SCHEMA = (TOOLS.get("room_group") or {}).get("input_schema", {}).get("properties", {})
for k in ("host", "rooms", "action"):
    check("  ...it takes %s" % k, k in SCHEMA)

DESC = (TOOLS.get("room_group") or {}).get("description", "")
check("the description tells the model when it is the answer",
      "everywhere" in DESC.lower() and "group" in DESC.lower())
check("  ...and warns that starting it separately is NOT the same answer",
      "drift" in DESC.lower() or "not the same" in DESC.lower())

# ── 2 · IT IS THE PLATFORM'S GROUPING, NOT A PROOS ONE ──────────────────────
import inspect                                                   # noqa: E402
SRC = inspect.getsource(A.ToolRunner.t_room_group)
check("it calls the PLATFORM's own join", '"media_player", "join"' in SRC)
check("  ...and the platform's own unjoin", '"media_player", "unjoin"' in SRC)
check("  ...with group_members, which is the platform's model",
      '"group_members"' in SRC)
check("  ...and invents no zoning of its own",
      "zone" not in SRC.lower().replace("zoning or", ""))

# ── 3 · THE ANSWER IS READ BACK, NOT ASSUMED ───────────────────────────────
check("the group is read from group_members after the call",
      SRC.count("_read(host)") >= 2)
check("  ...it waits, because Sonos takes a moment to settle",
      "for _i in range(" in SRC)
check("  ...and an unsettled group SAYS SO rather than claiming success",
      '"note"' in SRC and "show it yet" in SRC)
check("a room with no speaker is named back, never silently dropped",
      '"not_found"' in SRC)

# ── 4 · THE MODEL IS TOLD, OR THE VERB MIGHT AS WELL NOT EXIST ─────────────
# The gap was never capability. It was that nothing said so. A tool the model
# does not reach for is the same silence in a new place.
for engine in (False, True):
    d = A._music_doctrine(engine)
    check("doctrine (engine %s): more than one room is ONE answer"
          % ("linked" if engine else "absent"),
          "room_group" in d and "drifts out of time" in d)
    check("  ...and it never says grouping cannot be done here",
          "Never say grouping or zoning cannot be done here" in d)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

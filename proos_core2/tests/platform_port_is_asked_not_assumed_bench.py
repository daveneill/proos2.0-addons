"""
THE PLATFORM'S PORT IS ASKED, NOT ASSUMED — register 929.
run: python3 tests/platform_port_is_asked_not_assumed_bench.py

Read on the G-Flip master, 17 Oct 2026 21:30: Core 1.0.977 answered /health through the door, but
/assist/chat with the owner's own valid token → 401 "authentication required". auth.verify asked the
platform at the written "http://homeassistant:8123"; `ha core info` on that unit → port: 80 (Home Assistant
2026.8 made 80 the default for NEW Home Assistant OS installs). Every new box rejected every sign-in.
Dave, 21:34: "As long as this is the supported method for the platform moving forward" — the Supervisor's
documented GET /core/info gives an add-on the platform's port and ssl.

DRIVEN: platformaddr.base() with the Supervisor's answer stood in; auth.verify with the WebSocket call stood
in (records the address it was sent to); proauth._bases and provision._onboard_bases; ha_ws._ws_target on the
address produced. Fails on 1.0.977 (auth.verify always used :8123).
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_port_"))
from proos import platformaddr as P                              # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


ASKED = []


def answer(info=None, fail=False):
    def ask():
        ASKED.append(1)
        if fail:
            raise ConnectionError("Supervisor not answering")
        return info
    return ask


def fresh():
    P._cache.update(base=None, at=0.0, source=None)
    del ASKED[:]


# 1 · the G-Flip: a new install on port 80
fresh()
P.ASK = answer({"port": 80, "ssl": False, "version": "2026.10.2"})
check("a new install (the G-Flip, read 21:30: port 80) → http://homeassistant:80",
      P.base() == "http://homeassistant:80" and P.source() == "supervisor")
# 2 · Dave's house box: an older install keeps 8123
fresh()
P.ASK = answer({"port": 8123, "ssl": False})
check("an install that kept 8123 (Dave's house box) → http://homeassistant:8123, as before", P.base() == "http://homeassistant:8123")
# 3 · a box with its own certificate
fresh()
P.ASK = answer({"port": 8123, "ssl": True})
check("ssl true → the secure scheme", P.base() == "https://homeassistant:8123")
# 4 · the answer is kept, then asked again
fresh()
P.ASK = answer({"port": 80, "ssl": False})
P.base()
P.base()
check("the answer is kept — the Supervisor is not asked on every sign-in", len(ASKED) == 1)
P._cache["at"] -= P.PLATFORM_ADDR_RECHECK_S + 1
P.ASK = answer({"port": 8124, "ssl": False})
check("…and asked again after PLATFORM_ADDR_RECHECK_S (a changed port is followed)",
      P.base() == "http://homeassistant:8124" and len(ASKED) == 2)
check("…force asks at once", (P.base(force=True) or True) and len(ASKED) == 3)
# 5 · the Supervisor not answering
fresh()
P.ASK = answer(fail=True)
check("Supervisor never answered (off-box bench, first boot) → the old address, said to be a fallback",
      P.base() == "http://homeassistant:8123" and P.source() == "fallback")
fresh()
P.ASK = answer({"port": 80, "ssl": False})
P.base()
P._cache["at"] -= P.PLATFORM_ADDR_RECHECK_S + 1
P.ASK = answer(fail=True)
check("Supervisor answered once, then blipped → its last word is kept (never back to 8123 on a box that is on 80)",
      P.base() == "http://homeassistant:80" and P.source() == "supervisor")
fresh()
P.ASK = answer({"ssl": False})
check("an answer with no port is not trusted → fallback", P.base() == "http://homeassistant:8123")
check("every address carries an explicit port (ha_ws reads a missing port as 8123)",
      all(":" in a.split("//")[1] for a in ("http://homeassistant:80", P.base())))

# 6 · the three places that reach the platform directly
fresh()
P.ASK = answer({"port": 80, "ssl": False})
from proos import auth as A                                      # noqa: E402
import proos.ha_ws as W                                          # noqa: E402
SENT = []


def fake_ws(base_url, token, msg_type, **kw):
    SENT.append(base_url)
    return {"id": "u1", "name": "Dave", "is_owner": True, "is_admin": True}


W.ws_command = fake_ws
A._CACHE.clear()
u = A.verify("a-valid-token")
check("auth.verify checks a sign-in at the address the Supervisor gave (port 80) — the 21:30 401 cannot recur",
      SENT == ["http://homeassistant:80"] and (u or {}).get("id") == "u1")
from proos import proauth, provision                            # noqa: E402
check("the installer door (proauth) tries the asked address first, then the Supervisor's proxy",
      [b for b, _ in proauth._bases()] == ["http://homeassistant:80", "http://supervisor/core"])
check("onboarding (provision) the same", [b for b, _ in provision._onboard_bases()] == ["http://homeassistant:80", "http://supervisor/core"])
check("the WebSocket target for that address is port 80 on the platform's own name",
      W._ws_target("http://homeassistant:80") == ("homeassistant", 80, "/api/websocket"))
src = open(os.path.join(HERE, "..", "proos", "auth.py"), encoding="utf-8").read()
check("auth.verify no longer sends to the written _HA address (it is only platformaddr's own last resort)",
      'ws_command(_HA,' not in src and "ws_command(_platform()," in src)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

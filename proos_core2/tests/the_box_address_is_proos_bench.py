"""THE BOX'S ADDRESS IS ProOS'S — register 945.
Run: python3 tests/the_box_address_is_proos_bench.py

Dave, 18 Oct 2026, on the first flashed G-Flip: "thats a home assistant signin that was supposed to be gone and only
ours"; asked for in the new image. DRIVEN: the real platformdoor.ensure against a stand-in platform and Supervisor;
the real panelsetup.kiosk_options/platform_port; READ: Core answers inside its container on port 80, mapped only
where the image turns it on.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_door_"))
from proos import platformdoor as D                               # noqa: E402
from proos import panelsetup as P                                  # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


class Plat:
    def __init__(self, hosts, internal=None, ip="192.168.8.120"):
        self.hosts, self.internal, self.ip, self.writes = hosts, internal, ip, []

    def ws(self, t, **f):
        if t == "http/config":
            return {"stable": ({"server_port": 8123, "server_host": self.hosts} if self.hosts is not None else {"server_port": 80}),
                    "pending": None}
        if t == "get_config":
            return {"internal_url": self.internal}
        if t == "config/core/update":
            self.writes.append(f)
            self.internal = f["internal_url"]
            return {}
        raise RuntimeError("unexpected " + t)

    def sup(self, m, p, b=None, timeout=None):
        assert p == "/network/info"
        return {"interfaces": [{"interface": "enp3s0", "primary": True, "ipv4": {"address": [self.ip + "/24"]}},
                               {"interface": "hassio", "primary": False, "ipv4": {"address": ["172.30.32.1/23"]}}]}


p = Plat(["127.0.0.1", "172.30.32.1"])
r = D.ensure(p.sup, p.ws)
check("a box whose platform is bound inside it: the address the platform gives out is the box's own — ProOS's door "
      "(port 80) — got %r" % p.internal, r["inside"] and p.internal == "http://192.168.8.120")
p.writes.clear()
D.ensure(p.sup, p.ws)
check("  …a right box gets no write", p.writes == [])
p.ip = "192.168.8.77"
D.ensure(p.sup, p.ws)
check("  …the box's address moves (DHCP) → the platform's moves with it (the 13 Sep law)", p.internal == "http://192.168.8.77")

for hosts, why in ((None, "no bind list (every address)"), (["0.0.0.0"], "0.0.0.0"), (["127.0.0.1", "192.168.8.120"], "a LAN address")):
    q = Plat(hosts, internal="http://192.168.8.240:8123")
    r = D.ensure(q.sup, q.ws)
    check("a platform on the home's network (%s) is never touched" % why, not r["inside"] and q.writes == [])


class Old(Plat):
    def ws(self, t, **f):
        if t == "http/config":
            raise RuntimeError("unknown command")
        return super().ws(t, **f)


o = Old(["127.0.0.1"])
r = D.ensure(o.sup, o.ws)
check("an older platform with no stored HTTP settings: nothing done, said", o.writes == [] and "http/config" in r.get("error", ""))

# the kiosk opens the platform where it now is
check("the kiosk opens the platform on its own port: 80 → http://127.0.0.1, 8123 → http://127.0.0.1:8123",
      P.kiosk_options(None, 80)["ha_url"] == "http://127.0.0.1" and P.kiosk_options(None, 8123)["ha_url"] == "http://127.0.0.1:8123")
check("  …the port is asked of the Supervisor (/core/info), 80 when it cannot say",
      P.platform_port(lambda m, p_, b=None, timeout=None: {"port": 8123}) == 8123
      and P.platform_port(lambda m, p_, b=None, timeout=None: (_ for _ in ()).throw(RuntimeError("x"))) == 80)

SRV = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
CFG = open(os.path.join(HERE, "..", "config.yaml"), encoding="utf-8").read()
# RE-PINNED, register 947: the listeners are made by _proos_server (IPv6 and IPv4 together) — the rule unchanged.
check("READ: Core answers inside its container on port 80 too (never fatal), and keeps the platform's address every minute",
      "_proos_server(80, Handler).serve_forever()" in SRV and "_pdoor.ensure(_sv, _ws_call)" in SRV)

# 947 DRIVEN: the real listener code, cut from server.py, answers on IPv6 AND IPv4 on one port
import socket as _so                                               # noqa: E402
import threading as _th                                            # noqa: E402
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer  # noqa: E402
_src = SRV[SRV.index("class _DualStackServer(ThreadingHTTPServer):"):SRV.index("def _sv(method, path, payload=None")]
_ns = {"ThreadingHTTPServer": ThreadingHTTPServer, "socket": _so}
exec(_src, _ns)


class _H(BaseHTTPRequestHandler):
    def do_GET(self):
        b = b"proos"
        self.send_response(200); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

    def log_message(self, *a):
        pass


_srv = _ns["_proos_server"](0, _H)
_port = _srv.server_address[1]
_th.Thread(target=_srv.serve_forever, daemon=True).start()


def _get(host):
    try:
        fam = _so.AF_INET6 if ":" in host else _so.AF_INET
        c = _so.socket(fam, _so.SOCK_STREAM); c.settimeout(3); c.connect((host, _port))
        c.sendall(b"GET /pro HTTP/1.0\r\nHost: proos.local\r\n\r\n")
        data = b""
        while True:
            d = c.recv(65536)
            if not d:
                break
            data += d
        return data.endswith(b"proos")
    except Exception:
        return False


_v6 = isinstance(_srv, _ns["_DualStackServer"])
check("947: Core's listener answers by IPv4 (a browser using the box's number) — got %r" % _get("127.0.0.1"), _get("127.0.0.1"))
check("  …and by IPv6, on the same port (Safari using the box's name, proos.local)%s" % ("" if _v6 else " — SKIPPED: no IPv6 here"),
      (not _v6) or _get("::1"))
_srv.shutdown()
check("READ: the box's port 80 is mapped to Core on NO box by default — only the ProOS image turns it on",
      '\n  "80/tcp": null\n' in CFG)
ZIP = open(os.path.join(HERE, "..", "zipfiles.txt"), encoding="utf-8").read().split()
check("READ: the module ships", "proos/platformdoor.py" in ZIP)

print("\n%d checks passed, %d failed%s" % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)

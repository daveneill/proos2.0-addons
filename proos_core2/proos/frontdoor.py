"""ProOS'S OWN FRONT DOOR — build 1 of the "only serve ProOS" plan (register 808; Dave 13 Oct 06:15 "I need it all changed to
only serve ProOS", 06:49 "go").

READ FIRST (register 805): the apps and pages never use the platform's own pages. They use its data paths only — /api/*
(REST, the websocket, camera streams, images, webhooks), /auth/login_flow and /auth/token (sign-in), /auth/external/*
(an integration's own web sign-in coming back), /auth/providers, and /local/*. So ProOS's door answers a person with
ProOS's pages and its own sign-in, and passes ONLY those paths through to the platform inside the box, byte for byte.
Everything else of the platform's — its sign-in page, its screens, its settings — is never served here.

Build 1 is this door on Core's own port; the platform's port is untouched. Build 3 (with Dave's OK on the day) moves the
platform inside the box and this door onto the box's main address.

The platform's address inside the box is read from the Supervisor (/core/info: its address and port), never typed.
The passthrough is a plain pipe: the request goes in as it came (minus proxy headers the platform would refuse), the
platform's answer comes back as it left — streams and the websocket included.
"""
from __future__ import annotations

import socket
import threading
import time

PLATFORM_PREFIXES = ("api/", "local/", "auth/external/")
PLATFORM_EXACT = ("api", "auth/token", "auth/login_flow", "auth/providers")
NOT_PASSED = ("api/hassio_ingress/",          # the Supervisor's own door — never through ours
              "api/proos_core_only/")        # 1330d: the door's paths for Core alone, inside the box
DROP_HEADERS = ("connection", "keep-alive", "proxy-connection", "proxy-authorization", "x-forwarded-for",
                "x-forwarded-host", "x-forwarded-proto", "forwarded", "x-real-ip", "x-ingress-path")
IDLE_S = 600            # plumbing: a passed-through connection with nothing moving either way for this long is closed
CONNECT_S = 10          # plumbing: how long reaching the platform inside the box may take
ADDR_KEPT_S = 60        # plumbing: how long the Supervisor's answer about the platform's address is reused
MARKER = "<script>window.PROOS_FRONT_DOOR=1</script>"

_ADDR = {"at": 0.0, "addr": None}


def is_platform_path(path):
    """True for the platform paths ProOS's pages and app use — and only those."""
    p = str(path or "").split("?")[0].lstrip("/")
    if any(p.startswith(x) for x in NOT_PASSED):
        return False
    pl = p.rstrip("/")
    return pl in PLATFORM_EXACT or pl.startswith("auth/login_flow/") or any(p.startswith(x) for x in PLATFORM_PREFIXES)


ANOTHER_DOOR_HEADERS = ("X-Ingress-Path", "X-Forwarded-For", "X-Remote-User-Id")


def came_through_another_door(headers):
    """True when a proxy in front of Core sent this request (the Supervisor's ingress adds X-Forwarded-For and, for a
    signed-in session, X-Remote-User-Id — read in its 2026.09.3 source; older Supervisors added X-Ingress-Path).
    A person's browser on the home network sends none of these."""
    return any(headers.get(h) for h in ANOTHER_DOOR_HEADERS)


def platform_address(info_fn, now=None):
    """(host, port) of the platform inside the box, from the Supervisor's /core/info — or None, said by the caller."""
    now = now or time.time()
    if _ADDR["addr"] and now - _ADDR["at"] < ADDR_KEPT_S:
        return _ADDR["addr"]
    try:
        d = info_fn("/core/info") or {}
    except Exception:                                            # noqa: BLE001
        d = {}
    host, port = d.get("ip_address"), d.get("port")
    if not host or not port:
        return _ADDR["addr"]          # the last answer the Supervisor gave, if any; never a made-up one
    _ADDR.update(at=now, addr=(str(host), int(port)))
    return _ADDR["addr"]


# ── ProOS ONLY (register 1261, step 3 of 3 — Dave 8 Nov 21:08: "my app is discovered by my app no other app will see it
# at all"; "no stupid pages that have prompts"). While the platform's config folder holds the quiet file (the same one
# switch that stops the platform announcing itself, door build 6), a sign-in reaches the platform ONLY for ProOS's own:
# the iPhone apps (home and Pro), the Android app (1260), and ProOS's pages — which sign in as their own address, the
# box's or ProOS Connect's. Anyone else is answered "not found", with nothing in it — no page, no reason.
# READ: every ProOS sign-in sends a client id (pro.html / dashboard.html: their origin; the apps: their identity; Core's
# own sign-ins go to the platform directly, never through this door). Nothing of ProOS calls /auth/providers.
APP_CLIENTS = ("https://protechsystems.com.au/proos", "https://protechsystems.com.au/proos-android")
OWN_DOMAIN = "proos.com.au"
SIGN_IN_PATHS = ("auth/login_flow", "auth/token", "auth/authorize")
CLOSED_PATHS = ("auth/providers",)      # only other apps ask it (to draw their own sign-in); ProOS never does


def _host_of(url):
    s = str(url or "").strip()
    if "://" not in s:
        return ""
    return s.split("://", 1)[1].split("/", 1)[0].split("?", 1)[0].lower()


def client_allowed(cid, headers=None):
    """True for a ProOS sign-in: one of ProOS's apps, a page on ProOS's own domain, or a page served from the very
    address this request came to (the box's pages sign in as their own origin)."""
    c = str(cid or "").strip()
    if c.rstrip("/") in APP_CLIENTS:
        return True
    host = _host_of(c)
    if not host:
        return False
    name = host.rsplit(":", 1)[0] if host.count(":") == 1 else host
    if name == OWN_DOMAIN or name.endswith("." + OWN_DOMAIN):
        return True
    headers = headers or {}
    seen = {str(headers.get(h) or "").strip().lower() for h in ("Host", "X-Forwarded-Host")} - {""}
    return host in seen


def sign_in_path(path):
    """'closed' (nobody), 'sign_in' (ProOS only), or '' (not a sign-in) — for a path the door passes."""
    p = str(path or "").split("?")[0].strip("/")
    if p in CLOSED_PATHS:
        return "closed"
    if p in SIGN_IN_PATHS or p.startswith("auth/login_flow/"):
        return "sign_in"
    return ""


def client_of(method, path, body, ctype):
    """The client id a sign-in request names — from its address (authorize), its JSON (login flow) or its form
    (token). None when it names none."""
    from urllib.parse import parse_qs, urlsplit
    import json as _json
    q = parse_qs(urlsplit(str(path or "")).query)
    if q.get("client_id"):
        return q["client_id"][0]
    raw = body or b""
    # 2166 (Dave 27 Dec 17:56, Pro 2 "Error: Something went wrong"): the platform's own sign-in page sends its JSON with
    # no Content-Type (frontend src/data/auth.ts createLoginFlow/submitLoginFlow: fetch(..., {body: JSON.stringify(..)})
    # → text/plain), so a JSON body is read as JSON whatever it is labelled.
    if "json" in str(ctype or "").lower() or raw.lstrip()[:1] == b"{":
        try:
            d = _json.loads(raw.decode("utf-8") or "{}")
            return d.get("client_id") if isinstance(d, dict) else None
        except Exception:                                        # noqa: BLE001
            return None
    return form_fields(raw, ctype).get("client_id")


def form_fields(raw, ctype=None):
    """A form's fields, either way a form is sent. 2173 (seen on the test machine 27 Dec 23:20: the box's own sign-in
    page's last step, /auth/token, refused): the platform's page sends its token step as FormData — multipart/form-data
    (home-assistant-js-websocket lib/auth.ts fetchToken: new FormData()) — while the apps send a plain form."""
    from urllib.parse import parse_qs
    raw = raw or b""
    ct = str(ctype or "")
    if "multipart/form-data" in ct.lower() or raw.lstrip()[:2] == b"--":
        try:
            from email.parser import BytesParser
            from email.policy import HTTP
            if "boundary=" not in ct:
                first = raw.lstrip().split(b"\r\n", 1)[0].split(b"\n", 1)[0]
                ct = "multipart/form-data; boundary=" + first[2:].decode("latin-1").strip()
            msg = BytesParser(policy=HTTP).parsebytes(b"Content-Type: " + ct.encode("latin-1") + b"\r\n\r\n" + raw)
            out = {}
            for part in msg.iter_parts():
                name = part.get_param("name", header="content-disposition")
                if name and name not in out:
                    out[name] = (part.get_payload(decode=True) or b"").decode("utf-8", "replace")
            return out
        except Exception:                                        # noqa: BLE001
            return {}
    try:
        return {k: v[0] for k, v in parse_qs(raw.decode("utf-8")).items() if v}
    except Exception:                                            # noqa: BLE001
        return {}


def is_revoke(body, ctype=None):
    """A sign-in being ENDED (the token address with action=revoke) names no client — it only ever takes access away."""
    try:
        return form_fields(body, ctype).get("action") == "revoke"
    except Exception:                                            # noqa: BLE001
        return False


def refuse(handler):
    """Plain not-found, nothing in it."""
    handler.close_connection = True
    handler.send_response(404)
    handler.send_header("Content-Length", "0")
    handler.send_header("Cache-Control", "no-store")
    handler.end_headers()
    return "refused"


def only_proos_on(config_dir, quiet_file):
    import os
    return os.path.exists(os.path.join(config_dir, quiet_file))


# REGISTER 1263 — ON BY DEFAULT (Dave 9 Nov 07:52: "make sure this is all part of the installed shipped image … and is on
# by default"). Every box is ProOS-only from its first start. A tech who turns it off is remembered in Core's own data
# (OFF_MARK), so Core never turns it back on over their choice; turning it on again clears the mark.
OFF_MARK = "only_proos_off"


def ensure_default(config_dir, quiet_file, data_dir):
    """Converge a box to ProOS-only unless a tech chose off. Returns 'written', 'on', or 'off by choice'."""
    import os
    if os.path.exists(os.path.join(data_dir, OFF_MARK)):
        return "off by choice"
    qp = os.path.join(config_dir, quiet_file)
    if os.path.exists(qp):
        return "on"
    with open(qp, "w") as fp:
        fp.write("ProOS only - written by ProOS Core (register 1263: on by default)\n")
    return "written"


def set_choice(on, config_dir, quiet_file, data_dir):
    """The switch: on writes the quiet file and clears the off mark; off removes the file and records the choice."""
    import os
    qp, mark = os.path.join(config_dir, quiet_file), os.path.join(data_dir, OFF_MARK)
    if on:
        if os.path.exists(mark):
            os.remove(mark)
        with open(qp, "w") as fp:
            fp.write("ProOS only - written by ProOS Core (register 1261)\n")
    else:
        with open(mark, "w") as fp:
            fp.write("turned off by a tech (register 1263)\n")
        if os.path.exists(qp):
            os.remove(qp)
    return only_proos_on(config_dir, quiet_file)


def wants_upgrade(headers):
    return "websocket" in str(headers.get("Upgrade") or "").lower()


def request_head(command, path, headers):
    """The request as the platform should see it: same method, path and headers; proxy headers dropped; one request
    per connection unless it is a websocket upgrade."""
    up = wants_upgrade(headers)
    lines = ["%s %s HTTP/1.1" % (command, path)]
    for k, v in headers.items():
        if k.lower() in DROP_HEADERS:
            continue
        if k.lower() == "upgrade" and not up:
            continue
        lines.append("%s: %s" % (k, v))
    lines.append("Connection: Upgrade" if up else "Connection: close")
    return ("\r\n".join(lines) + "\r\n\r\n").encode("latin-1")


def mark_page(html_bytes):
    """The page served through the door knows it: it then reaches Core AND the platform through its own address."""
    s = html_bytes.decode("utf-8")
    i = s.find("<head>")
    if i < 0:
        return html_bytes
    i += len("<head>")
    return (s[:i] + MARKER + s[i:]).encode("utf-8")


def _copy(src_read, dst_send, idle):
    """Copy until either side ends. src_read(n) -> bytes ('' at the end)."""
    while True:
        try:
            chunk = src_read(65536)
        except (socket.timeout, OSError, ValueError):
            return
        if not chunk:
            return
        try:
            dst_send(chunk)
        except OSError:
            return


def _auth_reading(reader, headers):
    """REGISTER 2275 — TEMPORARY DIAGNOSTIC (Dave 31 Dec 09:39 "why is there 4360 refused signins"). Reads the app's
    first websocket message as it passes and prints which of the box's sign-ins its pass belongs to (the first 8
    characters of the sign-in's id), when the pass was made and when it expires, and the app build. The pass itself is
    never printed or kept. The bytes go on unchanged."""
    import base64 as _b64
    import json as _js
    state = {"buf": b"", "done": False}
    ua = str(headers.get("User-Agent") or "")
    app = ""
    for k in ("build:",):
        if k in ua:
            app = ua.split(k, 1)[1].split(";", 1)[0]
    who = "Home2" if "ProOSHome2" in ua else ("Pro2" if "ProOSPro2" in ua else "page")

    def _look():
        b = state["buf"]
        if len(b) < 2:
            return False
        ln = b[1] & 0x7F
        i = 2
        if ln == 126:
            if len(b) < 4:
                return False
            ln = int.from_bytes(b[2:4], "big"); i = 4
        elif ln == 127:
            return True
        mask = b[i:i + 4] if b[1] & 0x80 else b""
        i += len(mask)
        if len(b) < i + ln:
            return False
        data = bytes(b[i + k] ^ mask[k % 4] for k in range(ln)) if mask else b[i:i + ln]
        if b[0] & 0x40:                                          # compressed message (permessage-deflate)
            import zlib as _z
            try:
                data = _z.decompressobj(-15).decompress(data + b"\x00\x00\xff\xff")
            except Exception:                                    # noqa: BLE001
                pass
        try:
            m = _js.loads(data.decode("utf-8"))
        except Exception:                                        # noqa: BLE001
            print("  [door 2275] %s app build %s · first message not readable (%d bytes, flags %02x)"
                  % (who, app or "?", ln, b[0]), flush=True)
            return True
        if not (isinstance(m, dict) and m.get("type") == "auth"):
            print("  [door 2275] %s app build %s · first message is %r, not a sign-in" % (who, app or "?",
                  (m.get("type") if isinstance(m, dict) else type(m).__name__)), flush=True)
        if isinstance(m, dict) and m.get("type") == "auth":
            tok = str(m.get("access_token") or "")
            try:
                part = tok.split(".")[1]
                c = _js.loads(_b64.urlsafe_b64decode(part + "=" * (-len(part) % 4)))
                now = time.time()
                print("  [door 2275] %s app build %s · sign-in %s · made %s · expires %s (%s)" % (
                    who, app or "?", str(c.get("iss") or "?")[:8],
                    time.strftime("%d %b %H:%M:%S", time.localtime(c.get("iat") or 0)),
                    time.strftime("%d %b %H:%M:%S", time.localtime(c.get("exp") or 0)),
                    "EXPIRED %ds ago" % int(now - c["exp"]) if c.get("exp") and c["exp"] < now else "still in date"),
                    flush=True)
            except Exception:                                    # noqa: BLE001
                print("  [door 2275] %s app build %s · sign-in not readable (%d chars)" % (who, app or "?", len(tok)),
                      flush=True)
        return True

    def read(n):
        chunk = reader(n)
        if not state["done"] and chunk:
            state["buf"] += chunk
            try:
                state["done"] = _look() or len(state["buf"]) > 65536
            except Exception:                                    # noqa: BLE001
                state["done"] = True
            if state["done"]:
                state["buf"] = b""
        return chunk
    return read


def passthrough(handler, addr, connect=None, body=None):
    """Pass handler's request to the platform at addr and its answer back. Returns a word for the log. body: the
    request's body when the door already read it (to see who is signing in); otherwise it is streamed."""
    connect = connect or socket.create_connection
    if not addr:
        body = b'{"error": "the platform inside the box can\'t be found right now"}'
        handler.send_response(502)
        handler.send_header("Content-Type", "application/json")
        handler.send_header("Content-Length", str(len(body)))
        handler.end_headers()
        handler.wfile.write(body)
        return "no_address"
    try:
        up = connect(addr, CONNECT_S)
    except OSError as e:
        body = ('{"error": "the platform inside the box didn\'t answer (%s)"}' % type(e).__name__).encode()
        handler.send_response(502)
        handler.send_header("Content-Type", "application/json")
        handler.send_header("Content-Length", str(len(body)))
        handler.end_headers()
        handler.wfile.write(body)
        return "platform_silent"
    handler.close_connection = True
    upgrade = wants_upgrade(handler.headers)
    try:
        up.settimeout(IDLE_S)
        up.sendall(request_head(handler.command, handler.path, handler.headers))
        n = 0 if body is not None else int(handler.headers.get("Content-Length") or 0)
        if body:
            up.sendall(body)
        while n > 0:
            chunk = handler.rfile.read(min(n, 65536))
            if not chunk:
                break
            up.sendall(chunk)
            n -= len(chunk)
        client = handler.connection
        try:
            client.settimeout(IDLE_S)
        except OSError:
            pass
        if upgrade:
            reader = getattr(handler.rfile, "read1", handler.rfile.read)
            reader = _auth_reading(reader, handler.headers)          # 2275 diagnostic (temporary, test box)
            t = threading.Thread(target=_copy, args=(reader, up.sendall, IDLE_S), daemon=True)
            t.start()
            _copy(up.recv, client.sendall, IDLE_S)
            try:
                up.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            t.join(2)
        else:
            _copy(up.recv, client.sendall, IDLE_S)
        return "passed"
    finally:
        try:
            up.close()
        except OSError:
            pass


def diag_relay(listen_port, target):
    """REGISTER 2275c — TEMPORARY DIAGNOSTIC: the ProOS Connect line passes through here to the platform, unchanged,
    so the same reading (_auth_reading) sees which sign-in a remote app presents. Bytes go on as they came."""
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("127.0.0.1", int(listen_port)))
    srv.listen(64)

    def one(c):
        try:
            u = socket.create_connection(target, CONNECT_S)
        except OSError:
            c.close()
            return
        head = b""
        while b"\r\n\r\n" not in head and len(head) < 65536:
            x = c.recv(65536)
            if not x:
                break
            head += x
        u.sendall(head)
        rest = b""
        hdrs = {}
        if b"\r\n\r\n" in head:
            h, rest = head.split(b"\r\n\r\n", 1)
            lines = h.decode("latin-1").split("\r\n")
            for ln in lines[1:]:
                if ":" in ln:
                    k, v = ln.split(":", 1)
                    hdrs[k.strip()] = v.strip()
            hdrs["_ws"] = "/api/websocket" in lines[0]
        state = {"first": rest}

        def raw(n):
            if state["first"]:
                b, state["first"] = state["first"], b""
                return b
            return c.recv(n)
        reader = _auth_reading(raw, hdrs) if hdrs.get("_ws") else raw
        def up():
            try:
                while True:
                    b = reader(65536)
                    if not b:
                        break
                    u.sendall(b)
            except OSError:
                pass
            try:
                u.shutdown(socket.SHUT_WR)
            except OSError:
                pass
        threading.Thread(target=up, daemon=True).start()
        try:
            while True:
                b = u.recv(65536)
                if not b:
                    break
                c.sendall(b)
        except OSError:
            pass
        for x in (c, u):
            try:
                x.close()
            except OSError:
                pass

    def loop():
        while True:
            c, _ = srv.accept()
            threading.Thread(target=one, args=(c,), daemon=True).start()
    threading.Thread(target=loop, daemon=True).start()

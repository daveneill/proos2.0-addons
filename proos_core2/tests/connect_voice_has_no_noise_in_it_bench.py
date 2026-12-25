"""CONNECT'S VOICE CARRIES ONLY THE VOICE (register 970d, 21 Oct 2026).
Run: python3 core/tests/connect_voice_has_no_noise_in_it_bench.py

Dave, 18:37: "when I use the voice the response has a loud ticking sound over the top of the voice". Measured on the
G-Flip: a fresh sentence's audio had a burst every 0.1 s, even in the silence before the first word, on Core 1.0.1060
(which already sent each sentence to the platform whole). Connect's relay answers in HTTP/1.0 — the Python standard
library's default — and wrapped every 0.1 s of a fresh sentence in chunk framing ("12c0\\r\\n" … "\\r\\n"), which HTTP/1.0
does not have, so the framing went through Caddy as audio. A cached sentence (sent with a length) was clean.

DRIVEN: the real relay over a real socket, Azure faked, reading the RAW bytes on the wire — exactly what Caddy reads.
"""
import os
import socket
import sys
import tempfile
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
RELAY_DIR = os.path.join(HERE, "..", "..", "connect", "relay")
sys.path.insert(0, RELAY_DIR)
_DATA = tempfile.mkdtemp(prefix="proos_cv_")
os.environ["PROOS_CONNECT_DIR"] = os.path.join(_DATA, "connect")
os.environ["PROOS_CONNECT_HOMES"] = os.path.join(_DATA, "pub", "homes.caddy")
import importlib.util                                                # noqa: E402
# the relay loaded by its own file — a bench that drives the code says so (new_benches_say_what_they_are)
_spec = importlib.util.spec_from_file_location("relay", os.path.join(RELAY_DIR, "relay.py"))
relay = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(relay)

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


PCM = bytes((i * 7) % 256 for i in range(4800 * 3 + 1234))    # 3.25 pieces of "audio"


class FakeAzure:
    status = 200

    def __init__(self):
        self.left = PCM

    def read(self, n=-1):
        n = len(self.left) if n is None or n < 0 else n
        out, self.left = self.left[:n], self.left[n:]
        return out


class FakeConn:
    def close(self):
        pass


relay.azure_open = lambda key, text: (FakeConn(), FakeAzure())
relay.load = lambda: {"azure_key": "k"}
relay.H._box = lambda self, st: ({"box_id": "b1"}, None)
relay.H._count = lambda self, *a, **k: None
srv = relay.ThreadingHTTPServer(("127.0.0.1", 0), relay.H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
PORT = srv.server_address[1]


def raw_post(text):
    body = ('{"text": "%s"}' % text).encode()
    s = socket.create_connection(("127.0.0.1", PORT), timeout=10)
    s.sendall(b"POST /v1/tts HTTP/1.1\r\nHost: x\r\nContent-Type: application/json\r\nContent-Length: %d\r\n\r\n" % len(body) + body)
    data = b""
    while True:
        c = s.recv(65536)
        if not c:
            break
        data += c
    s.close()
    head, _, rest = data.partition(b"\r\n\r\n")
    return head.decode("latin-1"), rest


head, body = raw_post("The office lights are on.")
check("a fresh sentence: the bytes on the wire after the headers are exactly the voice, nothing between the pieces",
      body == PCM)
check("  ...no chunk framing is claimed in an HTTP/1.0 answer", "transfer-encoding" not in head.lower())
check("  ...the answer ends by closing, HTTP/1.0's own way to stream", "connection: close" in head.lower())

head2, body2 = raw_post("The office lights are on.")
check("the same sentence again (from Connect's cache): exactly the voice, sent with its length",
      (body2 == PCM, "content-length: %d" % len(PCM) in head2.lower()), (True, True))

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)

"""Test app that reports the state which should, or cannot, differ between VMs
restored from one snapshot. bench_supervisor.py hook-checks compares copies."""
import ctypes
import json
import os
import random
import secrets
import ssl
import sys
import tempfile
import time
import uuid
from http.server import BaseHTTPRequestHandler, HTTPServer

libc = ctypes.CDLL(None)
libc.getauxval.restype = ctypes.c_ulong
AT_RANDOM = 25  # the kernel's random bytes for libc's stack canary
with open("/proc/self/maps") as f:
    exe_base = f.readline().split("-")[0]
STATE = {
    "id": os.environ["INSTANCE_ID"],
    "random": random.getrandbits(64),
    "secrets": secrets.token_hex(8),
    "uuid4": str(uuid.uuid4()),
    "tls": ssl.RAND_bytes(8).hex(),
    "tempname": os.path.basename(tempfile.mktemp()),
    "str_hash": hash("customer"),
    "exe_base": exe_base,
    "libc_base": ctypes.cast(libc.getpid, ctypes.c_void_p).value,
    "canary": ctypes.string_at(libc.getauxval(AT_RANDOM), 8).hex(),
    "tzname": time.tzname[0],
    "tempdir": tempfile.gettempdir(),
    "argv": sys.argv,
    "path0": sys.path[0],
    "main": sys.modules["__main__"].__file__,
    "pid": os.getpid(),
    "sid_ok": os.getsid(0) == os.getpid(),
    "env": sorted(os.environ),
}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = json.dumps({**STATE, "rt": time.time_ns()}).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


HTTPServer(("0.0.0.0", int(os.environ["PORT"])), Handler).serve_forever()

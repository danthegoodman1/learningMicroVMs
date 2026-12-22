"""Starts a Python app before the snapshot and runs its script after the restore.

The supervisor runs this as a PREPARE hook:
    python3 python_hook.py [--import MODULE]... [--prime FILE]... -- python3 app.py [arg]...

Before the snapshot it imports the modules, compiles app.py, and runs each prime
file, which should exercise the code the first request needs. After the restore
it forks, and the child runs app.py as __main__ with START's environment.

Every VM restored from the snapshot begins as a copy of this process, so:

- The app runs in a forked child. Libraries that reseed themselves after a fork,
  such as random, tempfile and OpenSSL, then draw on the kernel's RNG, which the
  supervisor has just reseeded. Code with other per-process state can reset it in
  os.register_at_fork(after_in_child=...).
- PREPARE fails if the imports or prime files leave a thread, a socket or a child
  process behind.
- START fails if it changes a variable that Python or the imported code has
  already read. Give PREPARE the same value.

Memory addresses, stack canaries and str hashes stay the same in every VM
restored from one snapshot.
"""
import importlib
import os
import shutil
import socket
import struct
import sys
import time
import types

# Read by the dynamic linker, libc, OpenSSL or Python as the process starts.
STARTUP_PREFIXES = ("PYTHON", "LD_", "LC_", "MALLOC_", "OPENSSL_")
STARTUP_NAMES = {"LANG", "LANGUAGE", "HOME", "GLIBC_TUNABLES"}
# Read again after the restore; see reset_process_state().
REAPPLIED = {"TZ", "TMPDIR", "TEMP", "TMP"}

hook = socket.socket(fileno=3)


def recv_exact(n):
    buf = b""
    while len(buf) < n:
        chunk = hook.recv(n - len(buf))
        if not chunk:
            sys.exit("python_hook: the supervisor closed the connection")
        buf += chunk
    return buf


def recv_records():
    (n,) = struct.unpack(">I", recv_exact(4))
    return [os.fsdecode(r).partition("=")[::2] for r in recv_exact(n).split(b"\0") if r]


def reply(**records):
    payload = b"".join(os.fsencode(f"{k}={v}") + b"\0" for k, v in records.items())
    hook.sendall(struct.pack(">I", len(payload)) + payload)


def refuse(message):
    reply(status="error", error=message)
    sys.exit(f"python_hook: {message}")


def parse_args(args):
    modules, primes = [], []
    while args and args[0] != "--":
        option = args.pop(0)
        if option not in ("--import", "--prime") or not args:
            refuse(f"bad argument {option}")
        (modules if option == "--import" else primes).append(args.pop(0))
    argv = args[1:]
    if len(argv) < 2 or argv[1].startswith("-"):
        refuse("the command must be: python3 script.py [arg]...")
    if os.path.realpath(shutil.which(argv[0]) or argv[0]) != os.path.realpath(sys.executable):
        refuse(f"{argv[0]} is not the hook's interpreter, {sys.executable}")
    return modules, primes, argv


def leftovers():
    """What the imports and prime files left behind that a copy must not have."""
    deadline = time.monotonic() + 1  # a joined thread takes a moment to exit
    while len(os.listdir("/proc/self/task")) > 1:
        if time.monotonic() > deadline:
            return "a running thread"
        time.sleep(0.001)
    for fd in os.listdir("/proc/self/fd"):
        try:
            if int(fd) != hook.fileno() and os.readlink(f"/proc/self/fd/{fd}").startswith("socket:"):
                return "an open socket"
        except FileNotFoundError:
            pass  # the descriptor listdir itself used
    try:
        os.waitpid(-1, os.WNOHANG)
        return "a child process"
    except ChildProcessError:
        return None


def prepare(modules, primes, script):
    """Returns the script's code and the names of the variables read on the way."""
    read = set()
    getitem = os._Environ.__getitem__

    def recording_getitem(self, key):
        read.add(os.fsdecode(key))
        return getitem(self, key)

    os._Environ.__getitem__ = recording_getitem
    try:
        for name in modules:
            importlib.import_module(name)
        for path in primes:
            with open(path, "rb") as f:
                exec(compile(f.read(), path, "exec"), {"__name__": "__prime__", "__file__": path})
        if "ssl" in sys.modules:
            # Setting up OpenSSL's RNG takes 2 ms. Do it now, so that after the
            # restore reset_process_state() only has to reseed it.
            sys.modules["ssl"].RAND_bytes(1)
    finally:
        os._Environ.__getitem__ = getitem
    with open(script, "rb") as f:
        return compile(f.read(), script, "exec"), read


def changed_too_late(before, env, read):
    names = read | {n for n in {**before, **env} if n in STARTUP_NAMES or n.startswith(STARTUP_PREFIXES)}
    return sorted(n for n in names - REAPPLIED if before.get(n) != env.get(n))


def reset_process_state(env):
    os.environ.clear()
    os.environ.update(env)
    time.tzset()
    if "tempfile" in sys.modules:
        sys.modules["tempfile"].tempdir = None  # look TMPDIR up again
    # The fork already makes OpenSSL reseed. Repeating it here keeps TLS safe
    # even if a build of OpenSSL lacks fork detection.
    if "ssl" in sys.modules:
        sys.modules["ssl"].RAND_add(os.urandom(32), 32)
    if "numpy.random" in sys.modules:
        sys.modules["numpy.random"].seed()  # NumPy ignores forks


modules, primes, argv = parse_args(sys.argv[1:])
with open("/proc/self/environ", "rb") as f:
    before = dict(os.fsdecode(v).split("=", 1) for v in f.read().split(b"\0") if b"=" in v)
# Python itself sets LC_CTYPE when it starts in the C locale (PEP 538).
added = {k: v for k, v in os.environ.items() if k not in before}
sys.path[0] = os.path.dirname(os.path.realpath(argv[1]))
try:
    code, read = prepare(modules, primes, argv[1])
except Exception as e:
    refuse(f"{type(e).__name__}: {e}")
left = leftovers()
if left:
    refuse(f"the imports or prime files left {left} behind")
sys.stdout.flush()
sys.stderr.flush()
reply(status="ok")

# The snapshot happens here. Everything below runs in a restored VM.
while True:
    env = dict(v.split("=", 1) for k, v in recv_records() if k == "env")
    changed = changed_too_late(before, env, read)
    if not changed:
        break
    reply(status="error", error=f"already read before the snapshot, so give PREPARE the same value: {', '.join(changed)}")

pid = os.fork()
if pid:
    reply(status="ok", pid=pid)
    os._exit(0)
hook.close()
os.setsid()
reset_process_state({**added, **env})
sys.argv = argv[1:]
main = types.ModuleType("__main__")
main.__file__ = argv[1]
sys.modules["__main__"] = main
exec(code, main.__dict__)

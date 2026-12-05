"""Bind wildcard_listen_sockets against a port another process holds.

Usage: python sockets.py <path to listen_sockets.py>
"""

import errno
import importlib.util
import select
import socket
import subprocess
import sys
import time

spec = importlib.util.spec_from_file_location("listen_sockets", sys.argv[1])
ls = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ls)

HOLDER = r"""
import socket, sys, time
fam = socket.AF_INET6 if ":" in sys.argv[1] else socket.AF_INET
s = socket.socket(fam, socket.SOCK_STREAM)
if sys.argv[3] == "1":
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
if fam == socket.AF_INET6:
    s.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, int(sys.argv[2]))
s.bind((sys.argv[1], 0))
s.listen()
print(s.getsockname()[1], flush=True)
while True:
    c, _ = s.accept()
    c.close()
"""

print("platform:", sys.platform)
print(
    "getaddrinfo order:",
    [
        socket.AddressFamily(i[0]).name
        for i in socket.getaddrinfo(
            None, 0, socket.AF_UNSPEC, socket.SOCK_STREAM, 0, socket.AI_PASSIVE
        )
    ],
)


def lands(sockets, addr, port):
    """Return which listener gets a client connection to addr:port."""
    fam = socket.AF_INET6 if ":" in addr else socket.AF_INET
    c = socket.socket(fam, socket.SOCK_STREAM)
    c.settimeout(2)
    try:
        c.connect((addr, port))
    except OSError as err:
        return f"refused({errno.errorcode.get(err.errno, err.errno)})"
    ready, _, _ = select.select(sockets, [], [], 0.5)
    c.close()
    if ready:
        conn, _ = ready[0].accept()
        conn.close()
        return "OURS"
    return "HOLDER"


def run(name, holder):
    proc = None
    if holder:
        proc = subprocess.Popen(
            [sys.executable, "-c", HOLDER, *holder],
            stdout=subprocess.PIPE,
            text=True,
        )
        port = int(proc.stdout.readline())
    else:
        probe = socket.socket()
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
        probe.close()
    try:
        sockets = ls.wildcard_listen_sockets("0.0.0.0", port)
    except OSError as err:
        print(f"{name:42} -> STARTUP FAILS: {err!r}")
    else:
        for s in sockets:
            s.listen()
        fams = [socket.AddressFamily(s.family).name for s in sockets]
        where = {a: lands(sockets, a, port) for a in ("127.0.0.1", "::1")}
        print(f"{name:42} -> bound {fams}; 127.0.0.1->{where['127.0.0.1']} ::1->{where['::1']}")
        for s in sockets:
            s.close()
    finally:
        if proc:
            proc.kill()
            proc.wait()
        time.sleep(0.1)


run("no holder", None)
for reuse in ("1", "0"):
    tag = "reuse" if reuse == "1" else "noreuse"
    run(f"holder [::] v6only {tag}", ["::", "1", reuse])
    run(f"holder [::1] v6only {tag}", ["::1", "1", reuse])
    run(f"holder [::] dual-stack {tag}", ["::", "0", reuse])
    run(f"holder 0.0.0.0 {tag}", ["0.0.0.0", "0", reuse])
    run(f"holder 127.0.0.1 {tag}", ["127.0.0.1", "0", reuse])

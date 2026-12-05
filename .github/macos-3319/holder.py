"""Hold a port like another server would: python holder.py <addr> <v6only> <port>."""

import socket
import sys

addr, v6only, port = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
fam = socket.AF_INET6 if ":" in addr else socket.AF_INET
s = socket.socket(fam, socket.SOCK_STREAM)
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
if fam == socket.AF_INET6:
    s.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, v6only)
s.bind((addr, port))
s.listen()
print(f"holding {addr}:{port} v6only={v6only}", flush=True)
while True:
    c, _ = s.accept()
    c.sendall(b"HTTP/1.1 418 holder\r\nContent-Length: 0\r\n\r\n")
    c.close()

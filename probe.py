"""Inside a Home Assistant image: Core's mcp integrations' import, then HA's own installer."""
import asyncio, importlib, importlib.metadata as md, socket, sys

def installed():
    return {d.metadata["Name"].lower().replace("_", "-"): d.version for d in md.distributions()}

import mcp  # noqa: F401  what Core's mcp / mcp_server integrations import at setup
import uvicorn
before = installed()
from homeassistant.requirements import pip_kwargs
from homeassistant.util.package import install_package
ok = install_package(sys.argv[1], **pip_kwargs())
print("install_package:", ok)
importlib.invalidate_caches()
after = installed()
moved = {n: f"{before[n]} -> {after.get(n)}" for n in before if after.get(n) != before[n]}
print(f"image packages moved in place: {len(moved)}")
for n, change in sorted(moved.items()):
    print(f"  {n}: {change}")

async def app(scope, receive, send):
    if scope["type"] == "lifespan":
        while True:
            m = await receive()
            await send({"type": m["type"] + ".complete"})
            if m["type"] == "lifespan.shutdown":
                return
    await send({"type": "http.response.start", "status": 200, "headers": [(b"content-length", b"2")]})
    await send({"type": "http.response.body", "body": b"ok"})

async def serve():
    sock = socket.create_server(("127.0.0.1", 0))
    server = uvicorn.Server(uvicorn.Config(app, lifespan="on", ws="none", log_config=None, access_log=False))
    task = asyncio.create_task(server.serve(sockets=[sock]))
    while not server.started:
        if task.done():
            task.result()
        await asyncio.sleep(0.01)
    r, w = await asyncio.open_connection(*sock.getsockname()[:2])
    w.write(b"GET / HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n")
    try:
        reply = await asyncio.wait_for(r.read(), 10)
    except TimeoutError:
        reply = b""
    server.should_exit = True
    await asyncio.wait_for(task, 10)
    return reply.split(b"\r\n", 1)[0].decode() or "no response (connection closed or hung)"

print("server on the already-imported uvicorn:", asyncio.run(serve()))

"""Fork experiment with two fixed operations against a disposable SSH fixture."""

import asyncio
import json
import re
import secrets
import ssl
from typing import Any

from ha_mcp._vendor import websockets

SSH_FIXTURE = (
    "ssh -T -p 40291 -i /share/issue3291/client -o BatchMode=yes "
    "-o IdentitiesOnly=yes -o StrictHostKeyChecking=yes -o ConnectTimeout=8 "
    "-o UserKnownHostsFile=/share/issue3291/known_hosts pi3291@10.0.2.2 ./update.sh"
)
sessions: dict[str, Any] = {}


async def output(ws: Any, pattern: bytes) -> str:
    data = bytearray()
    async with asyncio.timeout(25):
        while len(data) < 128 * 1024:
            frame = await ws.recv()
            if isinstance(frame, bytes) and frame[:1] == b"0":
                data.extend(frame[1:])
                match = re.search(pattern, data, re.DOTALL)
                if match:
                    return match[0].decode("ascii", errors="replace")
    raise ValueError("Terminal output exceeded the fixture's limit")


async def expire(handle: str) -> None:
    ws = sessions.pop(handle, None)
    if ws is not None:
        await ws.close()


async def exchange(
    url: str, headers: dict[str, str], tls: ssl.SSLContext | None, body: dict[str, Any]
) -> dict[str, Any]:
    if body["issue3291_fixture"] == "open":
        if sessions:
            raise ValueError("The fixture already has an active session")
        ws = await websockets.connect(
            url,
            additional_headers=headers,
            subprotocols=["tty"],
            ssl=tls,
            open_timeout=10,
            close_timeout=2,
            max_size=256 * 1024,
        )
        try:
            if ws.subprotocol != "tty":
                raise ValueError("The SSH app did not negotiate tty")
            await ws.send(
                json.dumps({"AuthToken": body["token"], "columns": 220, "rows": 35})
            )
            await output(ws, rb".")
            # tmux can paint its first screen while the login shell is still starting.
            await ws.send(b"0printf '%s%s\\n' TERMINAL- READY\r")
            await output(ws, rb"TERMINAL-READY")
            await ws.send(b"0" + SSH_FIXTURE.encode("ascii") + b"\r")
            prompt = await output(ws, rb"CONFIRM-[a-f0-9]{16}")
            handle = secrets.token_urlsafe(32)
            sessions[handle] = ws
            asyncio.get_running_loop().call_later(
                60, lambda: asyncio.create_task(expire(handle))
            )
            return {"success": True, "session": handle, "terminal_output": prompt}
        except BaseException:
            await ws.close()
            raise
    if body["issue3291_fixture"] == "confirm" and re.fullmatch(
        r"[a-f0-9]{16}", body["answer"]
    ):
        ws = sessions.pop(body["session"])
        try:
            await ws.send(b"0" + body["answer"].encode("ascii") + b"\r")
            receipt = await output(ws, rb"COMPLETED-[a-f0-9]{24}")
            return {"success": True, "terminal_output": receipt}
        finally:
            await ws.close()
    raise ValueError("Unknown fixture action or malformed challenge response")

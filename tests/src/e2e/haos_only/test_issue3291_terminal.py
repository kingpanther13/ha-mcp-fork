"""Observe the #3291 terminal initialization through MCP and native Core ingress."""

import asyncio
import json
from collections import Counter

import aiohttp
import pytest

from ..utilities.assertions import MCPAssertions

pytestmark = pytest.mark.haos_only
SLUG = "a0d7b954_ssh"


def init_message(token):
    return {"AuthToken": token, "columns": 100, "rows": 30}


async def test_reported_terminal_call(mcp_client, ha_container_with_fresh_config):
    print("ISSUE3291 backend", ha_container_with_fresh_config["backend"])
    async with MCPAssertions(mcp_client) as mcp:
        detail = await mcp.call_tool_success("ha_get_app", {"slug": SLUG})
        app = detail["addon"]
        print("ISSUE3291 app", app["slug"], app["version"], app["state"])
        assert app["state"] == "started"
        for representation in ("reported-string", "structured-object"):
            http = await mcp.call_tool_success(
                "ha_manage_app", {"slug": SLUG, "path": "/token"}
            )
            payload = http["response"]
            if isinstance(payload, str):
                payload = json.loads(payload)
            token = payload["token"]
            print(
                "ISSUE3291 GET /token",
                http["status_code"],
                "nonempty" if token else "empty string",
            )
            body = init_message(token)
            result = await mcp.call_tool_success(
                "ha_manage_app",
                {
                    "slug": SLUG,
                    "path": "/ws",
                    "websocket": True,
                    "body": json.dumps(body, separators=(",", ":"))
                    if representation == "reported-string"
                    else body,
                    "wait_for_close": False,
                    "message_limit": 8,
                    "summarize": False,
                },
            )
            print(
                "ISSUE3291 MCP",
                representation,
                {
                    key: result.get(key)
                    for key in (
                        "success",
                        "message_count",
                        "closed_by",
                        "duration_seconds",
                    )
                },
                "returned",
                len(result["messages"]),
            )
            assert result["message_count"] == len(result["messages"])


async def test_same_app_native_frame_types(ha_container_with_fresh_config):
    info = ha_container_with_fresh_config
    origin = info["base_url"].rstrip("/")
    async with aiohttp.ClientSession() as session:
        async with session.ws_connect(origin + "/api/websocket") as ha:
            assert (await ha.receive_json())["type"] == "auth_required"
            await ha.send_json({"type": "auth", "access_token": info["token"]})
            auth = await ha.receive_json()
            assert auth["type"] == "auth_ok"
            print("ISSUE3291 Core", auth["ha_version"])

            async def query(number, command, **arguments):
                await ha.send_json({"id": number, "type": command, **arguments})
                reply = await ha.receive_json()
                assert reply["success"], reply.get("error", {}).get("code")
                return reply["result"]

            entries = await query(1, "config_entries/get", domain="ha_mcp_tools")
            print(
                "ISSUE3291 component entries",
                [(e["title"], e["state"]) for e in entries],
            )
            for index, part in enumerate(("supervisor", "os"), start=2):
                versions = await query(
                    index,
                    "supervisor/api",
                    endpoint=f"/{part}/info",
                    method="get",
                    data={},
                )
                print("ISSUE3291", part, versions["version"])
            app = await query(
                4,
                "supervisor/api",
                endpoint=f"/addons/{SLUG}/info",
                method="get",
                data={},
            )
            ingress = await query(5, "supervisor/ingress/session", slug=SLUG)
        base = origin + app["ingress_entry"].rstrip("/")
        session.cookie_jar.update_cookies({"ingress_session": ingress["session"]})
        async with session.get(base + "/token") as response:
            response.raise_for_status()
            token = (await response.json(content_type=None))["token"]
        initial = json.dumps(init_message(token), separators=(",", ":"))
        for protocols, binary in (([], False), (["tty"], False), (["tty"], True)):
            counts = Counter()
            async with session.ws_connect(base + "/ws", protocols=protocols) as ws:
                if binary:
                    await ws.send_bytes(initial.encode())
                else:
                    await ws.send_str(initial)
                try:
                    async with asyncio.timeout(5):
                        while sum(counts.values()) < 8:
                            frame = await ws.receive()
                            if frame.type is aiohttp.WSMsgType.BINARY:
                                kind = {
                                    b"0": "output",
                                    b"1": "title",
                                    b"2": "preferences",
                                }.get(frame.data[:1], "other")
                                counts["binary_" + kind] += 1
                                if kind == "output":
                                    break
                            elif frame.type is aiohttp.WSMsgType.TEXT:
                                counts["text"] += 1
                            else:
                                counts[frame.type.name] += 1
                                break
                except TimeoutError:
                    pass
                print(
                    "ISSUE3291 native",
                    "offered",
                    protocols,
                    "negotiated",
                    ws.protocol,
                    "binary_init",
                    binary,
                    "frames",
                    dict(counts),
                )

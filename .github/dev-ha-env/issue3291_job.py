"""Verify the stock WebSocket path and a two-call terminal exchange over real MCP."""

import asyncio
import json
import os
from pathlib import Path

from ha_mcp._vendor.fastmcp import Client

SLUG = "a0d7b954_ssh"


async def call(client, tool, **args):
    result = await client.call_tool_mcp(tool, args)
    data = result.structured_content or json.loads(result.content[0].text)
    if result.is_error or data.get("success") is False:
        error = data.get("error") or {}
        if isinstance(error, str):
            raise RuntimeError(f"{tool}: {error[:240]}")
        raise RuntimeError(
            f"{tool}: {error.get('code')} {str(error.get('message'))[:240]}"
        )
    return data


async def main():
    urls = json.loads(await asyncio.to_thread(Path("../../targets.json").read_text))
    receipt = Path("/home/pi3291/completed")
    wanted = (Path(os.environ["RUNNER_TEMP"]) / "issue3291-ssh/expected").read_text()
    assert await asyncio.to_thread(receipt.read_text) == ""
    async with Client(urls["mcp"] + urls["mcp_path"], timeout=180) as client:
        server = await call(client, "ha_dev_manage_server", action="info")
        sup = await call(
            client,
            "ha_manage_updates",
            action="get",
            entity_ids=["update.home_assistant_supervisor_update"],
        )
        print(
            "ISSUE3291 environment",
            server["data"]["deployment_mode"],
            server["data"]["ha_version"],
            sup["installed_version"],
            flush=True,
        )
        assert (server["data"]["ha_version"], sup["installed_version"]) == (
            "2026.12.0",
            "2026.11.0",
        )

        async def app():
            return (await call(client, "ha_get_app", slug=SLUG))["addon"]

        async def manage(**args):
            return await call(client, "ha_manage_app", slug=SLUG, **args)

        original = await app()
        old = original["options"]["init_commands"]
        assert old == [], "Expected a disposable clean startup configuration"
        print(
            "ISSUE3291 app",
            original["name"],
            original["version"],
            original["state"],
            flush=True,
        )
        token = (await manage(path="/token"))["response"]
        if isinstance(token, str):
            token = json.loads(token)
        token = token["token"]

        async def terminal(body):
            return await manage(
                path="/ws",
                websocket=True,
                body=body,
                wait_for_close=False,
                summarize=False,
                message_limit=8,
            )

        stock = await terminal({"AuthToken": token, "columns": 100, "rows": 30})
        print(
            "ISSUE3291 master transport",
            stock["message_count"],
            stock["closed_by"],
            flush=True,
        )
        assert stock["messages"] == [] and stock["closed_by"] == "silence"
        opened = await terminal({"issue3291_fixture": "open", "token": token})
        marker, answer = opened["terminal_output"].split("-")
        challenge = (
            (Path(os.environ["RUNNER_TEMP"]) / "issue3291-ssh/challenge")
            .read_text()
            .strip()
        )
        assert marker == "CONFIRM" and answer == challenge
        assert await asyncio.to_thread(receipt.read_text) == ""
        print(
            "ISSUE3291 first MCP call returned the remote host's live challenge; job pending",
            flush=True,
        )
        completed = await terminal(
            {
                "issue3291_fixture": "confirm",
                "session": opened["session"],
                "answer": answer,
            }
        )
        assert completed["terminal_output"] == "COMPLETED-" + wanted.strip()
        assert await asyncio.to_thread(receipt.read_text) == wanted
        print(
            "ISSUE3291 second MCP call answered on the same terminal and returned the remote script's unique stdout",
            flush=True,
        )
        assert (await app())["options"]["init_commands"] == old
        print(
            "ISSUE3291 remote host independently recorded one execution; startup settings untouched",
            flush=True,
        )


asyncio.run(main())

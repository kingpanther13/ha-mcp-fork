"""Verify the one-shot maintenance job on a second, authenticated SSH endpoint."""

import asyncio
import json
import os
from pathlib import Path

from ha_mcp._vendor.fastmcp import Client

SLUG = "a0d7b954_ssh"
JOB = (
    "ssh -T -p 40291 -i /share/issue3291/client -o BatchMode=yes "
    "-o IdentitiesOnly=yes -o StrictHostKeyChecking=yes -o ConnectTimeout=8 "
    "-o UserKnownHostsFile=/share/issue3291/known_hosts pi3291@10.0.2.2 ./update.sh "
    "|| echo ISSUE3291_TEST_SSH_FAILED"
)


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
    urls = json.loads(Path("../../targets.json").read_text())
    receipt = Path("/home/pi3291/completed")
    wanted = (Path(os.environ["RUNNER_TEMP"]) / "issue3291-ssh/expected").read_text()
    assert receipt.read_text() == ""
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
        try:
            await manage(options={"init_commands": old + [JOB]})
            saved = (await app())["options"]["init_commands"]
            assert saved == old + [JOB]
            print("ISSUE3291 ha_manage_app partial option saved", flush=True)
            await manage(action="restart")
            for _ in range(50):
                if receipt.read_text():
                    break
                await asyncio.sleep(1)
            assert receipt.read_text() == wanted, (
                "Remote script did not record exactly one execution"
            )
            print(
                "ISSUE3291 remote SSH target recorded its own unique job receipt exactly once",
                flush=True,
            )
        finally:
            await manage(options={"init_commands": old})
            assert (await app())["options"]["init_commands"] == old
            await manage(action="restart")
            for _ in range(45):
                try:
                    token = await manage(path="/token")
                    if token.get("status_code") == 200:
                        break
                except RuntimeError:
                    pass
                await asyncio.sleep(1)
            else:
                raise RuntimeError(
                    "Terminal did not become ready after restoring its settings"
                )
            print(
                "ISSUE3291 restored startup options and verified terminal HTTP 200 after restart",
                flush=True,
            )
        assert receipt.read_text() == wanted
        print("ISSUE3291 second restart did not rerun the script", flush=True)


asyncio.run(main())

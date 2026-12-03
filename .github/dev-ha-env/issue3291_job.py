"""Verify the stock WebSocket path and a two-call terminal exchange over real MCP."""

import asyncio
import base64
import json
import os
import sys
from pathlib import Path

SLUG = "a0d7b954_ssh"


SSH_JOB = (
    "ssh -T -p 40291 -i /share/issue3291/client -o BatchMode=yes "
    "-o IdentitiesOnly=yes -o StrictHostKeyChecking=yes -o ConnectTimeout=8 "
    "-o UserKnownHostsFile=/share/issue3291/known_hosts pi3291@10.0.2.2 ./update.sh"
)


def exchange(token, text=None):
    options = {"subprotocol": "tty"}
    if text is not None:
        options["next_text"] = "0" + text + "\r"
    return {
        "slug": SLUG,
        "path": "/ws",
        "websocket": options,
        "body": {"AuthToken": token, "columns": 220, "rows": 40},
        "wait_for_close": False,
        "summarize": False,
    }


def write_fixture_policy(directory):
    challenge = (directory / "challenge").read_text().strip()
    rules = [
        {"tool_name": name}
        for name in ("ha_dev_manage_server", "ha_manage_updates", "ha_get_app")
    ]
    rules.append(
        {
            "tool_name": "ha_manage_app",
            "when": [{"path": "args.path", "op": "eq", "value": "/token"}],
        }
    )
    rules.append(
        {
            "tool_name": "ha_manage_app",
            "when": [{"path": "args", "op": "eq", "value": exchange("")}],
        }
    )
    rules.extend(
        {
            "tool_name": "ha_manage_app",
            "when": [{"path": "args", "op": "eq", "value": exchange("", text)}],
        }
        for text in (SSH_JOB, challenge)
    )
    (directory / "tool_policy.json").write_text(
        json.dumps(
            {
                "schema_version": 2,
                "rule_effect": "allow",
                "rules": rules,
                "wait_seconds": 5,
            }
        )
    )


def decode_output(result):
    assert result["success"]
    frames = [
        base64.b64decode(msg["base64"], validate=True)
        for msg in result["messages"]
        if isinstance(msg, dict) and "base64" in msg
    ]
    return b"".join(data[1:] for data in frames if data[:1] == b"0")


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
    from ha_mcp._vendor.fastmcp import Client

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

        async def terminal(text=None):
            response = await call(client, "ha_manage_app", **exchange(token, text))
            if text is not None:
                assert response["next_text_sent"] is True
            return decode_output(response)

        try:
            await terminal("fixture-unapproved")
        except RuntimeError as exc:
            assert "APPROVAL" in str(exc), str(exc)
        else:
            raise AssertionError("An unapproved input was accepted")
        assert await asyncio.to_thread(receipt.read_text) == ""
        print("ISSUE3291 unapproved input was held before transport", flush=True)
        assert await terminal(), "Missing native terminal output"
        print(
            "ISSUE3291 app negotiated tty and returned binary terminal output",
            flush=True,
        )
        challenge = (
            (Path(os.environ["RUNNER_TEMP"]) / "issue3291-ssh/challenge")
            .read_text()
            .strip()
        )
        marker = ("CONFIRM-" + challenge).encode()

        async def wait_for_screen(expected, screen):
            for _ in range(3):
                if expected in screen:
                    return screen
                screen = await terminal()
            raise AssertionError(
                f"Expected remote marker missing from terminal screen; tail={screen[-700:]!r}"
            )

        screen = await wait_for_screen(marker, await terminal(SSH_JOB))
        answer = screen.split(b"CONFIRM-")[-1][:16].decode()
        assert answer == challenge
        assert await asyncio.to_thread(receipt.read_text) == ""
        print(
            "ISSUE3291 first write returned the remote challenge; job pending",
            flush=True,
        )
        assert marker in await terminal(), (
            "tmux did not retain the remote prompt across connections"
        )
        print(
            "ISSUE3291 fresh MCP read saw the same outstanding prompt after disconnect",
            flush=True,
        )
        await wait_for_screen(
            ("COMPLETED-" + wanted.strip()).encode(), await terminal(answer)
        )
        assert await asyncio.to_thread(receipt.read_text) == wanted
        print(
            "ISSUE3291 second write returned unique remote stdout; target recorded exactly one execution",
            flush=True,
        )


if __name__ == "__main__":
    if len(sys.argv) == 2:
        write_fixture_policy(Path(sys.argv[1]))
    else:
        asyncio.run(main())

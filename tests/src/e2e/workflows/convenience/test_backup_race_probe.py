"""Gate-only probe: which files vanish while Core archives /config, and does
the backup tests' helper recover? Not part of the PR."""

import asyncio
import json
import time

from ...utilities.assertions import safe_call_tool
from .test_backup import _create_snapshot

URL = "e2e-race-probe"
RUNS = 6


async def _write(mcp_client, i: int) -> None:
    cards = [{"type": "markdown", "content": f"{i} " + "x" * 4000}]
    await safe_call_tool(
        mcp_client,
        "ha_config_set_dashboard",
        {"url_path": URL, "config": {"views": [{"title": f"v{i}", "cards": cards}]}},
    )


async def _churn(mcp_client, stop: asyncio.Event, limit: int) -> None:
    for i in range(limit):
        if stop.is_set():
            return
        await _write(mcp_client, i)


async def _vanished_since(mcp_client, since: float) -> list[str]:
    logs = await safe_call_tool(
        mcp_client, "ha_get_logs", {"source": "system", "search": "to tarfile"}
    )
    return [
        json.dumps(entry.get("message"))[:160]
        for entry in logs.get("entries", [])
        if entry.get("timestamp", 0) >= since - 5
    ]


async def test_probe_backup_against_storage_writes(mcp_client):
    await safe_call_tool(
        mcp_client,
        "ha_config_set_dashboard",
        {"url_path": URL, "title": "Race", "config": {"views": []}},
    )
    try:
        failed = ha_mcp_files = 0
        for n in range(RUNS):
            stop = asyncio.Event()
            churn = asyncio.create_task(_churn(mcp_client, stop, 10_000))
            started = time.time()
            first = await safe_call_tool(
                mcp_client,
                "ha_manage_backup",
                {"scope": "snapshot", "action": "create", "name": f"probe_raw_{n}"},
            )
            stop.set()
            await churn
            if not first.get("success"):
                failed += 1
                vanished = await _vanished_since(mcp_client, started)
                ha_mcp_files += any(".ha_mcp" in v for v in vanished)
                print(f"PROBE raw failure {n}: {vanished}")
        print(f"PROBE raw: {failed}/{RUNS} failed under continuous writes, {ha_mcp_files} on an ha-mcp file")

        helped = 0
        for n in range(RUNS):
            stop = asyncio.Event()
            churn = asyncio.create_task(_churn(mcp_client, stop, 15))
            result = await _create_snapshot(
                mcp_client,
                {"scope": "snapshot", "action": "create", "name": f"probe_helper_{n}"},
            )
            stop.set()
            await churn
            helped += bool(result.get("success"))
        print(f"PROBE helper: {helped}/{RUNS} succeeded with a burst of writes")
        assert helped == RUNS
        assert ha_mcp_files == 0
    finally:
        await safe_call_tool(mcp_client, "ha_config_delete_dashboard", {"url_path": URL})

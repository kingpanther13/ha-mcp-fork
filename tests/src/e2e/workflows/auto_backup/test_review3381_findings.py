"""Throwaway reproductions of the CodeRabbit findings on PR #3381 (review only).

Each test drives the server through MCP against a real Home Assistant and its
Forecast.Solar integration, prints every raw reply, and asserts the behaviour
a user would expect. A failing test is a reproduced finding.
"""

from __future__ import annotations

import asyncio
import json
import uuid
from collections.abc import AsyncIterator
from typing import Any

import httpx
import pytest

from ha_mcp._vendor.fastmcp import Client

from ...utilities.assertions import MCPAssertions, safe_call_tool
from ...utilities.forecast_solar import create_forecast_solar_entry
from .test_helper_type_backups import _subentry_backup

pytestmark = [pytest.mark.component_topology, pytest.mark.helper, pytest.mark.cleanup]

_DOMAIN = "helper_config_subentry"
_UI = "/api/ha_mcp_tools/ui"


def _show(label: str, value: Any) -> None:
    text = json.dumps(value, default=repr, ensure_ascii=False)
    print(f"REVIEW3381 {label}: {text}")


@pytest.fixture
async def solar_entry(mcp_client: Client, ha_client: Any) -> AsyncIterator[str]:
    """A Forecast.Solar entry with one plane and an API key, which is what
    lets the integration take more than one plane."""
    done = await create_forecast_solar_entry(ha_client)
    assert done.get("type") == "create_entry", done
    entry_id = done["result"]["entry_id"]
    try:
        form = await ha_client.start_options_flow(entry_id)
        saved = await ha_client.submit_options_flow_step(
            form["flow_id"], {"api_key": uuid.uuid4().hex.upper()[:16]}
        )
        assert saved.get("type") == "create_entry", saved
        yield entry_id
    finally:
        await safe_call_tool(
            mcp_client,
            "ha_remove_helpers_integrations",
            {"target": entry_id, "confirm": True},
        )


async def _planes(mcp: MCPAssertions, entry_id: str) -> list[dict[str, Any]]:
    listed = await mcp.call_tool_success(
        "ha_get_integration", {"entry_id": entry_id, "include_subentries": True}
    )
    return [
        {key: sub.get(key) for key in ("subentry_id", "title", "data", "unique_id")}
        for sub in listed["subentries"]
    ]


async def _add_plane(mcp: MCPAssertions, entry_id: str, **values: int) -> None:
    plane = {
        "helper_type": "config_subentry",
        "entry_id": entry_id,
        "subentry_type": "plane",
    }
    form = await mcp.call_tool_success("ha_config_set_helper", {**plane, "config": {}})
    created = await mcp.call_tool_success(
        "ha_config_set_helper",
        {**plane, "flow_id": form["flow_id"], "config": values},
    )
    assert created.get("operation") == "created", created


async def _remove_plane(
    mcp: MCPAssertions, mcp_client: Client, entry_id: str, subentry_id: str
) -> str:
    """Remove the plane through the tool; return the backup the removal took."""
    await mcp.call_tool_success(
        "ha_remove_helpers_integrations",
        {
            "target": entry_id,
            "helper_type": "config_subentry",
            "subentry_id": subentry_id,
            "confirm": True,
        },
    )
    name = await _subentry_backup(mcp_client, entry_id, subentry_id)
    assert name is not None, "this lane has no component surface for subentry data"
    return name


async def _restore(mcp_client: Client, backup_name: str) -> dict[str, Any]:
    return await safe_call_tool(
        mcp_client,
        "ha_manage_backup",
        {"scope": "edits", "action": "restore", "backup_name": backup_name},
    )


async def test_review3381_a_two_restores_at_once(
    mcp_client: Client, solar_entry: str
) -> None:
    """Thread backup_subentries.py:237: the duplicate check runs before the
    create lock, so two restores of one snapshot at once may both create."""
    entry_id = solar_entry
    async with MCPAssertions(mcp_client) as mcp:
        (plane,) = await _planes(mcp, entry_id)
        backup = await _remove_plane(mcp, mcp_client, entry_id, plane["subentry_id"])
        _show("A planes before the restores", await _planes(mcp, entry_id))

        replies = await asyncio.gather(
            _restore(mcp_client, backup),
            _restore(mcp_client, backup),
            return_exceptions=True,
        )
        for number, reply in enumerate(replies, 1):
            _show(f"A restore call {number}", reply)
        after = await _planes(mcp, entry_id)
        _show("A planes after the restores", after)

        assert len(after) == 1, (
            f"two restores at once left {len(after)} planes: {after}"
        )


async def test_review3381_b_retry_after_a_title_mismatch(
    mcp_client: Client, solar_entry: str
) -> None:
    """Thread backup_subentries.py:234: a recreation whose title could not be
    carried back is not recognised on a retry, which creates another copy."""
    entry_id = solar_entry
    async with MCPAssertions(mcp_client) as mcp:
        (plane,) = await _planes(mcp, entry_id)
        subentry_id = plane["subentry_id"]
        renamed = await mcp.call_tool_success(
            "ha_config_set_helper",
            {
                "helper_type": "config_subentry",
                "entry_id": entry_id,
                "subentry_id": subentry_id,
                "name": "South roof",
            },
        )
        _show("B rename reply", renamed)
        _show("B planes after the rename", await _planes(mcp, entry_id))

        await _remove_plane(mcp, mcp_client, entry_id, subentry_id)
        listed = await mcp.call_tool_success(
            "ha_manage_backup",
            {
                "scope": "edits",
                "action": "list",
                "domain": _DOMAIN,
                "entity_id": f"{entry_id}/{subentry_id}",
            },
        )
        rows = listed.get("backups") or listed.get("data", {}).get("backups", [])
        names = [row["name"] for row in rows if row.get("domain") == _DOMAIN]
        _show("B backups of the plane", names)
        backup = None
        for name in names:
            view = await mcp.call_tool_success(
                "ha_manage_backup",
                {"scope": "edits", "action": "view", "backup_name": name},
            )
            _show(f"B backup {name}", view)
            if "South roof" in json.dumps(view, ensure_ascii=False):
                backup = name
        assert backup is not None, "no backup holds the renamed plane"

        first = await _restore(mcp_client, backup)
        _show("B first restore", first)
        _show("B planes after the first restore", await _planes(mcp, entry_id))
        second = await _restore(mcp_client, backup)
        _show("B second restore", second)
        after = await _planes(mcp, entry_id)
        _show("B planes after the second restore", after)

        assert len(after) == 1, (
            f"restoring one deleted plane twice left {len(after)} planes: {after}"
        )


async def test_review3381_c_an_identical_sibling_blocks_the_restore(
    mcp_client: Client, solar_entry: str
) -> None:
    """Thread backup_subentries.py:245: a surviving subentry with the same
    type, title and data is taken for an earlier recreation."""
    entry_id = solar_entry
    twin = {"declination": 35, "azimuth": 190, "modules_power": 1500}
    async with MCPAssertions(mcp_client) as mcp:
        await _add_plane(mcp, entry_id, **twin)
        await _add_plane(mcp, entry_id, **twin)
        planes = await _planes(mcp, entry_id)
        _show("C planes with the twins", planes)
        twins = [p for p in planes if str(p["title"]).endswith("1500W")]
        assert len(twins) == 2, f"Core did not keep two identical planes: {planes}"

        backup = await _remove_plane(mcp, mcp_client, entry_id, twins[1]["subentry_id"])
        _show("C planes after removing one twin", await _planes(mcp, entry_id))
        restored = await _restore(mcp_client, backup)
        _show("C restore", restored)
        after = await _planes(mcp, entry_id)
        _show("C planes after the restore", after)

        assert len(after) == 3, (
            f"the deleted twin was not created again ({len(after)} planes): "
            f"{after}; the restore answered {restored}"
        )


async def test_review3381_d_settings_restore_names_the_new_subentry(
    mcp_client: Client, ha_client: Any, solar_entry: str
) -> None:
    """Outside-diff finding: the Settings page reads ``data.restore_mode`` of
    its restore reply to decide whether to show the recreated id."""
    entry_id = solar_entry
    async with MCPAssertions(mcp_client) as mcp:
        (plane,) = await _planes(mcp, entry_id)
        backup = await _remove_plane(mcp, mcp_client, entry_id, plane["subentry_id"])

        body: dict[str, Any] | None = None
        async with httpx.AsyncClient(base_url=ha_client.base_url, timeout=180) as http:
            session = await http.post(
                f"{_UI}/session",
                headers={"Authorization": f"Bearer {ha_client.token}"},
            )
            cookies = "; ".join(f"{k}={v}" for k, v in session.cookies.items())
            _show(
                "D session",
                {"status": session.status_code, "cookie_names": list(session.cookies)},
            )
            reply = await http.post(
                f"{_UI}/app/api/settings/backups/{backup}/restore",
                headers={"Cookie": cookies},
            )
            _show("D settings restore status", reply.status_code)
            _show("D settings restore body", reply.text[:4000])
            if reply.status_code == 200:
                body = reply.json()
        if body is None:
            # The Settings route did not answer here: the tool returns the same
            # manager result under the same ``data`` key.
            body = await _restore(mcp_client, backup)
            _show("D restore through the tool instead", body)
        _show("D planes after the restore", await _planes(mcp, entry_id))

        data = body.get("data") or {}
        assert data.get("restore_mode") == "recreated", (
            "Settings shows the recreated id only when data.restore_mode is "
            f"'recreated'; data has keys {sorted(data)} and result "
            f"{data.get('result')}"
        )

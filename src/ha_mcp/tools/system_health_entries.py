"""The config flow and config entry sections of ``ha_get_system_health``.

``config_flows`` is the list of flows no user started (discovered devices,
re-authentication requests). ``config_entry_health`` lists the entries the
integration's health dialog would flag: a failed setup, enabled entities that
are unavailable, or a re-authentication request. Repairs issues and setup
times have their own sections.
"""

from __future__ import annotations

import logging
from collections import defaultdict
from typing import Any

from .config_flows_in_progress import (
    FLOWS_UNREAD_WARNING,
    flows_of_entry,
    read_flows_in_progress,
)
from .integration_entry_extras import unavailable_entities

logger = logging.getLogger(__name__)

# The entry states the health dialog shows as a warning or an error.
_FAILED_STATES = {"setup_retry", "setup_error", "migration_error", "failed_unload"}
UNAVAILABLE_SHOWN = 20


async def add_config_flows(client: Any, result: dict[str, Any]) -> None:
    flows = await read_flows_in_progress(client)
    result["config_flows"] = (
        {"error": FLOWS_UNREAD_WARNING}
        if flows is None
        else {"flows": flows, "count": len(flows)}
    )


async def _ws_list(client: Any, command: str) -> list[dict[str, Any]]:
    result = await client.send_websocket_message({"type": command})
    if not result.get("success") or not isinstance(result.get("result"), list):
        raise ValueError(f"{command} failed: {result.get('error')}")
    return list(result["result"])


def _entry_report(
    entry: dict[str, Any],
    rows: list[dict[str, Any]],
    states: dict[str, dict[str, Any]],
    flows: list[dict[str, Any]],
) -> dict[str, Any] | None:
    disabled = entry.get("disabled_by")
    state = entry.get("state")
    unavailable = [] if disabled else unavailable_entities(rows, states)
    entry_flows = flows_of_entry(flows, entry["entry_id"])
    # A disabled entry is fine unless it failed to unload.
    failed = state in _FAILED_STATES and (not disabled or state == "failed_unload")
    if not (failed or unavailable or entry_flows):
        return None
    return {
        "entry_id": entry["entry_id"],
        "domain": entry.get("domain"),
        "title": entry.get("title"),
        "state": state,
        "disabled_by": disabled,
        "unavailable_count": len(unavailable),
        "unavailable_entities": unavailable[:UNAVAILABLE_SHOWN],
        "flows_in_progress": entry_flows,
    }


async def add_config_entry_health(
    client: Any,
    result: dict[str, Any],
    snapshot: tuple[list[Any], list[Any], list[Any]] | None,
) -> None:
    """``result["config_entry_health"]``: the entries that need attention.
    ``snapshot`` is the component's config entries, entity registry and
    states, read here when ``None``."""
    try:
        if snapshot is None:
            snapshot = (
                await _ws_list(client, "config_entries/get"),
                await _ws_list(client, "config/entity_registry/list"),
                await client.get_states(),
            )
    except Exception as exc:
        logger.warning("config_entry_health inputs unreadable", exc_info=True)
        result["config_entry_health"] = {"error": str(exc)}
        return
    entries, registry, states = snapshot
    flows = await read_flows_in_progress(client)
    if flows is None:
        result.setdefault("warnings", []).append(FLOWS_UNREAD_WARNING)
    by_entry: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in registry:
        by_entry[row.get("config_entry_id") or ""].append(row)
    by_id = {state["entity_id"]: state for state in states}
    reports = [
        report
        for entry in entries
        if (
            report := _entry_report(
                entry, by_entry[entry["entry_id"]], by_id, flows or []
            )
        )
    ]
    result["config_entry_health"] = {"entries": reports, "count": len(reports)}

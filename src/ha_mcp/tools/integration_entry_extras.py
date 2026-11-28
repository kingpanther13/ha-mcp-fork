"""What ``ha_get_integration(entry_id=...)`` adds to the entry row.

Every read carries the flows Home Assistant has in progress for the entry (a
reauth flow), the integration's manifest (``manifest/get``) and the number of
devices and entities Core relates to the entry (``search/related``). On request
it also lists them, with each entity's state and the enabled ones that are
unavailable, and describes the entry's reconfigure form.
"""

from __future__ import annotations

import asyncio
import logging
from typing import Any

from .config_entry_flow_errors import FlowRef
from .config_flows_in_progress import (
    FLOWS_UNREAD_WARNING,
    flows_of_entry,
    read_flows_in_progress,
)
from .config_helpers.describe import describe_step
from .config_helpers.registry import _get_entities_for_config_entry

logger = logging.getLogger(__name__)


async def _ws_result(client: Any, message: dict[str, Any], warnings: list[str]) -> Any:
    """One WebSocket read; its failure becomes a warning naming the command,
    except a command Core does not serve (no ``search`` integration loaded),
    whose fields are left out."""
    try:
        result = await client.send_websocket_message(message)
    except Exception as exc:
        logger.warning("%s failed", message["type"], exc_info=True)
        warnings.append(f"{message['type']} failed: {exc}")
        return None
    if result.get("error_code") == "unknown_command":
        return None
    if not result.get("success"):
        warnings.append(f"{message['type']} failed: {result.get('error')}")
        return None
    return result.get("result")


def unavailable_entities(
    rows: list[dict[str, Any]], states: dict[str, dict[str, Any]]
) -> list[str]:
    """The enabled entities without a state or whose state is ``unavailable``,
    as the integration's health dialog counts them."""
    return [
        row["entity_id"]
        for row in rows
        if not row.get("disabled_by")
        and states.get(row["entity_id"], {}).get("state", "unavailable")
        == "unavailable"
    ]


async def _entity_listing(
    client: Any, entry_id: str, warnings: list[str]
) -> dict[str, Any]:
    rows = await _get_entities_for_config_entry(client, entry_id, warnings)
    states = {s["entity_id"]: s for s in await client.get_states()}
    return {
        "entities": [
            {
                "entity_id": row["entity_id"],
                "name": row.get("name") or row.get("original_name"),
                "device_id": row.get("device_id"),
                "disabled_by": row.get("disabled_by"),
                "state": states.get(row["entity_id"], {}).get("state"),
            }
            for row in rows
        ],
        "unavailable_entities": unavailable_entities(rows, states),
    }


async def _reconfigure_schema(
    client: Any, entry: dict[str, Any], entry_id: str
) -> dict[str, Any]:
    """Open the entry's reconfigure flow, describe its first step, abort it."""
    domain = entry.get("domain")
    step = await client.start_reconfigure_flow(domain, entry_id)
    return await describe_step(
        client,
        step,
        flow=FlowRef(domain, "config", entry_id),
        menu_choice=None,
        submit=client.submit_config_flow_step,
        abort=client.abort_config_flow,
        menu_note="Answer it with ha_set_integration(entry_id=..., reconfigure=True).",
    )


async def attach_entry_extras(
    client: Any,
    resp: dict[str, Any],
    entry_id: str,
    *,
    include_entities: bool,
    include_reconfigure_schema: bool,
) -> None:
    entry = resp.get("entry") or {}
    domain = entry.get("domain")
    warnings: list[str] = []
    flows, manifest, related = await asyncio.gather(
        read_flows_in_progress(client),
        _ws_result(client, {"type": "manifest/get", "integration": domain}, warnings),
        _ws_result(
            client,
            {
                "type": "search/related",
                "item_type": "config_entry",
                "item_id": entry_id,
            },
            warnings,
        ),
    )
    if flows is None:
        warnings.append(FLOWS_UNREAD_WARNING)
    else:
        resp["flows_in_progress"] = flows_of_entry(flows, entry_id)
    if manifest is not None:
        resp["manifest"] = manifest
    if related is not None:
        devices = related.get("device") or []
        resp["device_count"] = len(devices)
        resp["entity_count"] = len(related.get("entity") or [])
        if include_entities:
            resp["devices"] = devices
    if include_entities:
        resp.update(await _entity_listing(client, entry_id, warnings))
    if include_reconfigure_schema:
        if entry.get("supports_reconfigure"):
            schema = await _reconfigure_schema(client, entry, entry_id)
            warnings.extend(schema.pop("warnings", None) or [])
            resp["reconfigure_schema"] = schema
        else:
            warnings.append(
                f"include_reconfigure_schema ignored: {entry_id} has no "
                "reconfigure flow (supports_reconfigure is false)"
            )
    if warnings:
        resp.setdefault("warnings", []).extend(warnings)

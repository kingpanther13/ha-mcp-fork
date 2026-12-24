"""What Home Assistant's own pages say in a situation a tool reports."""

from __future__ import annotations

from typing import Any

from ha_mcp._vendor.fastmcp.exceptions import ToolError

from ..client.rest_client import HomeAssistantError
from ..errors import ErrorCode, create_error_response
from .component_api import ask_component

_EDITOR = "ui.panel.config.automation.editor."


async def frontend_text(client: Any, key: str, **values: str) -> str:
    """The installed frontend's text for ``key``, which the component reads.
    Without it, the key's name and the values: a text never fails a call."""
    try:
        reply = await ask_component(client, "frontend_text", key=key, values=values)
    except ToolError, HomeAssistantError:
        reply = None
    text = reply.get("text") if reply else None
    return str(text) if text else ": ".join((key.rpartition(".")[2], *values.values()))


async def entity_unavailable_error(
    client: Any, entity_id: str, suggestion: str
) -> dict[str, Any]:
    """The refusal of a service call on an unavailable entity, to raise or to list
    for one of several: Core's service skips it and still answers success."""
    error = create_error_response(
        ErrorCode.ENTITY_UNAVAILABLE,
        await frontend_text(
            client, "ui.panel.lovelace.warning.entity_unavailable", entity=entity_id
        ),
        context={"entity_id": entity_id},
        suggestions=[suggestion],
    )
    return error


async def note_not_set_up(client: Any, result: dict[str, Any], domain: str) -> None:
    """Warn, as the editor does, that a saved config got no entity, so nothing
    asked for beyond saving was done."""
    key = f"{_EDITOR}new_automation_setup_failed_text"
    text = await frontend_text(client, key, type=domain, types=f"{domain}s")
    warnings = result.setdefault("warnings", [])
    if text not in warnings:
        warnings.append(text)

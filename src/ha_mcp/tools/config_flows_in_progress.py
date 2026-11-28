"""Config flows Home Assistant has in progress that no user started.

Discovered devices (zeroconf, Bluetooth, Supervisor and others) and
re-authentication requests wait here until someone answers or ignores them, as
the Integrations page lists them. Core's ``config_entries/flow/progress`` only
reads its flow manager: no flow is opened and no integration code runs.
"""

from __future__ import annotations

import logging
from typing import Any

from ..errors import ErrorCode, create_error_response
from .config_entry_flow import refuse_component_entry
from .flow_translations import flow_text, strings_in_language
from .helpers import raise_core_refusal, raise_tool_error

logger = logging.getLogger(__name__)

FLOWS_UNREAD_WARNING = (
    "flows_in_progress unavailable: Home Assistant did not answer "
    "config_entries/flow/progress"
)


async def read_flows_in_progress(client: Any) -> list[dict[str, Any]] | None:
    """Core's ``config_entries/flow/progress`` rows; ``None`` when unreadable."""
    try:
        result = await client.send_websocket_message(
            {"type": "config_entries/flow/progress"}
        )
    except Exception:
        logger.warning("config_entries/flow/progress failed", exc_info=True)
        return None
    rows = result.get("result") if result.get("success") else None
    if not isinstance(rows, list):
        logger.warning("config_entries/flow/progress failed: %s", result)
        return None
    return [row for row in rows if isinstance(row, dict)]


def _context(flow: dict[str, Any]) -> dict[str, Any]:
    context = flow.get("context")
    return context if isinstance(context, dict) else {}


def flows_of_entry(flows: list[dict[str, Any]], entry_id: str) -> list[dict[str, Any]]:
    """The flows Core opened for config entry ``entry_id`` (a reauth flow)."""
    return [flow for flow in flows if _context(flow).get("entry_id") == entry_id]


def flows_of_domain(
    flows: list[dict[str, Any]], domain: str | None
) -> list[dict[str, Any]]:
    return [flow for flow in flows if domain is None or flow.get("handler") == domain]


async def progress_record(client: Any, flow_id: str) -> dict[str, Any] | None:
    """A flow Core lists in progress, in ``flow_record``'s shape; ``None`` when
    Core does not list it (a flow a user started) or did not answer."""
    flow = next(
        (
            f
            for f in await read_flows_in_progress(client) or []
            if f.get("flow_id") == flow_id
        ),
        None,
    )
    if flow is None:
        return None
    context = _context(flow)
    return {
        "found": True,
        "handler": flow.get("handler"),
        "source": context.get("source"),
        "entry_id": context.get("entry_id"),
    }


async def _flow_title(client: Any, flow: dict[str, Any], domain: str) -> str:
    """The title the Integrations page shows for a discovered flow: the
    integration's ``flow_title`` filled with the flow's placeholders, else the
    placeholders' ``name``, else the integration's name."""
    placeholders = _context(flow).get("title_placeholders") or {}
    if placeholders:
        strings, _ = await strings_in_language(client, domain, "config")
        title = flow_text(strings or {}, domain, "config.flow_title", placeholders)
        if title or placeholders.get("name"):
            return str(title or placeholders["name"])
    strings, _ = await strings_in_language(client, domain, "title")
    return flow_text(strings or {}, domain, "title", None) or domain


def reject_ignore_conflicts(
    domain: str | None, flow_id: str | None, others: dict[str, Any]
) -> None:
    """ignore takes the discovered flow's domain and flow_id, nothing else."""
    given = sorted(name for name, value in others.items() if value)
    if not domain or not flow_id or given:
        raise_tool_error(
            create_error_response(
                ErrorCode.VALIDATION_INVALID_PARAMETER,
                "ignore applies with domain and flow_id only"
                + (f"; drop {', '.join(given)}" if given else ""),
                suggestions=[
                    "Example: ha_set_integration(domain='matter', "
                    "flow_id='...', ignore=True)"
                ],
            )
        )


async def ignore_flow(client: Any, domain: str, flow_id: str) -> dict[str, Any]:
    """Ignore discovered flow ``flow_id`` of ``domain``, as the Integrations
    page's Ignore does: Core ends it and stores an ignored entry."""
    refuse_component_entry(domain, action="ignore a flow of")
    flows = await read_flows_in_progress(client) or []
    flow = next((f for f in flows if f.get("flow_id") == flow_id), None)
    if flow is not None and (
        _context(flow).get("entry_id") or _context(flow).get("source") == "reauth"
    ):
        # Core replaces an existing entry with the ignore entry it creates for
        # the same unique_id, so ignoring an entry's reauth flow removes the
        # entry. The Integrations page offers Ignore for discovered devices only.
        raise_tool_error(
            create_error_response(
                ErrorCode.VALIDATION_INVALID_PARAMETER,
                f"Flow {flow_id!r} belongs to config entry "
                f"{_context(flow).get('entry_id')!r}, not to a discovered "
                "device. Nothing was ignored",
                suggestions=[
                    "Answer it with ha_set_integration(entry_id=..., flow_id=...), "
                    "or end it with abort=True."
                ],
                context={"flow_id": flow_id, "domain": domain},
            )
        )
    if flow is None or flow.get("handler") != domain:
        raise_tool_error(
            create_error_response(
                ErrorCode.RESOURCE_NOT_FOUND,
                f"Home Assistant lists no flow {flow_id!r} of {domain!r} in "
                "progress. Nothing was ignored",
                suggestions=[
                    "ha_get_integration(include_flows=True) lists the flows "
                    "in progress with their handler"
                ],
                context={"flow_id": flow_id, "domain": domain},
            )
        )
    title = await _flow_title(client, flow, domain)
    result = await client.send_websocket_message(
        {"type": "config_entries/ignore_flow", "flow_id": flow_id, "title": title}
    )
    if not result.get("success"):
        raise_core_refusal(
            f"Home Assistant refused to ignore flow {flow_id!r}",
            result,
            {"flow_id": flow_id, "domain": domain},
        )
    return {
        "success": True,
        "flow_id": flow_id,
        "domain": domain,
        "title": title,
        "message": f"Ignored; Home Assistant keeps it as the ignored entry {title!r}",
    }

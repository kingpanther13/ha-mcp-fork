"""The flow modes of ``ha_set_integration``, one step per call.

An integration's setup flow (``domain``), an entry's options flow
(``entry_id``), its reconfigure flow (``reconfigure=True``) and its reauth flow
(``entry_id`` with that flow's ``flow_id``) are driven through
``integration_flow_steps``: Home Assistant's step is returned whatever its
type, and what Core refuses is refused by Core.
"""

from __future__ import annotations

import contextlib
from typing import Any

from .config_entry_flow import refuse_component_entry
from .config_entry_reload_watch import watch_entry_update
from .config_flows_in_progress import read_flows_in_progress
from .helpers import validate_identifier_not_empty
from .integration_flow_steps import (
    FlowOutcome,
    FlowTarget,
    abort_flow,
    advance_flow,
    options_target,
    reconfigure_target,
    step_response,
    unsent_answers_warning,
)

Answers = dict[str, Any] | list[dict[str, Any]] | None


async def _entry_target(client: Any, entry_id: str, flow_id: str | None) -> FlowTarget:
    """The entry's options flow, or its reauth flow when Core lists ``flow_id``
    as one (Core opens reauth flows itself)."""
    flows = await read_flows_in_progress(client) if flow_id else None
    flow = next((f for f in flows or [] if f.get("flow_id") == flow_id), {})
    if (flow.get("context") or {}).get("source") == "reauth":
        handler = flow.get("handler")
        refuse_component_entry(handler, action="re-authenticate", entry_id=entry_id)
        return FlowTarget(
            "reauth", handler if isinstance(handler, str) else None, entry_id
        )
    return await options_target(client, entry_id)


async def set_flow_target(
    client: Any,
    *,
    domain: str | None,
    entry_id: str | None,
    reconfigure: bool,
    flow_id: str | None,
) -> FlowTarget:
    if domain is not None:
        domain = validate_identifier_not_empty(
            domain,
            "domain",
            suggestions=["Pass the integration domain, e.g. 'workday'"],
        ).strip().lower()
        refuse_component_entry(domain, action="add an entry for")
        return FlowTarget("config", domain)
    entry_id = validate_identifier_not_empty(
        entry_id,
        "entry_id",
        suggestions=["Use ha_get_integration() to find valid config entry IDs"],
    )
    if reconfigure:
        return await reconfigure_target(client, entry_id)
    return await _entry_target(client, entry_id, flow_id)


def _finished(target: FlowTarget, outcome: FlowOutcome) -> dict[str, Any]:
    step = outcome.step
    if target.kind == "config":
        return {
            "success": True,
            "entry_id": outcome.entry_id,
            "title": step.get("title"),
            "domain": target.domain,
            "message": f"{target.domain} integration created",
            "step": step,
        }
    if target.kind == "options":
        return {
            "success": True,
            "entry_id": target.entry_id,
            "title": target.title,
            "domain": target.domain,
            "message": f"Options of {target.domain} entry {target.entry_id} saved",
            "step": step,
        }
    return {
        "success": True,
        "entry_id": target.entry_id,
        "step": step,
        "message": f"The {target.kind} flow of {target.entry_id} ended",
    }


async def run_flow_mode(
    client: Any,
    target: FlowTarget,
    *,
    flow_id: str | None,
    config: Answers,
    menu_choice: str | None,
    abort: bool,
) -> dict[str, Any]:
    """One ``ha_set_integration`` call on ``target``'s flow."""
    if abort:
        flow_id = validate_identifier_not_empty(
            flow_id,
            "flow_id",
            message="abort=True needs the flow_id of the flow to end",
        )
        return await abort_flow(client, target, flow_id)
    watch: Any = contextlib.nullcontext()
    if target.kind in ("reconfigure", "reauth"):
        # Opened before anything is sent: Core queues the reload and returns.
        watch = watch_entry_update(client, str(target.entry_id))
    async with watch as entry_outcome:
        outcome = await advance_flow(
            client, target, flow_id=flow_id, config=config, menu_choice=menu_choice
        )
        if outcome.is_open:
            # step_response carries the outcome's warnings.
            response = await step_response(client, target, outcome)
            warnings = []
        else:
            response = _finished(target, outcome)
            warnings = list(outcome.warnings)
            if entry_outcome is not None:
                response.update(await entry_outcome())
    if outcome.unsent:
        warnings.append(unsent_answers_warning(outcome.unsent))
    if warnings:
        response.setdefault("warnings", []).extend(warnings)
    if target.entry_id is not None:
        response.setdefault("entry_id", target.entry_id)
    response.setdefault("domain", target.domain)
    return response

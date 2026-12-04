"""The Marketplace's download source: the options flow of its config entry.

Core's Marketplace options flow is one form whose select names the download
profiles, the panel's "Download source". The read opens that flow, returns
Core's form as ``flow_preview`` and ends it; the write answers it one step per
call, then waits out the reload Core runs once the saved source changed and
reads the form again, as Core's answer to a finished options flow does not
carry what it saved.
"""

import contextlib
from typing import Any

from .._vendor.fastmcp.exceptions import ToolError
from .config_entry_reload_watch import watch_entry_reload
from .hacs_backend import abort_flow_id, flow_data, marketplace_entry
from .helpers import extract_tool_error_message
from .integration_flow_steps import (
    FlowTarget,
    abort_flow,
    advance_flow,
    options_target,
    preview_flow,
    step_response,
)

_READ = {"action": "download_source"}
_WRITE = {"action": "set_download_source"}


async def _target(ws_client: Any, client: Any, action: dict[str, Any]) -> FlowTarget:
    entry = await marketplace_entry(ws_client, action)
    return await options_target(client, str(entry["entry_id"]))


async def _form(client: Any, target: FlowTarget) -> dict[str, Any]:
    """Core's options form as ``flow_preview``, with any ``warnings``."""
    preview = await preview_flow(client, target)
    return {
        "flow_preview": preview.step,
        **({"warnings": preview.warnings} if preview.warnings else {}),
    }


async def download_source(ws_client: Any, client: Any) -> dict[str, Any]:
    target = await _target(ws_client, client, _READ)
    return {**_READ, "entry_id": target.entry_id, **await _form(client, target)}


def _reload_warning(settled: dict[str, Any] | None) -> str | None:
    if settled is None:
        return (
            "No settled reload of the Marketplace was observed. Home Assistant "
            "reloads it only when the saved source differs from the one before; "
            "the reload may also not have been visible or not settled within "
            "the wait. Settings > Devices & services > Marketplace shows its "
            "state."
        )
    if (state := settled.get("state")) != "loaded":
        return (
            f"The Marketplace reloaded with the saved source and is now "
            f"'{state}', not loaded; the Home Assistant log says why."
        )
    return None


async def set_download_source(
    ws_client: Any,
    *,
    client: Any,
    config: dict[str, Any] | None,
    flow_id: str | None,
    abort: bool | None,
) -> dict[str, Any]:
    target = await _target(ws_client, client, _WRITE)
    if abort:
        return flow_data(
            _WRITE, await abort_flow(client, target, abort_flow_id(flow_id))
        )
    submits = flow_id is not None or config is not None
    # Subscribed before the submit: Core queues the reload and returns, so
    # only a stream opened first sees it settle.
    watch = watch_entry_reload(client, str(target.entry_id)) if submits else None
    async with watch or contextlib.nullcontext() as reloaded:
        outcome = await advance_flow(client, target, flow_id=flow_id, config=config)
        if outcome.is_open:
            return flow_data(_WRITE, await step_response(client, target, outcome))
        settled = await reloaded() if reloaded is not None else None
    warnings = list(outcome.warnings)
    if warning := _reload_warning(settled):
        warnings.append(warning)
    try:
        saved = await _form(client, target)
    except ToolError as err:
        # The source is saved; only the read-back failed.
        saved = {}
        warnings.append(
            "The saved form could not be read back: "
            f"{extract_tool_error_message(err)}"
        )
    warnings += saved.pop("warnings", [])
    return {
        **_WRITE,
        "entry_id": target.entry_id,
        "step": outcome.step,
        "entry_state": settled.get("state") if settled else None,
        **saved,
        "message": "Home Assistant saved the download source; flow_preview, "
        "when present, is the form read back from it, with the saved choice "
        "shown.",
        **({"warnings": warnings} if warnings else {}),
    }

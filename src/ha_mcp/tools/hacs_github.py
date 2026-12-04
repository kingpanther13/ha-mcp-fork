"""``ha_manage_hacs(action="connect_github")``: the Marketplace's GitHub sign-in.

The sign-in is the Marketplace entry's reconfigure flow, answered one step per
call: Core's confirmation form, then its progress step, whose description
carries GitHub's URL and the code the user enters there. Once GitHub confirms
the code, the next call with ``flow_id`` ends the flow, and the Marketplace's
``github_connected`` tells how, as the panel asks it.
"""

from typing import Any

from ..client.rest_client import (
    HomeAssistantCommandError,
    HomeAssistantCommandTimeout,
    HomeAssistantConnectionError,
)
from ..errors import ErrorCode, create_error_response
from .config_entry_reload_watch import watch_entry_reload
from .hacs_backend import abort_flow_id, flow_data, marketplace_entry
from .helpers import raise_tool_error
from .integration_flow_steps import (
    FlowTarget,
    abort_flow,
    advance_flow,
    step_response,
)

_ACTION = {"action": "connect_github"}


async def _target(ws_client: Any) -> FlowTarget:
    """The Marketplace entry's reconfigure flow."""
    entry = await marketplace_entry(ws_client, _ACTION)
    return FlowTarget("reconfigure", "marketplace", entry["entry_id"])


def _unanswered_why(settled: dict[str, Any] | None) -> str:
    """What the reload watch observed, for a Marketplace that did not answer."""
    if settled is None:
        return "no settled reload of it was observed"
    state = settled.get("state")
    if state != "loaded":
        return (
            f"it reloaded with the new token and is '{state}', not loaded; the "
            "Home Assistant log says why"
        )
    return "it had reloaded and was loaded"


async def _outcome(
    ws_client: Any,
    flow_id: str,
    step: dict[str, Any],
    settled: dict[str, Any] | None,
) -> dict[str, Any]:
    """The flow ended with Core's ``step``, and ``settled`` is the entry after
    the reload Core ran (None when none was observed); the Marketplace says
    whether GitHub is connected."""
    answer: dict[str, Any] = {**_ACTION, "flow_id": flow_id, "step": step}
    try:
        info = await ws_client.send_command("marketplace/info")
    except (
        HomeAssistantCommandError,
        HomeAssistantCommandTimeout,
        HomeAssistantConnectionError,
    ) as err:
        return {
            **answer,
            "github_connected": None,
            "entry_state": settled.get("state") if settled else None,
            "warnings": [
                f"The Marketplace did not report its GitHub state ({err}): "
                f"{_unanswered_why(settled)}. Read store.github_connected with "
                "ha_get_hacs_info(action='search')."
            ],
        }
    if not (info.get("result") or {}).get("github_connected"):
        raise_tool_error(
            create_error_response(
                ErrorCode.SERVICE_CALL_FAILED,
                "The GitHub sign-in ended without connecting an account; step "
                "is how Home Assistant ended it.",
                suggestions=[
                    "Start it again with ha_manage_hacs(action='connect_github')."
                ],
                context={**answer, "github_connected": False},
            )
        )
    return {
        **answer,
        "github_connected": True,
        "message": "The sign-in flow ended, and the Marketplace reports GitHub "
        "as connected.",
    }


async def connect_github(
    ws_client: Any, *, client: Any, flow_id: str | None, abort: bool | None
) -> dict[str, Any]:
    target = await _target(ws_client)
    if abort:
        return flow_data(
            _ACTION, await abort_flow(client, target, abort_flow_id(flow_id))
        )
    if flow_id is None:
        opened = await advance_flow(client, target)
        return flow_data(_ACTION, await step_response(client, target, opened))
    # Subscribed before the flow can end: Core reloads the entry with the new
    # token as it ends, and only a stream opened first sees that reload settle.
    async with watch_entry_reload(client, str(target.entry_id)) as reloaded:
        outcome = await advance_flow(client, target, flow_id=flow_id)
        if outcome.is_open and outcome.step.get("type") == "form":
            # The confirmation form has no fields; answering it asks GitHub
            # for the code.
            outcome = await advance_flow(client, target, flow_id=flow_id, config={})
        if outcome.is_open:
            return flow_data(_ACTION, await step_response(client, target, outcome))
        settled = await reloaded()
    return await _outcome(ws_client, flow_id, outcome.step, settled)

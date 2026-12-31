"""Several calls of Core's own Home Assistant LLM API tools, and what a calendar can write.

``ha_mcp_tools/core_tools`` answers each call on its own, so one tool that this
Home Assistant lacks or that refuses leaves the others their answers.
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

import voluptuous as vol

from .component_command import ComponentCommand
from .core_tool import _raised, llm_context, manages_credentials

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers import llm

_LOGGER = logging.getLogger(__name__)


async def _answer(
    hass: HomeAssistant, instance: llm.APIInstance, call: dict[str, Any]
) -> dict[str, Any]:
    """``{answer}`` with Core's data whole, ``{error}`` with what Core or the
    tool refused, ``{refused}`` for a tool HA-MCP refuses on every route, or
    ``{missing}`` when the API has no such tool: ``loaded`` says whether the
    integration it belongs to is set up."""
    import probatio
    from homeassistant.exceptions import HomeAssistantError
    from homeassistant.helpers import llm

    name = call["tool"]
    named = [tool for tool in instance.tools if tool.name == name]
    if any(map(manages_credentials, named)):
        return {"refused": "credentials"}
    if not named:
        # Core names a tool "<integration>__<tool>".
        integration = name.partition("__")[0]
        loaded = integration in hass.config.components
        return {"missing": {"integration": integration, "loaded": loaded}}
    try:
        result = await instance.async_call_tool(
            llm.ToolInput(tool_name=name, tool_args=call["args"])
        )
    except (HomeAssistantError, probatio.Invalid) as err:
        return {"error": _raised(err)}
    except Exception as err:
        # Another integration's code: its failure is this call's answer.
        _LOGGER.warning("Core's tool %s raised", name, exc_info=True)
        return {"error": _raised(err)}
    data = dict(result.data)
    return {"error" if result.error or "error" in data else "answer": data}


async def _core_tools(hass: HomeAssistant, msg: dict[str, Any]) -> dict[str, Any]:
    from homeassistant.exceptions import HomeAssistantError
    from homeassistant.helpers import llm

    try:
        instance = await llm.async_get_api(
            hass, llm.LLM_API_HOME_ASSISTANT, llm_context(hass, msg["ha_mcp_context"])
        )
    except HomeAssistantError as err:
        return {"answers": [{"error": _raised(err)}] * len(msg["calls"])}
    return {"answers": [await _answer(hass, instance, call) for call in msg["calls"]]}


async def _calendar_writes(hass: HomeAssistant, msg: dict[str, Any]) -> dict[str, Any]:
    """The two flags of Core's ``calendar__list_events``, which 2026.12 lacks and
    which reads the events again; empty for a calendar Core has not loaded."""
    from homeassistant.components.calendar.const import (
        DATA_COMPONENT,
        CalendarEntityFeature,
    )

    component = hass.data.get(DATA_COMPONENT)
    entity = component and component.get_entity(msg["entity_id"])
    if not entity:
        return {}
    features = entity.supported_features or 0
    return {
        "can_update_events": bool(features & CalendarEntityFeature.UPDATE_EVENT),
        "can_delete_events": bool(features & CalendarEntityFeature.DELETE_EVENT),
    }


COMMANDS: tuple[ComponentCommand, ...] = (
    ComponentCommand(
        name="core_tools",
        schema={
            vol.Required("calls"): [
                {vol.Required("tool"): str, vol.Optional("args", default=dict): dict}
            ],
        },
        handler=_core_tools,
    ),
    ComponentCommand(
        name="calendar_writes",
        schema={vol.Required("entity_id"): str},
        handler=_calendar_writes,
    ),
)

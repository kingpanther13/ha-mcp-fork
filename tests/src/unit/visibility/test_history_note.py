"""Visibility enforcement on recorder rows and the history tool timestamp note."""

from __future__ import annotations

import json
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any

import pytest
from homeassistant.components.recorder import Recorder
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component

from ha_mcp._vendor.fastmcp.exceptions import ToolError
from ha_mcp.client.rest_client import HomeAssistantClient
from ha_mcp.tools.tools_history import HistoryTools
from ha_mcp.visibility.model import VisibilityConfig

from .._recorded_history import record_states
from .._visibility_core import enforce_hiding, error_code
from ._chained_enforcement import _ChainedEnforcement, make_context, text_result


@pytest.mark.parametrize(
    ("hidden_name", "recorded_reference"),
    [("Event Times", False), ("Query Bounds", False), ("Query Bounds", True)],
)
async def test_allowed_history_with_hidden_timestamp_note_name(
    self,
    recorder_mock: Recorder,
    hass: HomeAssistant,
    component_core_client: HomeAssistantClient,
    set_config: Callable[..., VisibilityConfig],
    hidden_name: str,
    recorded_reference: bool,
) -> None:
    """A name in the timestamp explanation cannot hide a clean recorder row."""
    assert await async_setup_component(hass, "config", {})
    assert await async_setup_component(hass, "history", {})
    hass.states.async_set(
        "input_boolean.private_helper", "off", {"friendly_name": hidden_name}
    )
    attributes = {"unit_of_measurement": "W"}
    if recorded_reference:
        attributes["source_name"] = hidden_name
    await record_states(
        hass,
        "sensor.power",
        ("100", attributes, datetime.now(UTC).timestamp()),
    )
    enforce_hiding(set_config, "input_boolean.private_helper")
    args: dict[str, Any] = {
        "entity_ids": "sensor.power",
        "start_time": "1h",
        "limit": 5,
    }

    async def run_history(_context: Any) -> Any:
        payload = await HistoryTools(component_core_client).ha_get_history(**args)
        return text_result(json.dumps(payload), structured=payload)

    chain = _ChainedEnforcement(lambda: component_core_client)
    read = chain.on_call_tool(make_context("ha_get_history", args), run_history)
    if recorded_reference:
        with pytest.raises(ToolError) as exc:
            await read
        assert error_code(exc) == "ENTITY_VISIBILITY_ENFORCED"
        return
    result = await read
    assert "note" not in result.structured_content["metadata"]
    assert (
        result.structured_content["data"]["entities"][0]["states"][-1]["state"]
        == "100"
    )

"""Statistics repairs carry Core's own validation of their statistic.

Core raises its sensor statistics repairs without a description and not
fixable. Core's recorder raises the repairs here, from a stored statistic and
the sensor's state, and its ``recorder/validate_statistics`` says what is wrong
with the statistic and in which units.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any
from unittest.mock import patch

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.helpers import issue_registry as ir
from homeassistant.setup import async_setup_component
from pytest_homeassistant.components.recorder.common import async_wait_recording_done

from ha_mcp.client.rest_client import (
    HomeAssistantClient,
    HomeAssistantConnectionError,
)
from ha_mcp.tools.smart_search import SmartSearchTools
from ha_mcp.tools.tools_logs_manage import LogsManageTools
from ha_mcp.tools.tools_search import SearchTools
from ha_mcp.tools.tools_system import SystemTools

# The recorder sets its database up before ``hass`` starts.
pytestmark = pytest.mark.usefixtures("recorder_mock")

POWER = "sensor.power"
_VALIDATE = "recorder/validate_statistics"


@pytest.fixture
async def repairs(hass: HomeAssistant) -> None:
    for domain in ("system_health", "repairs", "llm", "config", "sensor"):
        assert await async_setup_component(hass, domain, {})


async def _manage(client: HomeAssistantClient, action: str, data: Any = None) -> None:
    result = await LogsManageTools(client).ha_manage_logs(action=action, data=data)
    assert result["success"] is True


async def _refresh(hass: HomeAssistant, client: HomeAssistantClient) -> None:
    await async_wait_recording_done(hass)
    await _manage(client, "recorder/update_statistics_issues")
    await async_wait_recording_done(hass)


async def _units_changed(hass: HomeAssistant, client: HomeAssistantClient) -> str:
    """A statistic stored in m³ of a sensor that now measures W; Core's recorder
    compares the two and raises the repair."""
    metadata = {
        "source": "recorder",
        "statistic_id": POWER,
        "name": None,
        "has_sum": False,
        "mean_type": 1,
        "unit_class": "volume",
        "unit_of_measurement": "m³",
    }
    start = datetime(2024, 1, 1, tzinfo=UTC).isoformat()
    await _manage(
        client,
        "recorder/import_statistics",
        {"metadata": metadata, "stats": [{"start": start, "mean": 1.0}]},
    )
    state = {
        "unit_of_measurement": "W",
        "device_class": "power",
        "state_class": "measurement",
    }
    hass.states.async_set(POWER, "5", state)
    await _refresh(hass, client)
    return f"units_changed_{POWER}"


def _rows(issues: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    return {issue["issue_id"]: issue for issue in issues}


async def _health_repairs(client: HomeAssistantClient) -> dict[str, Any]:
    result: dict[str, Any] = await SystemTools(client).ha_get_system_health(
        include=["repairs"]
    )
    return result


async def _overview_repairs(client: HomeAssistantClient) -> dict[str, Any]:
    tools = SearchTools(client, SmartSearchTools(client=client))
    result = await tools.ha_get_overview(fields=["repairs", "warnings"])
    return {"repairs": {"issues": result["repairs"]}, "warnings": result["warnings"]}


@pytest.mark.parametrize(
    "read", [_health_repairs, _overview_repairs], ids=["system-health", "overview"]
)
async def test_a_statistics_repair_says_what_core_found_and_in_which_units(
    hass: HomeAssistant,
    repairs: None,
    component_core_client: HomeAssistantClient,
    read: Any,
) -> None:
    issue_id = await _units_changed(hass, component_core_client)

    result = await read(component_core_client)

    row = _rows(result["repairs"]["issues"])[issue_id]
    [found] = row["statistics_issues"]
    assert found["type"] == "units_changed"
    assert (found["data"]["state_unit"], found["data"]["metadata_unit"]) == ("W", "m³")


async def test_what_core_found_is_enough_to_fix_the_repair(
    hass: HomeAssistant, repairs: None, component_core_client: HomeAssistantClient
) -> None:
    """The units Core names are the ones its own fix command takes."""
    issue_id = await _units_changed(hass, component_core_client)
    listed = _rows((await _health_repairs(component_core_client))["repairs"]["issues"])
    found = listed[issue_id]["statistics_issues"][0]["data"]

    await _manage(
        component_core_client,
        "recorder/update_statistics_metadata",
        {
            "statistic_id": found["statistic_id"],
            "unit_of_measurement": found["state_unit"],
            "unit_class": found["state_unit_class"],
        },
    )
    await _refresh(hass, component_core_client)

    after = await _health_repairs(component_core_client)
    assert issue_id not in _rows(after["repairs"]["issues"])


async def test_core_is_asked_only_for_a_repair_that_names_a_statistic(
    hass: HomeAssistant, repairs: None, component_core_client: HomeAssistantClient
) -> None:
    ir.async_create_issue(
        hass,
        "sensor",
        "other",
        is_fixable=False,
        severity=ir.IssueSeverity.WARNING,
        translation_key="other",
    )
    send = component_core_client.run_ws_command

    with patch.object(component_core_client, "run_ws_command", wraps=send) as sent:
        result = await _health_repairs(component_core_client)

    [row] = result["repairs"]["issues"]
    assert "statistics_issues" not in row
    assert _VALIDATE not in [call.args[0]["type"] for call in sent.await_args_list]


async def test_a_validation_that_gets_no_answer_leaves_the_repairs_with_a_warning(
    hass: HomeAssistant, repairs: None, component_core_client: HomeAssistantClient
) -> None:
    issue_id = await _units_changed(hass, component_core_client)
    send = component_core_client.run_ws_command

    async def unanswered(message: dict[str, Any], **kwargs: Any) -> Any:
        if message["type"] == _VALIDATE:
            raise HomeAssistantConnectionError("connection lost")
        return await send(message, **kwargs)

    with patch.object(component_core_client, "run_ws_command", unanswered):
        result = await _health_repairs(component_core_client)

    assert issue_id in _rows(result["repairs"]["issues"])
    assert "statistics validation" in " ".join(result["warnings"])

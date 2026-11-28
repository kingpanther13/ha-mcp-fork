"""What ha_get_integration reads beside an entry's row, the entry settings and
discovered-flow writes of ha_set_integration, the subentry rename of
ha_config_set_helper, and the config flow sections of ha_get_system_health.

Every flow, entry and registry row is Core's, set up on the test integrations
of ``_integration_flow_steps_core``.
"""

from __future__ import annotations

from typing import Any

import pytest
from homeassistant.config_entries import SOURCE_IGNORE, ConfigSubentryDataWithId
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.setup import async_setup_component
from pytest_homeassistant.common import MockConfigEntry

from ha_mcp.client.rest_client import HomeAssistantClient
from ha_mcp.tools.tools_config_helpers import HelperConfigTools
from ha_mcp.tools.tools_integrations import IntegrationTools
from ha_mcp.tools.tools_system import SystemTools

from ._integration_flow_steps_core import (
    DISCOVERED,
    STEPS,
    config_flow_ids,
    start_discovery,
    start_reauth,
)
from ._integration_flow_steps_core import annex as annex
from ._integration_flow_steps_core import flow_tools as flow_tools
from ._integration_flow_steps_core import hub as hub
from ._tool_errors import rejected_call_body


@pytest.fixture(autouse=True)
async def search(hass: HomeAssistant) -> None:
    """Core's ``search/related``, which the entry read counts devices with."""
    assert await async_setup_component(hass, "search", {})


def _relay(hass: HomeAssistant) -> str:
    """The entity_id Core gave the hub's relay."""
    entity_id = er.async_get(hass).async_get_entity_id("switch", STEPS, "relay")
    assert entity_id is not None
    return entity_id


async def test_an_entry_read_shows_its_reauth_flow_manifest_and_counts(
    hass: HomeAssistant,
    flow_tools: IntegrationTools,
    hub: MockConfigEntry,
    annex: MockConfigEntry,
) -> None:
    """A pending re-authentication shows on the entry it is for, never on
    another entry of the same integration."""
    flow_id = await start_reauth(hass, hub)

    read = await flow_tools.ha_get_integration(entry_id=hub.entry_id)
    other = await flow_tools.ha_get_integration(entry_id=annex.entry_id)

    assert [flow["flow_id"] for flow in read["flows_in_progress"]] == [flow_id]
    assert other["flows_in_progress"] == []
    assert read["manifest"]["domain"] == STEPS
    assert (read["device_count"], read["entity_count"]) == (1, 1)
    assert "entities" not in read


@pytest.mark.parametrize(
    ("state", "unavailable"), [(None, True), ("unavailable", True), ("on", False)]
)
async def test_include_entities_names_the_enabled_entities_that_are_unavailable(
    hass: HomeAssistant,
    flow_tools: IntegrationTools,
    hub: MockConfigEntry,
    state: str | None,
    unavailable: bool,
) -> None:
    """An entity without a state counts as unavailable, as the integration's
    health dialog counts it."""
    entity_id = _relay(hass)
    if state is not None:
        hass.states.async_set(entity_id, state)

    read = await flow_tools.ha_get_integration(
        entry_id=hub.entry_id, include_entities=True
    )

    assert [e["entity_id"] for e in read["entities"]] == [entity_id]
    assert read["unavailable_entities"] == ([entity_id] if unavailable else [])
    assert len(read["devices"]) == 1


async def test_include_reconfigure_schema_describes_the_form_and_closes_the_flow(
    hass: HomeAssistant, flow_tools: IntegrationTools, hub: MockConfigEntry
) -> None:
    read = await flow_tools.ha_get_integration(
        entry_id=hub.entry_id, include_reconfigure_schema=True
    )

    assert read["reconfigure_schema"]["step_id"] == "reconfigure"
    assert config_flow_ids(hass) == []


async def test_a_list_with_include_flows_shows_a_discovered_device(
    hass: HomeAssistant, flow_tools: IntegrationTools
) -> None:
    flow_id = await start_discovery(hass)

    listed = await flow_tools.ha_get_integration(include_flows=True, domain=STEPS)

    (flow,) = listed["flows_in_progress"]
    assert (flow["flow_id"], flow["context"]["source"]) == (
        flow_id,
        "integration_discovery",
    )


async def test_ignoring_a_discovered_flow_ends_it_and_keeps_an_ignored_entry(
    hass: HomeAssistant, flow_tools: IntegrationTools
) -> None:
    flow_id = await start_discovery(hass)

    result = await flow_tools.ha_set_integration(
        domain=STEPS, flow_id=flow_id, ignore=True
    )

    assert config_flow_ids(hass) == []
    (ignored,) = hass.config_entries.async_entries(STEPS, include_ignore=True)
    assert (ignored.source, ignored.title, result["title"]) == (
        SOURCE_IGNORE,
        DISCOVERED,
        DISCOVERED,
    )


async def test_ignore_of_a_flow_core_does_not_list_ignores_nothing(
    hass: HomeAssistant, flow_tools: IntegrationTools
) -> None:
    body = await rejected_call_body(
        flow_tools.ha_set_integration(domain=STEPS, flow_id="gone", ignore=True)
    )

    assert body["error"]["code"] == "RESOURCE_NOT_FOUND"
    assert hass.config_entries.async_entries(STEPS, include_ignore=True) == []


async def test_entry_settings_rename_the_entry_and_set_its_system_options(
    flow_tools: IntegrationTools, hub: MockConfigEntry
) -> None:
    result = await flow_tools.ha_set_integration(
        entry_id=hub.entry_id,
        entry_settings={"title": "Garage", "pref_disable_polling": True},
    )

    assert (hub.title, hub.pref_disable_polling) == ("Garage", True)
    assert result["entry"]["title"] == "Garage"


async def test_an_entry_setting_core_does_not_take_is_refused_by_core(
    flow_tools: IntegrationTools, hub: MockConfigEntry
) -> None:
    body = await rejected_call_body(
        flow_tools.ha_set_integration(
            entry_id=hub.entry_id, entry_settings={"title": "X", "colour": "red"}
        )
    )

    assert body["error"]["code"] == "VALIDATION_INVALID_PARAMETER"
    assert hub.title == "Hub"


@pytest.mark.parametrize("tool", ["ha_set_integration", "ha_config_set_helper"])
async def test_a_subentry_is_renamed_without_a_flow(
    hass: HomeAssistant,
    flow_tools: IntegrationTools,
    flow_client: HomeAssistantClient,
    tool: str,
) -> None:
    entry = MockConfigEntry(
        domain=STEPS,
        subentries_data=[
            ConfigSubentryDataWithId(
                data={},
                subentry_id="wing",
                subentry_type="wing",
                title="Wing",
                unique_id=None,
            )
        ],
    )
    entry.add_to_hass(hass)
    call: dict[str, Any] = {"entry_id": entry.entry_id, "subentry_id": "wing"}

    if tool == "ha_set_integration":
        result = await flow_tools.ha_set_integration(
            **call, entry_settings={"title": "East wing"}
        )
    else:
        result = await HelperConfigTools(flow_client).ha_config_set_helper(
            helper_type="config_subentry", name="East wing", **call
        )

    assert entry.subentries["wing"].title == "East wing"
    assert result["subentry"]["title"] == "East wing"
    assert config_flow_ids(hass) == []


async def test_system_health_lists_the_flows_and_the_entries_needing_attention(
    hass: HomeAssistant,
    flow_tools: IntegrationTools,
    flow_client: HomeAssistantClient,
    hub: MockConfigEntry,
    annex: MockConfigEntry,
) -> None:
    """The hub's entity has no state and Core asks for its credentials; the
    annex has nothing to report."""
    reauth = await start_reauth(hass, hub)
    discovered = await start_discovery(hass)

    health = await SystemTools(flow_client).ha_get_system_health(
        include="config_flows,config_entry_health"
    )

    flows = {flow["flow_id"] for flow in health["config_flows"]["flows"]}
    assert flows == {reauth, discovered}
    (report,) = health["config_entry_health"]["entries"]
    assert report["entry_id"] == hub.entry_id
    assert report["unavailable_entities"] == [_relay(hass)]
    assert [flow["flow_id"] for flow in report["flows_in_progress"]] == [reauth]


async def test_ignore_refuses_a_reauth_flow_and_keeps_the_entry(
    hass: HomeAssistant, flow_tools: IntegrationTools, hub: MockConfigEntry
) -> None:
    """Ignore is for discovered devices: Core would store an ignored entry
    under the hub's own unique_id."""
    flow_id = await start_reauth(hass, hub)

    body = await rejected_call_body(
        flow_tools.ha_set_integration(domain=STEPS, flow_id=flow_id, ignore=True)
    )

    assert body["error"]["code"] == "VALIDATION_INVALID_PARAMETER"
    assert config_flow_ids(hass) == [flow_id]
    assert hass.config_entries.async_entries(STEPS) == [hub]

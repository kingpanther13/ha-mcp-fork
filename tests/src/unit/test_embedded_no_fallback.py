"""The embedded server never runs code meant for installs without the component.

It runs inside the ``ha_mcp_tools`` component, so a component command that gave
no answer there is the tool's error. An app or standalone server still reads
Core's own commands instead, but only when no component answers: an outdated
one is refused on every server.
"""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import label_registry as lr
from homeassistant.setup import async_setup_component

from ha_mcp import config
from ha_mcp.client.rest_client import HomeAssistantClient
from ha_mcp.tools.component_registries import core_registry_list_reply
from ha_mcp.tools.tools_labels import LabelTools

from ._command_faults import before_handling
from ._component_frames import older_component
from ._tool_errors import rejected_call_body


@pytest.fixture
async def label(hass: HomeAssistant) -> str:
    """A label in Core's registry, behind Core's ``config`` commands."""
    assert await async_setup_component(hass, "config", {})
    return lr.async_get(hass).async_create("Porch").label_id


@pytest.fixture
def embedded(core_client: HomeAssistantClient) -> Iterator[None]:
    """The server runs in-process, as the component's server entry starts it."""
    config.set_embedded_connection(core_client.base_url, core_client.token)
    try:
        yield
    finally:
        config.reset_embedded_connection()


def _refused(msg: dict[str, Any]) -> None:
    raise HomeAssistantError("registries unavailable")


async def _label_ids(client: HomeAssistantClient) -> list[str]:
    result = await LabelTools(client).ha_config_get_label()
    return [row["label_id"] for row in result["labels"]]


@pytest.mark.usefixtures("embedded")
async def test_embedded_server_without_a_component_answer_fails_instead_of_reading_core(
    core_client: HomeAssistantClient, label: str
) -> None:
    body = await rejected_call_body(LabelTools(core_client).ha_config_get_label())

    assert body["error"]["code"] == "COMPONENT_COMMAND_FAILED"
    assert body["component_path"] == "ha_mcp_tools/info"


async def test_standalone_server_without_the_component_reads_cores_list(
    core_client: HomeAssistantClient, label: str
) -> None:
    assert await _label_ids(core_client) == [label]


@pytest.mark.usefixtures("embedded")
async def test_embedded_server_fails_when_the_component_refuses_a_command(
    hass: HomeAssistant, component_core_client: HomeAssistantClient, label: str
) -> None:
    with before_handling(hass, "ha_mcp_tools/registries", _refused):
        body = await rejected_call_body(
            LabelTools(component_core_client).ha_config_get_label()
        )

    assert body["error"]["code"] == "COMPONENT_COMMAND_FAILED"
    assert body["component_path"] == "ha_mcp_tools/registries"


@pytest.mark.no_component_path
async def test_standalone_server_reads_cores_list_when_the_component_refuses(
    hass: HomeAssistant, component_core_client: HomeAssistantClient, label: str
) -> None:
    with before_handling(hass, "ha_mcp_tools/registries", _refused):
        assert await _label_ids(component_core_client) == [label]


async def test_guard_reports_a_no_component_path_taken_with_the_component(
    hass: HomeAssistant,
    component_core_client: HomeAssistantClient,
    label: str,
    no_component_paths: list[str],
) -> None:
    """A test without ``no_component_path`` whose call reaches a path for
    installs without the component, while Core serves the component, fails."""
    with before_handling(hass, "ha_mcp_tools/registries", _refused):
        await _label_ids(component_core_client)

    assert (
        "No-component path ha_mcp.tools.component_registries.core_registry_list_reply"
        in no_component_paths
    )
    no_component_paths.clear()


@pytest.mark.usefixtures("embedded")
async def test_a_no_component_only_path_raises_in_the_embedded_server(
    core_client: HomeAssistantClient, label: str
) -> None:
    body = await rejected_call_body(core_registry_list_reply(core_client, "label"))

    assert body["error"]["code"] == "COMPONENT_COMMAND_FAILED"
    assert body["component_path"] == (
        "ha_mcp.tools.component_registries.core_registry_list_reply"
    )


@pytest.mark.parametrize("server", ["standalone", "embedded"])
async def test_an_outdated_component_is_refused_instead_of_reading_core(
    request: pytest.FixtureRequest,
    component_core_client: HomeAssistantClient,
    monkeypatch: pytest.MonkeyPatch,
    label: str,
    server: str,
) -> None:
    if server == "embedded":
        request.getfixturevalue("embedded")
    older_component(monkeypatch, "registries")

    body = await rejected_call_body(
        LabelTools(component_core_client).ha_config_get_label()
    )

    assert body["error"]["code"] == "COMPONENT_OUTDATED"
    assert body["capability"] == "registries"

"""The embedded conflict test polls Core and its webhook through transient timeouts."""

import sys
from pathlib import Path

import pytest
import requests
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component
from pytest_homeassistant.common import MockConfigEntry
from requests_mock import ANY

from ha_mcp._vendor.websockets.asyncio.client import ClientConnection
from ha_mcp.client.exceptions import HomeAssistantCommandError
from ha_mcp.client.rest_client import HomeAssistantClient
from ha_mcp.client.websocket_client import HomeAssistantWebSocketClient

# The E2E modules import their shared constants from the tests directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tests.src.e2e.workflows.embedded import (
    test_embedded_dependency_conflict as conflict,
)
from tests.src.e2e.workflows.embedded.test_embedded_dependency_conflict import (
    _HEADERS,
    _enable_server_entry,
    _foreign_state,
    _wait_for_embedded,
)


@pytest.mark.parametrize("entry_exists", [True, False])
async def test_enabling_entry_closes_its_websocket(
    hass: HomeAssistant,
    core_client: HomeAssistantClient,
    monkeypatch: pytest.MonkeyPatch,
    entry_exists: bool,
) -> None:
    assert await async_setup_component(hass, "config", {})
    entry = MockConfigEntry(domain="light")
    if entry_exists:
        entry.add_to_hass(hass)
    monkeypatch.setattr(conflict, "_ENTRY_ID", entry.entry_id)
    monkeypatch.setattr(conflict, "TEST_TOKEN", core_client.token)
    connections: list[ClientConnection] = []
    connect = HomeAssistantWebSocketClient.connect

    async def record_connection(client: HomeAssistantWebSocketClient) -> bool:
        connected = await connect(client)
        if connected:
            assert client.websocket is not None
            connections.append(client.websocket)
        return connected

    monkeypatch.setattr(HomeAssistantWebSocketClient, "connect", record_connection)
    if entry_exists:
        await _enable_server_entry(core_client.base_url)
    else:
        with pytest.raises(HomeAssistantCommandError):
            await _enable_server_entry(core_client.base_url)
    (connection,) = connections
    assert connection.close_code is not None


async def test_transient_foreign_state_timeout_reaches_the_core_entity(
    hass: HomeAssistant,
    core_client: HomeAssistantClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    hass.states.async_set("sensor.foreign_dependency", "0.2.0")
    monkeypatch.setenv("no_proxy", "127.0.0.1,localhost,::1")
    monkeypatch.setitem(_HEADERS, "Authorization", f"Bearer {core_client.token}")
    send = requests.adapters.HTTPAdapter.send
    attempts = []

    def stall_once(adapter, request, **kwargs):
        attempts.append(request.url)
        if len(attempts) == 1:
            raise requests.ReadTimeout("initial state read stalled")
        return send(adapter, request, **kwargs)

    monkeypatch.setattr(requests.adapters.HTTPAdapter, "send", stall_once)
    state = await hass.async_add_executor_job(_foreign_state, core_client.base_url)

    assert state["state"] == "0.2.0"
    assert len(attempts) == 2


def test_transient_initialize_timeout_reaches_the_mcp_session(requests_mock) -> None:
    requests_mock.post(
        ANY,
        [
            {"exc": requests.ReadTimeout("initial handshake stalled")},
            {
                "json": {"jsonrpc": "2.0", "id": 1, "result": {}},
                "headers": {
                    "Content-Type": "application/json",
                    "Mcp-Session-Id": "ready",
                },
            },
            {"status_code": 202},
        ],
    )

    assert _wait_for_embedded("http://embedded.test") == "ready"

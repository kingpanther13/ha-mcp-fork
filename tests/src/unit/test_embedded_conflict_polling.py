"""The embedded conflict test polls Core and its webhook through transient timeouts."""

import sys
from pathlib import Path

import pytest
import requests
from homeassistant.core import HomeAssistant
from requests_mock import ANY

from ha_mcp.client.rest_client import HomeAssistantClient

# The E2E modules import their shared constants from the tests directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tests.src.e2e.workflows.embedded.test_embedded_dependency_conflict import (
    _HEADERS,
    _foreign_state,
    _wait_for_embedded,
)


async def test_transient_foreign_state_timeout_reaches_the_core_entity(
    hass: HomeAssistant,
    core_client: HomeAssistantClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    hass.states.async_set("sensor.foreign_dependency", "0.2.0")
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

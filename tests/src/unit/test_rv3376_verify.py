"""Review of #3376: run the behaviours the review findings describe, on real Core; print what comes back."""

from __future__ import annotations

import json

import pytest
from homeassistant.core import HomeAssistant

from ha_mcp.client.exceptions import (
    NO_ANSWER_ERRORS,
    HomeAssistantCommandError,
)
from ha_mcp.client.rest_client import HomeAssistantClient
from ha_mcp.client_error_responses import create_client_error_response
from ha_mcp.errors import ErrorCode, create_error_response
from ha_mcp.tools.helpers import ws_failure_code

pytestmark = pytest.mark.usefixtures("hass")


def show(label: str, value: object) -> None:
    print(f"\nRV3376 {label}: {json.dumps(value, default=repr, indent=1)}")


async def test_v1_no_verdict_render(core_client: HomeAssistantClient) -> None:
    message = {"type": "render_template", "template": "{{ 1 / 0 }}", "report_errors": False, "timeout": 1}
    try:
        await core_client.run_ws_command(message)
    except Exception as err:  # noqa: BLE001
        show("v1 type", type(err).__name__)
        show("v1 in NO_ANSWER_ERRORS", isinstance(err, NO_ANSWER_ERRORS))
        show("v1 structured", create_client_error_response(err))
        return
    show("v1", "no exception")


async def test_v2_failed_render_warnings(core_client: HomeAssistantClient) -> None:
    message = {"type": "render_template", "template": "{{ foo.bar }}{{ 1 / 0 }}", "report_errors": True}
    envelope = await core_client.send_websocket_message(message)
    show("v2 envelope", envelope)
    try:
        await core_client.run_ws_command(message)
    except HomeAssistantCommandError as err:
        show("v2 raised", {"code": err.code, "message": str(err), "attrs": {k: v for k, v in vars(err).items()}})


async def test_v3_reply_path_timeout_code(core_client: HomeAssistantClient) -> None:
    code = ws_failure_code({"error_code": "timeout"})
    show("v3 reply-path code", str(code))
    show("v3 default suggestions", create_error_response(code, "x").get("error", {}))


async def test_v4_hyphen_code_exception_path(hass: HomeAssistant, core_client: HomeAssistantClient) -> None:
    from homeassistant.setup import async_setup_component

    assert await async_setup_component(hass, "assist_pipeline", {})
    message = {"type": "assist_pipeline/run", "start_stage": "intent", "end_stage": "intent",
               "input": {"text": "hi"}, "pipeline": "nope"}
    envelope = await core_client.send_websocket_message(message)
    show("v4 envelope", envelope)
    try:
        await core_client.run_ws_command(message)
    except HomeAssistantCommandError as err:
        show("v4 exception-path", create_client_error_response(err))

"""Regression coverage for the request identity that authorizes a second frame."""

import pytest

from ha_mcp._vendor.fastmcp.exceptions import ToolError
from ha_mcp.policy.app_exchange import active_exchange, exchange_key
from ha_mcp.tools.addon_ws_exchange import WebSocketExchange, check_input


def test_approval_covers_the_app_route_and_both_literal_messages():
    opts = WebSocketExchange(subprotocol="updates", next_text="confirm")
    args = {
        "slug": "updates_app",
        "path": "/stream",
        "body": "init",
        "websocket": opts.model_dump(),
    }
    marker = active_exchange.set(exchange_key("ha_manage_app", args))
    try:
        check_input(opts, "updates_app", "/stream", None, "init")
        for field, value in (
            ("slug", "other_app"),
            ("path", "/elsewhere"),
            ("port", 8080),
            ("body", "other"),
        ):
            changed = {
                "slug": "updates_app",
                "path": "/stream",
                "port": None,
                "body": "init",
                field: value,
            }
            with pytest.raises(ToolError):
                check_input(opts, **changed)
        with pytest.raises(ToolError):
            check_input(
                opts.model_copy(update={"next_text": "other"}),
                "updates_app",
                "/stream",
                None,
                "init",
            )
    finally:
        active_exchange.reset(marker)
    with pytest.raises(ToolError):
        check_input(opts, "updates_app", "/stream", None, "init")

"""Bind the operator's decision to the exact outgoing WebSocket exchange."""

from contextvars import ContextVar
from typing import Any

from .approval_queue import compute_args_hash

active_exchange: ContextVar[str | None] = ContextVar("active_ws_exchange", default=None)


def exchange_key(name: str, args: dict[str, Any]) -> str | None:
    options = args.get("websocket")
    if (
        name != "ha_manage_app"
        or not isinstance(options, dict)
        or options.get("next_text") is None
    ):
        return None
    return compute_args_hash(
        {k: args.get(k) for k in ("slug", "path", "port", "body", "websocket")}
    )

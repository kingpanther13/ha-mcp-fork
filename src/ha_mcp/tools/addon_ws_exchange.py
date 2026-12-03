"""Options for a bounded exchange on the app's negotiated WebSocket protocol."""

from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator

from ha_mcp._vendor.websockets.headers import validate_subprotocols
from ha_mcp._vendor.websockets.typing import Subprotocol

from ..errors import create_validation_error
from ..policy.app_exchange import active_exchange, exchange_key
from .helpers import raise_tool_error


class WebSocketExchange(BaseModel):
    model_config = ConfigDict(extra="forbid")

    subprotocol: str = Field(description="WebSocket subprotocol required by the app.")
    next_text: str | None = Field(
        default=None,
        max_length=16384,
        description="Send one additional text message after the first app data frame. Requires an exact-call authorization in Tool Security Policies.",
    )

    @field_validator("subprotocol")
    @classmethod
    def valid_protocol(cls, value: str) -> str:
        validate_subprotocols([Subprotocol(value)])
        return value

    def report(self, collected: list[str]) -> dict[str, Any]:
        metadata: dict[str, Any] = {"websocket_subprotocol": self.subprotocol}
        if self.next_text is not None:
            metadata["next_text_sent"] = bool(collected)
        if not collected:
            metadata["hint"] = (
                "The endpoint selected the subprotocol, but no app data frame was collected. Confirm the app's protocol and initialization message."
            )
        return metadata


def check_input(
    exchange: WebSocketExchange | None,
    slug: str,
    path: str,
    port: int | None,
    body: Any,
) -> None:
    if exchange is None or exchange.next_text is None:
        return
    key = exchange_key(
        "ha_manage_app",
        {
            "slug": slug,
            "path": path,
            "port": port,
            "body": body,
            "websocket": exchange.model_dump(),
        },
    )
    if active_exchange.get() != key:
        raise_tool_error(
            create_validation_error(
                "Enable Tool Security Policies to authorize the additional WebSocket message.",
                parameter="websocket",
            )
        )

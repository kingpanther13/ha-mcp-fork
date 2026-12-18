"""Supervisor's release channel, read and set as the Updates page's Join beta /
Leave beta does: through Core's ``supervisor/api`` relay."""

from typing import Any

from ..errors import ErrorCode, create_error_response
from .component_api import UNKNOWN_COMMAND_CODE
from .helpers import (
    raise_tool_error,
)

_INFO = "/supervisor/info"


async def _supervisor(
    client: Any, endpoint: str, method: str = "GET", data: dict[str, Any] | None = None
) -> dict[str, Any]:
    from .app_supervisor_calls import _supervisor_api_call
    from .backup_snapshot import supervisor_refusal

    if (refusal := await supervisor_refusal(client, _INFO)) is not None:
        raise_tool_error(
            create_error_response(
                ErrorCode.RESOURCE_NOT_FOUND,
                refusal,
                context={"ha_error_code": UNKNOWN_COMMAND_CODE},
                suggestions=[
                    (
                        "Home Assistant registers supervisor/api only with its "
                        "Supervisor (hassio) integration: the release channel needs "
                        "Home Assistant OS or a Supervised installation"
                    )
                ],
            )
        )
    reply = await _supervisor_api_call(client, endpoint, method, data)
    result: dict[str, Any] = reply["result"]
    return result


async def supervisor_channel(client: Any) -> str:
    """The channel Supervisor reports."""
    info = await _supervisor(client, _INFO)
    return str(info["channel"])


async def set_supervisor_channel(client: Any, channel: str | None) -> dict[str, Any]:
    """Write ``channel`` as given (Supervisor validates it), reload, and return
    the channel Supervisor reports now and the one it reported before."""
    if channel is None:
        raise_tool_error(
            create_error_response(
                ErrorCode.VALIDATION_MISSING_PARAMETER,
                "'set_channel' requires channel.",
            )
        )
    before = await _supervisor(client, _INFO)
    await _supervisor(client, "/supervisor/options", "POST", {"channel": channel})
    await _supervisor(client, "/supervisor/reload", "POST")
    after = await _supervisor(client, _INFO)
    return {
        "success": True,
        "channel": after.get("channel"),
        "previous_channel": before.get("channel"),
    }

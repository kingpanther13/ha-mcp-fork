"""The gate that stands in when the tool security policies fail to load."""

import json
from typing import Any

from ha_mcp._vendor.fastmcp.exceptions import ToolError
from ha_mcp._vendor.fastmcp.server.middleware.middleware import (
    CallNext,
    MiddlewareContext,
)

from ..utils.result_warnings import add_result_warning, with_warning
from .middleware import PolicyMiddleware
from .model import Policy

FAILSAFE_WARNING = (
    "Tool Security Policies failed to load when HA-MCP started, so HA-MCP is in "
    "failsafe mode: every tool call needs the user's approval, and the user's own "
    "rules are not used. Tell the user. The HA-MCP log has the error."
)


def approve_nothing(policy: Policy) -> Policy:
    """``policy`` with an empty allow list, under which every call needs approval."""
    return policy.model_copy(update={"rule_effect": "allow", "rules": []})


class FailsafePolicyMiddleware(PolicyMiddleware):
    """Hold every call for approval, and say why in each response."""

    async def on_call_tool(
        self, context: MiddlewareContext, call_next: CallNext
    ) -> Any:
        if not self._is_enabled():
            return await call_next(context)
        try:
            result = await super().on_call_tool(context, call_next)
        except ToolError as err:
            raise ToolError(_warned(str(err)), log_level=err.log_level) from err
        add_result_warning(result, FAILSAFE_WARNING)
        return result


def _warned(error: str) -> str:
    try:
        body = json.loads(error)
    except json.JSONDecodeError:
        body = None
    if not isinstance(body, dict):
        return f"{error} {FAILSAFE_WARNING}"
    return json.dumps(with_warning(body, FAILSAFE_WARNING), indent=2)

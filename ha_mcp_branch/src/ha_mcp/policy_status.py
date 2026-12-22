"""Whether tool security policies are in force, readable without the policy package.

The gate is wired into every server and reads the switch on each call, so it is
missing only where the policy package failed to load.
"""

from typing import Any

from .config import get_global_settings

POLICIES_FLAG = "enable_tool_security_policies"


def policies_loaded(server: Any) -> bool:
    """Whether the server's approval gate is wired."""
    return getattr(server, "approval_queue", None) is not None


def policies_enabled() -> bool:
    """Whether the switch is on."""
    return get_global_settings().enable_tool_security_policies


def policies_live(server: Any) -> bool:
    """Whether calls are checked against the policy right now."""
    return policies_enabled() and policies_loaded(server)

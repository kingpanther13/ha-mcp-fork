"""Build the gate every tool call goes through, for one server."""

import logging
from functools import partial
from typing import TYPE_CHECKING, NamedTuple

from ..policy_status import policies_enabled
from ..utils.data_paths import get_data_dir
from .approval_queue import ApprovalQueue
from .failsafe import FailsafePolicyMiddleware, approve_nothing
from .middleware import PolicyMiddleware
from .model import Policy
from .persistence import load_policy

if TYPE_CHECKING:
    from ..server import HomeAssistantSmartMCPServer
    from .decisions import ApprovalResponseListener

logger = logging.getLogger(__name__)


class PolicyGate(NamedTuple):
    """The gate and what the server's other parts share with it."""

    middleware: PolicyMiddleware
    queue: ApprovalQueue
    # None in failsafe mode: the policies failed to load.
    listener: ApprovalResponseListener | None


def build_policy_gate(server: HomeAssistantSmartMCPServer) -> PolicyGate:
    """The gate for ``server``, which asks for the switch on every call.

    The queue and the gate itself are not guarded: a server without them would
    run every call, so it must not start. Should the rest fail to load, the gate
    holds every call for approval instead of using the stored rules.
    """
    data_dir = get_data_dir()
    queue = ApprovalQueue()

    def policy_provider() -> Policy:
        # Re-read from disk each call so UI edits via PUT /api/policy/config
        # take effect immediately. The file is tiny; the cost is negligible
        # relative to the network/HA roundtrip of a gated tool call.
        return load_policy(data_dir)

    try:
        from .decisions import ApprovalResponseListener
        from .server_channels import approval_ws_client, emit_approval_result_as

        # Reads the same policy file as the middleware, so the toggle that opens
        # this channel is the one the user flips in the settings UI, with no
        # restart in between.
        listener = ApprovalResponseListener(
            policy_provider=policy_provider,
            queue=queue,
            data_dir=data_dir,
            get_ws_client=partial(approval_ws_client, server),
            emit_result=partial(emit_approval_result_as, server),
        )
    except Exception:
        logger.exception(
            "Tool Security Policies failed to load. While the feature is on, "
            "HA-MCP is in FAILSAFE MODE: every tool call needs approval, and the "
            "stored rules are not used."
        )
        failsafe = FailsafePolicyMiddleware(
            policy_provider=lambda: approve_nothing(policy_provider()),
            queue=queue,
            is_enabled=policies_enabled,
            get_client=lambda: server.client,
        )
        return PolicyGate(failsafe, queue, None)
    return PolicyGate(
        PolicyMiddleware(
            policy_provider=policy_provider,
            queue=queue,
            is_enabled=policies_enabled,
            get_client=lambda: server.client,
            ensure_decisions_listener=listener.ensure_subscribed,
        ),
        queue,
        listener,
    )

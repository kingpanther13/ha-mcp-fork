"""The errors a flow step call raises, on either route.

Each carries what Home Assistant answered: its refusal, the form it returned
with ``errors``, or the abort that ended the flow. The flow stays open unless
Home Assistant ended it.
"""

from enum import StrEnum
from typing import Any, NoReturn

from ..client.rest_client import HomeAssistantAPIError
from ..errors import ErrorCode, create_error_response
from ..redaction import redact_flow_schema, redaction_enabled
from .component_api import COMPONENT_INSTALL_HINT
from .flow_target import FlowTarget
from .helpers import raise_tool_error


class ReconfigureStatus(StrEnum):
    """How far a write through a flow got. Everything from ``APPLIED_*`` on
    means Home Assistant committed the change, or may have, so a caller must
    not blindly retry those."""

    #: The flow was aborted before any value reached Home Assistant.
    FLOW_ABORTED_BEFORE_APPLY = "flow_aborted_before_apply"
    #: Home Assistant rejected the change; nothing was committed.
    APPLY_FAILED = "apply_failed"
    #: Committed, but the flow never consumed every supplied value.
    APPLIED_BUT_INCOMPLETE = "applied_but_incomplete"
    #: Committed, and the entry reloaded cleanly.
    APPLIED_AND_VERIFIED = "applied_and_verified"
    #: Maybe committed: the answer was lost.
    APPLIED_BUT_UNVERIFIED = "applied_but_unverified"


def _parse_flow_api_error(api_error: HomeAssistantAPIError) -> dict[str, Any]:
    """Core's REST refusal of a flow call: ``message`` (its ``message`` text and
    any ``description_placeholders``, else the client's error text),
    ``field_errors`` (its ``errors`` map) and ``raw`` (the body)."""
    body = api_error.response_data or {}
    field_errors: dict[str, Any] = {}
    message_parts: list[str] = []
    if isinstance(body, dict):
        errors_field = body.get("errors")
        if isinstance(errors_field, dict):
            field_errors = {k: v for k, v in errors_field.items() if isinstance(k, str)}
        msg = body.get("message")
        if isinstance(msg, str) and msg.strip():
            message_parts.append(msg.strip())
        placeholders = body.get("description_placeholders")
        if isinstance(placeholders, dict):
            message_parts.extend(
                f"{key}: {val.strip()}"
                for key, val in placeholders.items()
                if isinstance(val, str) and val.strip()
            )
    if not message_parts:
        message_parts.append(str(api_error))
    return {
        "message": " | ".join(dict.fromkeys(message_parts)),
        "field_errors": field_errors,
        "raw": body if isinstance(body, dict) else None,
    }


FLOW_STILL_OPEN = (
    "The flow is still open: answer the step again with flow_id, giving the "
    "whole answer (nothing from the rejected one is kept), or end it with "
    "flow_id and abort=True."
)


def redacted_step(step: dict[str, Any]) -> dict[str, Any]:
    """``step`` with its form's stored secrets redacted under redact_secrets:
    the form carries the persisted values as suggested values (#2157)."""
    if not redaction_enabled():
        return step
    return {
        **step,
        **{
            key: redact_flow_schema(step[key])
            for key in ("fields", "data_schema")
            if isinstance(step.get(key), list)
        },
    }


def raise_core_refusal(
    message: str,
    error: dict[str, Any],
    flow_id: str | None,
    *,
    code: ErrorCode = ErrorCode.SERVICE_CALL_FAILED,
) -> NoReturn:
    """Core refused the call: its text leads, its error data rides along."""
    raise_tool_error(
        create_error_response(
            code,
            message,
            suggestions=[FLOW_STILL_OPEN] if flow_id else None,
            context={"flow_id": flow_id, "core_error": error},
        )
    )


def raise_rejected_answer(flow_id: str, step: dict[str, Any]) -> NoReturn:
    """The form came back with ``errors`` right after it was answered."""
    raise_tool_error(
        create_error_response(
            ErrorCode.VALIDATION_INVALID_PARAMETER,
            "Home Assistant rejected the answer",
            suggestions=[FLOW_STILL_OPEN],
            context={
                "flow_id": flow_id,
                "errors": step.get("errors"),
                "step": redacted_step(step),
            },
        )
    )


def raise_flow_abort(step: dict[str, Any]) -> NoReturn:
    """The flow ended in an abort that failed the call."""
    reason, description = step.get("reason"), step.get("description")
    raise_tool_error(
        create_error_response(
            ErrorCode.SERVICE_CALL_FAILED,
            f"Home Assistant ended the flow: {description or reason}",
            context={"reason": reason, "description": description, "step": step},
        )
    )


def raise_not_opened(target: FlowTarget, flow_id: str, *, unreadable: bool) -> NoReturn:
    """A flow_id continues or ends only the flow of the call's target."""
    hint = (
        " Home Assistant does not say what this flow was opened for without "
        f"the ha_mcp_tools component, unless it lists it among the flows no "
        f"user started. {COMPONENT_INSTALL_HINT}"
        if unreadable
        else ""
    )
    raise_tool_error(
        create_error_response(
            ErrorCode.VALIDATION_INVALID_PARAMETER,
            f"Flow {flow_id!r} was not opened as the {target.kind} flow of this "
            "call's target. Nothing was sent to the flow",
            suggestions=["Start the flow again without flow_id." + hint],
            context={"flow_id": flow_id, "flow_kind": target.kind},
        )
    )


def raise_no_answer(
    cause: BaseException, *, flow_id: str | None, submitted: dict[str, Any]
) -> NoReturn:
    """A start or an answer whose reply was lost: it may have been applied."""
    raise_tool_error(
        create_error_response(
            ErrorCode.TIMEOUT_OPERATION
            if isinstance(cause, TimeoutError)
            else ErrorCode.SERVICE_CALL_FAILED,
            "The flow call got no answer from Home Assistant "
            f"({type(cause).__name__}); the change may have been applied",
            suggestions=[
                "Do not retry automatically: a retry can create a duplicate "
                "entry or repeat the change. Check Home Assistant first."
            ],
            context={
                "flow_id": flow_id,
                "status": ReconfigureStatus.APPLIED_BUT_UNVERIFIED,
                "submitted_keys": sorted(submitted),
            },
        )
    )

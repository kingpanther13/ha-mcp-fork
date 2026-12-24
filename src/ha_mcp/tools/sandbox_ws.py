"""The reply Code Mode's ``ws_send`` gives sandbox code."""

from typing import Any

from ..client.exceptions import (
    HomeAssistantCommandError,
    TemplateRenderError,
    TemplateRenderTimeout,
)


async def sandbox_ws_reply(client: Any, message: dict[str, Any]) -> dict[str, Any]:
    """Core's answer to ``message`` as ``{"success": True, "result": ...}``, its
    refusal as ``{"success": False, "error": ..., "error_code": ...}``.

    Sandbox code has no exceptions to catch, so it reads a flag. A render
    keeps its template, listeners and warnings beside the result. A message
    that cannot be encoded is a failure too; no answer raises.
    """
    render = message.get("type") == "render_template"
    kept = {"template": message.get("template")} if render else {}
    try:
        result = await client.run_ws_command(message)
    except (HomeAssistantCommandError, TemplateRenderTimeout) as failure:
        reply = {"success": False, "error": str(failure), **kept}
        if isinstance(failure, HomeAssistantCommandError):
            reply |= failure.refusal_fields()
        else:
            reply["no_verdict"] = True
        if isinstance(failure, (TemplateRenderError, TemplateRenderTimeout)):
            reply |= {"warnings": failure.warnings} if failure.warnings else {}
        return reply
    except (TypeError, ValueError) as unencodable:
        reply = {"success": False, "error": str(unencodable), **kept}
        return reply | {"error_code": None}
    if render:
        return {"success": True, **kept, **result}
    # Core answers a ping with a pong, which has no result.
    return result if message.get("type") == "ping" else _answered(result)


def _answered(result: Any) -> dict[str, Any]:
    return {"success": True, "result": result}

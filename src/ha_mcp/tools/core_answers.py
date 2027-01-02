"""Home Assistant's answer to a write, as a tool returns it."""

from typing import Any


def answer_fields(answer: Any, read_with: str) -> dict[str, Any]:
    """Core's ``answer`` as ``result``, as sent. Core answers many writes with
    null, which says only that it did not refuse; then a hint names the read
    that shows what it holds now."""
    if answer is not None:
        return {"result": answer}
    return {
        "result": None,
        "hint": "HA-MCP hint: Home Assistant accepted this and answered with no "
        f"details; {read_with} shows what it holds now.",
    }

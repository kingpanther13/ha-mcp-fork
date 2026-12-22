"""Add a top-level warning to a finished tool result."""

import json
from typing import Any


def with_warning(body: dict[str, Any], warning: str) -> dict[str, Any]:
    """``body`` with ``warning`` in its ``warnings``, once."""
    warnings = body.get("warnings") or []
    if warning in warnings:
        return body
    return {**body, "warnings": [*warnings, warning]}


def add_result_warning(result: Any, warning: str) -> None:
    """Add ``warning`` to both representations of ``result``: the structured
    content and the JSON text a client without it reads."""
    structured = getattr(result, "structured_content", None)
    if isinstance(structured, dict):
        result.structured_content = with_warning(structured, warning)
    for block in getattr(result, "content", None) or []:
        text = getattr(block, "text", None)
        if not isinstance(text, str):
            continue
        try:
            parsed = json.loads(text)
        except json.JSONDecodeError:
            continue
        if isinstance(parsed, dict):
            block.text = json.dumps(with_warning(parsed, warning))

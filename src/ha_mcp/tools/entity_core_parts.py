"""What ha_get_entity adds from Core's own tools for one entity: its details
(``config__get_entity_details``), a vacuum's rooms (``vacuum__get_segments``)
and what is related to it (``search__get_related``)."""

from __future__ import annotations

from collections.abc import Awaitable
from typing import Annotated, Any, Literal, NamedTuple

from pydantic import Field

from ha_mcp._vendor.fastmcp.exceptions import ToolError

from ..errors import ErrorCode
from .coercion import JSON_STRING_COERCION
from .core_reads import CoreCall, ask_core_tools
from .helpers import extract_tool_error_message, tool_error_code
from .related_items import related_call, unavailable
from .response_helpers import warn_ignored

EntityPart = Literal["details", "vacuum_segments"]
IncludeParts = Annotated[
    list[EntityPart] | None,
    JSON_STRING_COERCION,
    Field(
        description=(
            "Add for one entity: 'details' (why it is unavailable: its state, its "
            "device, the config entries behind them with state and error reason, "
            "and their open repairs); 'vacuum_segments' (the rooms a vacuum can "
            "clean and the areas mapped to them, which "
            "ha_set_entity(vacuum_areas=...) sets)."
        ),
        default=None,
    ),
]
_TOOLS: dict[EntityPart, str] = {
    "details": "config__get_entity_details",
    "vacuum_segments": "vacuum__get_segments",
}


class CoreParts(NamedTuple):
    """The caller's request for them."""

    include: list[EntityPart] | None
    related_type: str | None
    related_offset: int

    def calls(self, entity_id: str) -> dict[str, CoreCall]:
        calls: dict[str, CoreCall] = {
            part: CoreCall(_TOOLS[part], {"entity_id": entity_id})
            for part in self.include or []
        }
        if self.related_type is not None:
            calls["related_items"] = related_call(
                "entity", entity_id, self.related_type, self.related_offset
            )
        return calls


async def with_core_parts(
    client: Any,
    read: Awaitable[dict[str, Any]],
    entity_id: str | list[str] | None,
    parts: CoreParts,
) -> dict[str, Any]:
    """``read``'s response with the parts asked for beside it.

    Core also has details of an entity without a registry entry, and finds what
    still uses one that is gone, so a refused lookup of a single entity fails the
    call only when Core has nothing either.
    """
    if not parts.include and parts.related_type is None:
        return await read
    refused: ToolError | None = None
    try:
        response = await read
    except ToolError as err:
        if (
            not isinstance(entity_id, str)
            or tool_error_code(err) != ErrorCode.ENTITY_NOT_FOUND
        ):
            raise
        refused = err
        response = {"success": True, "entity_id": entity_id, "entity_entry": None}
        response["warnings"] = [extract_tool_error_message(err)]
    found = [
        row["entity_id"]
        for row in response.get("entity_entries", [response])
        if "entity_id" in row
    ]
    if len(found) != 1:
        warn_ignored(response, ["include, related_type"], "they take one entity")
        return response
    answers = await ask_core_tools(client, parts.calls(found[0]))
    if refused and all(answer.data is None for answer in answers.values()):
        raise refused
    for key, answer in answers.items():
        if answer.data is not None:
            response[key] = answer.data
        else:
            response.setdefault("warnings", []).append(unavailable(key, answer.problem))
    return response

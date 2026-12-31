"""Read and edit one dashboard view with Core's own dashboard tools.

Core gives each view a ``config_version`` and refuses to replace or delete a
view that no longer has it, whatever happened to the other views.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import dataclass
from typing import Annotated, Any, Literal

from pydantic import Field

from .component_advice import raise_component_unusable
from .component_api import ask_core_tool, get_component_caps
from .component_dashboard_edit import edit_view_via_component
from .dashboard_list_checks import reject_malformed_view_lists
from .response_helpers import warn_ignored

ReadViewIndexParam = Annotated[
    int | None,
    Field(
        description="Get mode: Home Assistant's overview of the dashboard's views "
        "(index, title, path, card counts, config_version) with the full config "
        "of the view at this index (from 0) in view_config. Needs the "
        "ha_mcp_tools component and Home Assistant 2027.1."
    ),
]
ViewActionParam = Annotated[
    Literal["save", "delete"] | None,
    Field(
        description="Edit one view, whatever changed in the others. 'save' (the "
        "default with view_index) replaces the view at view_index, or without "
        "it adds config as the last view; 'delete' removes the view at "
        "view_index. Needs the ha_mcp_tools component and Home Assistant 2027.1."
    ),
]
ViewIndexParam = Annotated[
    int | None,
    Field(
        description="Index of the view to edit, from "
        "ha_config_get_dashboard(view_index=...). config is then that view's "
        "full config, and python_transform's `config` is that view."
    ),
]
ConfigVersionParam = Annotated[
    str | None,
    Field(
        description="The view's config_version from the same read; required with "
        "view_index, in place of config_hash."
    ),
]


@dataclass(frozen=True, slots=True)
class ViewEdit:
    """The parameters that make a dashboard write an edit of one view."""

    action: Literal["save", "delete"] | None
    index: int | None
    config_version: str | None

    @property
    def asked(self) -> bool:
        return (self.action, self.index, self.config_version) != (None, None, None)

    def core_args(self, url_path: str) -> dict[str, Any]:
        """The given parameters under the names Core's tools use."""
        args = {
            "url_path": url_path,
            "view": self.index,
            "config_version": self.config_version,
        }
        return {name: value for name, value in args.items() if value is not None}


def note_view_index_ignored(
    result: dict[str, Any], view_index: int | None
) -> dict[str, Any]:
    """``result`` of a list or a search, which read no view by its index."""
    if view_index is not None:
        warn_ignored(result, ["view_index"], "a list or a search reads no single view")
    return result


async def read_dashboard_view(
    client: Any, url_path: str | None, view_index: int
) -> dict[str, Any]:
    """Core's overview of the dashboard's views, with one view's config."""
    core_path = "lovelace" if url_path in (None, "default") else url_path
    answer = await ask_core_tool(
        client,
        "lovelace__get_dashboard_config",
        {"url_path": core_path, "view": view_index},
        "Failed to read the dashboard view",
        [
            "Use ha_config_get_dashboard(list_only=True) to see available dashboards",
            (
                "Reading one view needs Home Assistant 2027.1 or newer; without "
                "view_index the whole dashboard is returned"
            ),
        ],
    )
    if answer is None:
        raise_component_unusable(
            await get_component_caps(client), "one view cannot be read with its version"
        )
    return answer


async def edit_dashboard_view(
    client: Any,
    url_path: str,
    edit: ViewEdit,
    config: dict[str, Any] | None,
    transform: Callable[[dict[str, Any]], dict[str, Any]] | None,
) -> dict[str, Any]:
    """Add, replace, transform or delete one view; the component's reply.

    Which parameters a view edit needs, and whether the view is still the one
    the caller read, is Core's to say: its tools refuse in their own words. A
    transform with no view to read sends none, which Core refuses as well.
    """
    args = edit.core_args(url_path)
    if edit.action == "delete":
        return await edit_view_via_component(client, url_path, "delete", args)
    source: Literal["config", "python_transform"] = "config"
    if transform is not None:
        source, config = "python_transform", None
        if edit.index is not None:
            read = await read_dashboard_view(client, url_path, edit.index)
            if (view := read.get("view_config")) is not None:
                config = transform(view)
    if config is not None:
        reject_malformed_view_lists(config, url_path, source=source)
        args["view_config"] = json.dumps(config)
    return await edit_view_via_component(client, url_path, "save", args)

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
from .dashboard_edit_errors import raise_dashboard_edit_error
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


def check_view_call(
    url_path: str, edit: ViewEdit, *, transforms: bool, other: dict[str, Any]
) -> None:
    """Refuse a view edit that also asks for something it does not do, or that
    Core would take for a new view."""
    given = [name for name, value in other.items() if value is not None]
    if given:
        problem = f"An edit of one view does not take {', '.join(given)}"
    elif transforms and None in (edit.index, edit.config_version):
        problem = "python_transform on a view needs view_index and config_version"
    elif edit.index is None and edit.config_version is not None:
        problem = "config_version needs the view_index of its view"
    else:
        return
    raise_dashboard_edit_error(
        url_path, "view_parameters", problem, False, f"{edit.action or 'save'}_view"
    )


async def edit_dashboard_view(
    client: Any,
    url_path: str,
    edit: ViewEdit,
    config: dict[str, Any] | None,
    transform: Callable[[dict[str, Any]], dict[str, Any]] | None,
) -> dict[str, Any]:
    """Add, replace, transform or delete one view; the component's reply."""
    args = edit.core_args(url_path)
    if edit.action == "delete":
        return await edit_view_via_component(client, url_path, "delete", args)
    source: Literal["config", "python_transform"] = "config"
    if transform is not None:
        source = "python_transform"
        config = transform(await _view_to_transform(client, url_path, edit))
    if config is not None:
        reject_malformed_view_lists(config, url_path, source=source)
        args["view_config"] = json.dumps(config)
    return await edit_view_via_component(client, url_path, "save", args)


async def _view_to_transform(
    client: Any, url_path: str, edit: ViewEdit
) -> dict[str, Any]:
    """The view the caller read. A transform written for another version of it
    must not run, even where Core would accept the version by the time of the save."""
    assert edit.index is not None  # check_view_call
    answer = await read_dashboard_view(client, url_path, edit.index)
    if "view_config" not in answer:
        raise_dashboard_edit_error(
            url_path, "not_found", "Dashboard has no saved config", False, "save_view"
        )
    if answer["views"][edit.index]["config_version"] != edit.config_version:
        raise_dashboard_edit_error(
            url_path,
            "view_conflict",
            f"View {edit.index} modified since last read (conflict)",
            False,
            "save_view",
        )
    view: dict[str, Any] = answer["view_config"]
    return view

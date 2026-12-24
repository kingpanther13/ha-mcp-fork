"""Scene reads Core's API does not serve.

``ha_mcp_tools/scene_config`` returns what Core's own ``scene__get_config`` tool
answers for a loaded scene, with ``secrets.yaml`` values redacted.
``ha_mcp_tools/scene_ignored_domains`` returns the scene editor's ignored domains.

The scene editor leaves entities of these domains out of a picked device's
entities and out of its entity picker. The list exists only in the frontend
(``SCENE_IGNORED_DOMAINS`` in ``src/data/scene.ts``), so it is read from the
installed build: that file's module exports exactly one array, this one.
Anything else refuses the command rather than guess.
"""

from __future__ import annotations

import asyncio
from typing import TYPE_CHECKING, Any

import voluptuous as vol
from homeassistant.exceptions import HomeAssistantError

from . import card_definitions as cd
from .component_command import ComponentCommand
from .config_file_items import _files
from .core_tool import call_core_tool
from .loaded_config import _secret_values
from .websocket_api.secrets import _scrub_secret_values

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant

    from .frontend_build import FrontendBuild

_SOURCE = "src/data/scene.ts"


def read_ignored_domains(build: FrontendBuild) -> list[str] | None:
    """``SCENE_IGNORED_DOMAINS`` of ``build``, or ``None`` unless the module
    of its source file exports exactly one array."""
    module_id = build.module_at(_SOURCE)
    if module_id is None:
        return None
    name = build.export_where(module_id, lambda d: d.startswith("["))
    if name is None:
        return None
    domains: list[str] = build.run_export(module_id, name)
    return domains


async def _scene_ignored_domains(
    hass: HomeAssistant, msg: dict[str, Any]
) -> dict[str, Any]:
    async with asyncio.timeout(cd.CARD_WORK_SECONDS):
        build = await cd.async_frontend_build(hass)
        domains = await hass.async_add_executor_job(read_ignored_domains, build)
    if domains is None:
        # A refused read is a missing component to the server: an update
        # that reads the frontend's new layout is the fix.
        raise HomeAssistantError(
            "The installed frontend holds no single list of the scene "
            "editor's ignored domains"
        )
    return {"domains": domains}


async def _scene_config(hass: HomeAssistant, msg: dict[str, Any]) -> dict[str, Any]:
    """``{config}``, or ``{refusal}`` in Core's words."""
    from homeassistant.components.scene import DATA_COMPONENT

    ok, answer = await call_core_tool(
        hass,
        msg["ha_mcp_context"],
        "scene__get_config",
        {"entity_id": msg["entity_id"]},
    )
    if not ok:
        return {"refusal": answer.get("error_text") or answer["error"]}
    # Core resolves a !secret from the secrets.yaml nearest the file naming it;
    # the attributes of the loaded states still know theirs.
    scene: Any = hass.data[DATA_COMPONENT].get_entity(answer["entity_id"])
    loaded = [state.attributes for state in scene.scene_config.states.values()]
    secrets, unread = await _secret_values(hass, _files(loaded))
    if unread:
        raise HomeAssistantError(
            "secrets.yaml could not be read to redact its values from the scene"
        )
    return {"config": _scrub_secret_values(answer["config"], secrets)}


COMMANDS: tuple[ComponentCommand, ...] = (
    ComponentCommand(
        name="scene_config",
        schema={vol.Required("entity_id"): str},
        handler=_scene_config,
    ),
    ComponentCommand(
        name="scene_ignored_domains",
        schema={},
        handler=_scene_ignored_domains,
    ),
)

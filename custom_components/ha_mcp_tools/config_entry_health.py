"""Config entry health, for ``ha_mcp_tools/config_entry_health``.

From Home Assistant 2026.12 an integration entry's health dialog rates its
state, its enabled entities that are unavailable, its Repairs issues, its log
errors and warnings, the flows that need attention and its setup time. Only
the frontend computes that (``src/data/config_entry_health.ts``), so the
installed frontend's own function runs here. The Repairs issues, system log,
flows in progress and setup times arrive as Core's WebSocket commands return
them; the entry, its entity registry rows, their states and the integration's
loggers are read here, serialized as Core serializes them.
"""

from __future__ import annotations

import asyncio
import json
import re
from typing import TYPE_CHECKING, Any

from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.json import json_bytes
from homeassistant.loader import IntegrationNotFound, async_get_integration

from . import card_definitions as cd

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant

    from .frontend_build import FrontendBuild

WS_CONFIG_ENTRY_HEALTH = "ha_mcp_tools/config_entry_health"
CAPABILITY = "config_entry_health"
# The module that holds the health function: its attention sources and its
# entry state ratings. The function is the module's one export, defined inline
# in its export map (``.d(exports,{},{m:(entry,...)=>{...}})``).
_MARKERS = ('["reauth","reconfigure"]', 'migration_error:"error"')
_INLINE_EXPORT = re.compile(r"\.d\([\w$]+,\{[^}]*\},\{([\w$]+):\(")
_NOT_FOUND = "The installed frontend's config entry health was not found"


def _export(build: FrontendBuild) -> tuple[str, str] | None:
    module_id = build.module_containing(*_MARKERS)
    if module_id is None:
        return None
    names = _INLINE_EXPORT.findall(build.module_body(module_id))
    if len(names) != 1:
        # The frontend changed its layout; a component update reads it.
        raise HomeAssistantError(_NOT_FOUND)
    return module_id, names[0]


def _rate(
    build: FrontendBuild, entries: list[dict[str, Any]], shared: dict[str, Any]
) -> dict[str, Any]:
    located = _export(build)
    if located is None:
        return {
            "status": "unavailable",
            "reason": "The installed frontend rates no config entry health "
            "(the integration health dialog arrives with Home Assistant 2026.12).",
        }
    module_id, name = located
    return {
        "status": "available",
        "entries": [
            {
                "entry_id": entry["entry"]["entry_id"],
                "domain": entry["entry"]["domain"],
                "title": entry["entry"]["title"],
                "health": build.run_export(
                    module_id,
                    name,
                    entry["entry"],
                    entry["entities"],
                    entry["states"],
                    shared["issues"],
                    shared["log"],
                    shared["flows"],
                    shared["setups"],
                    entry["loggers"],
                ),
            }
            for entry in entries
        ],
    }


async def _entry_inputs(hass: HomeAssistant, entry: ConfigEntry) -> dict[str, Any]:
    """What the dialog reads for ``entry``, besides the shared Core answers."""
    rows = er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)
    try:
        loggers = (await async_get_integration(hass, entry.domain)).loggers or []
    except IntegrationNotFound:
        loggers = []
    return {
        "entry": json.loads(json_bytes(entry.as_json_fragment)),
        "entities": [json.loads(row.partial_json_repr or b"{}") for row in rows],
        "states": {
            row.entity_id: json.loads(state.as_dict_json)
            for row in rows
            if (state := hass.states.get(row.entity_id)) is not None
        },
        "loggers": list(loggers),
    }


def command_specs(vol: Any) -> list[tuple[dict[Any, Any], Any, Any]]:
    """The (schema, handler, async prep) row websocket_api registers."""

    async def prep(hass: HomeAssistant, msg: dict[str, Any]) -> dict[str, Any]:
        if entry_id := msg.get("entry_id"):
            entry = hass.config_entries.async_get_entry(entry_id)
            if entry is None:
                raise HomeAssistantError(f"Config entry not found: {entry_id}")
            entries = [entry]
        else:
            entries = hass.config_entries.async_entries()
        async with asyncio.timeout(cd.CARD_WORK_SECONDS):
            build = await cd.async_get_definitions(hass, timeout=15)
            if build is None:
                raise HomeAssistantError(
                    "The installed frontend's code could not be loaded"
                )
            inputs = [await _entry_inputs(hass, entry) for entry in entries]
            shared = {key: msg[key] for key in ("issues", "log", "flows", "setups")}
            result: dict[str, Any] = await hass.async_add_executor_job(
                _rate, build, inputs, shared
            )
        return {"result": result}

    def do_config_entry_health(
        hass: HomeAssistant, msg: dict[str, Any], *, result: dict[str, Any]
    ) -> dict[str, Any]:
        return result

    return [
        (
            {
                vol.Required("type"): WS_CONFIG_ENTRY_HEALTH,
                vol.Optional("entry_id"): str,
                vol.Required("issues"): list,
                vol.Required("log"): list,
                vol.Required("flows"): list,
                vol.Required("setups"): list,
            },
            do_config_entry_health,
            prep,
        )
    ]

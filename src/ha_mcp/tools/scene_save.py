"""The config write of ``ha_config_set_scene``: save, reload, new hash."""

from __future__ import annotations

from typing import Any

from ..client.rest_client import HomeAssistantError
from .component_api import component_absent
from .config_write_helpers import config_reload_waiter
from .helpers import read_or_warn, step_error
from .scene_checks import not_one_scene_warnings
from .stored_items import read_stored, save_stored


async def _save_over_rest(
    client: Any, config: dict[str, Any], scene_id: str, key: str, activate: bool
) -> tuple[dict[str, Any], bool]:
    async with config_reload_waiter(
        client, "scene_reloaded", enabled=activate
    ) as wait_for_reload:
        result: dict[str, Any] = await client.upsert_scene_config(
            config, scene_id, resolved_id=key
        )
        reloaded = await wait_for_reload()
    warnings: list[str] = []
    # With the component, Core's scene schema refused such a body unwritten.
    if component_absent(client):
        warnings += not_one_scene_warnings(config, key)
    stored = await read_or_warn(
        read_stored(client, "scene", key),
        None,
        warnings,
        "the saved scene",
        after_write=True,
    )
    result["config_hash"] = stored.version if stored else None
    if warnings:
        result["warnings"] = warnings
    return result, bool(reloaded)


async def save_scene(
    client: Any,
    config: dict[str, Any],
    scene_id: str,
    key: str,
    version: str | None,
    activate: bool,
) -> tuple[dict[str, Any], bool]:
    """Save ``config`` under ``key``, over ``version`` alone when one is given,
    through Core's editor or else its REST API. ``scene_id`` names a scene
    without a name.

    Returns the result and whether to activate the scene: before the reload the
    save started, it would still set its previous states, so without that
    reload's end the scenes are reloaded here.
    """
    config.setdefault("name", scene_id.removeprefix("scene."))
    saved = await save_stored(client, "scene", key, config, version)
    if saved is None:
        result, reloaded = await _save_over_rest(
            client, config, scene_id, key, activate
        )
    else:
        result = {"scene_id": key, "config_hash": saved.version}
        reloaded = saved.reloaded
    if activate and not reloaded:
        try:
            await client.call_service("scene", "reload")
        except HomeAssistantError as e:
            result["activated"] = activate = False
            result["activation_error"] = step_error(e)
    return result, activate

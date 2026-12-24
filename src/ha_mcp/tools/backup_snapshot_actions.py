"""The ``scope="snapshot"`` actions of ``ha_manage_backup``, and Home
Assistant's backup settings among them.

The Backups settings page reads the automatic-backup settings with
``backup/config/info`` and the backup locations with ``backup/agents/info``,
and writes the settings with ``backup/config/update``. With a Supervisor, the
location a backup goes to by default is Supervisor's ``default_backup_mount``
(``/mounts``). Each is sent as given and answered in Home Assistant's words.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from ha_mcp._vendor.fastmcp.exceptions import ToolError

from ..client.rest_client import HomeAssistantClient, HomeAssistantConnectionError
from ..errors import ErrorCode, create_error_response
from .backup_access import refuse_retention_change, require_backup_param
from .backup_snapshot import (
    create_backup,
    delete_backup,
    list_backups,
    supervisor_refusal,
)
from .backup_snapshot_restore import restore_backup
from .backup_update_settings import (
    add_update_backup_settings,
    configure_update_backup_settings,
    send_settings,
)
from .core_contract import integration_commands
from .helpers import (
    core_error_message,
    extract_structured_error_reason,
    raise_core_refusal,
    raise_tool_error,
    structured_error_body,
)
from .util_helpers import redacted_values_refusal

if TYPE_CHECKING:
    from ha_mcp._vendor.fastmcp import Context

# The part of each answer that holds what the command is named for.
_CORE_ANSWERS = {"backup/config/info": "config", "backup/agents/info": "agents"}


async def _add_core_answer(
    client: HomeAssistantClient, result: dict[str, Any], key: str, command: str
) -> None:
    """Put the one part of Core's answer to ``command`` in ``result`` as
    ``key``, or a warning with Core's refusal."""
    part = _CORE_ANSWERS[command]
    try:
        reply = await client.send_websocket_message({"type": command})
    except HomeAssistantConnectionError as err:
        refusal = str(err)
    else:
        if reply.get("success"):
            result[key] = (reply.get("result") or {}).get(part)
            return
        refusal = core_error_message(reply.get("error", ""))
    warnings = result.setdefault("warnings", [])
    warnings.append(f"Home Assistant did not answer {command} ({refusal})")


async def _add_default_mount(
    client: HomeAssistantClient, result: dict[str, Any]
) -> bool:
    """Put Supervisor's default backup location in ``result``, None for its own
    local storage; whether Home Assistant has a Supervisor that answered."""
    from .app_supervisor_calls import _supervisor_api_call

    try:
        if await supervisor_refusal(client) is not None:
            return False
        mounts = (await _supervisor_api_call(client, "/mounts")).get("result") or {}
    except (ToolError, HomeAssistantConnectionError) as err:
        reason = extract_structured_error_reason(err) or str(err)
        warnings = result.setdefault("warnings", [])
        warnings.append(
            f"Supervisor did not answer its default backup location ({reason})"
        )
        return False
    result["default_backup_mount"] = mounts.get("default_backup_mount")
    return True


async def _add_folder_names(
    client: HomeAssistantClient, result: dict[str, Any]
) -> None:
    """Put the folder names Core's ``backup/generate`` accepts in ``result``,
    read by the component from the schema Core registered for it."""
    try:
        listing = await integration_commands(client, "backup")
    except ToolError as err:
        reason = extract_structured_error_reason(err) or str(err)
    else:
        schemas = {c["command"]: c.get("schema") for c in listing.get("commands", [])}
        fields = (schemas.get("backup/generate") or {}).get("properties") or {}
        names = fields.get("include_folders", {}).get("items", {}).get("enum")
        if names is not None:
            result["available_folders"] = names
            return
        reason = listing.get("reason") or "Home Assistant's schema does not list them"
    warnings = result.setdefault("warnings", [])
    warnings.append(f"available_folders could not be read: {reason}")


async def _list(client: HomeAssistantClient, limit: int) -> dict[str, Any]:
    """Core's snapshots, with the settings, locations and folder names the
    other actions take."""
    result = await add_update_backup_settings(client, await list_backups(client, limit))
    await _add_core_answer(client, result, "backup_settings", "backup/config/info")
    await _add_core_answer(client, result, "locations", "backup/agents/info")
    if await _add_default_mount(client, result):
        await _add_folder_names(client, result)
    return result


async def _configure_automatic(
    client: HomeAssistantClient, settings: dict[str, Any], result: dict[str, Any]
) -> None:
    reply = await send_settings(client, "backup/config/update", settings)
    if not reply.get("success"):
        raise_core_refusal(
            "Home Assistant refused the backup settings",
            reply,
            # The keys only: a password may be among the values.
            context={"backup_settings": sorted(settings)},
        )
    await _add_core_answer(client, result, "backup_settings", "backup/config/info")


async def _configure_default_mount(
    client: HomeAssistantClient, mount: str, result: dict[str, Any]
) -> None:
    from .app_supervisor_calls import _supervisor_api_call

    await _supervisor_api_call(
        client,
        "/mounts/options",
        method="POST",
        data={"default_backup_mount": mount or None},
    )
    await _add_default_mount(client, result)


def _refuse_placeholders(settings: dict[str, Any]) -> None:
    """Refuse a redaction placeholder, which would replace the real password."""
    if refusal := redacted_values_refusal(settings):
        raise_tool_error(
            create_error_response(
                ErrorCode.VALIDATION_INVALID_PARAMETER,
                f"backup_settings: {refusal.message}",
                suggestions=refusal.suggestions,
            )
        )


async def configure_backups(
    client: HomeAssistantClient,
    *,
    backup_settings: dict[str, Any] | None,
    update_backup_settings: dict[str, Any] | None,
    default_backup_mount: str | None,
) -> dict[str, Any]:
    """Send each setting given to Home Assistant as given, and return those
    settings as it holds them then."""
    if (
        not backup_settings
        and not update_backup_settings
        and default_backup_mount is None
    ):
        require_backup_param(
            "backup_settings, update_backup_settings or default_backup_mount",
            None,
            "snapshot",
            "configure",
        )
    refuse_retention_change(
        {**(update_backup_settings or {}), **(backup_settings or {})}
    )
    if backup_settings:
        _refuse_placeholders(backup_settings)
    result: dict[str, Any] = {"success": True}
    applied: list[str] = []
    try:
        if backup_settings:
            await _configure_automatic(client, backup_settings, result)
            applied.append("backup_settings")
        if update_backup_settings:
            await configure_update_backup_settings(
                client, update_backup_settings, result
            )
            applied.append("update_backup_settings")
        if default_backup_mount is not None:
            await _configure_default_mount(client, default_backup_mount, result)
    except ToolError as err:
        body = structured_error_body(err)
        if applied and body is not None:
            raise_tool_error({**body, "applied": applied})
        raise
    return result


async def run_snapshot_action(
    client: HomeAssistantClient,
    action: str,
    ctx: Context | None,
    given: dict[str, Any],
) -> dict[str, Any]:
    """Route a ``scope="snapshot"`` action to its handler. ``given`` holds the
    tool's snapshot parameters by name; ``parts`` among them is the
    ``include_*`` selection of a custom backup."""
    if action == "create":
        return await create_backup(
            client,
            given["name"],
            ctx=ctx,
            locations=given["locations"],
            **given["parts"],
        )
    if action == "list":
        return await _list(client, given["limit"])
    if action == "configure":
        return await configure_backups(
            client,
            backup_settings=given["backup_settings"],
            update_backup_settings=given["update_backup_settings"],
            default_backup_mount=given["default_backup_mount"],
        )
    backup_id = require_backup_param(
        "backup_id", given["backup_id"], "snapshot", action
    )
    if action == "delete":
        return await delete_backup(client, backup_id, given["confirm"], ctx=ctx)
    return await restore_backup(
        client,
        backup_id,
        given["restore_database"],
        ctx=ctx,
        restore_homeassistant=given["restore_homeassistant"],
        restore_addons=given["restore_addons"],
        restore_folders=given["restore_folders"],
    )

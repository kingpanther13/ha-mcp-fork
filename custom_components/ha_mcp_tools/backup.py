"""Hold the embedded server's snapshot files still while Core makes a backup.

The embedded server keeps its edit snapshots in the config directory Core
archives; a snapshot written, rotated or deleted mid-archive fails the whole
backup. Like the recorder, ha_mcp_tools holds those writes from Core's
pre-backup hook to its post-backup hook.
"""

from __future__ import annotations

import sys
from types import ModuleType

from homeassistant.core import HomeAssistant


def _snapshot_store() -> ModuleType | None:
    # Loaded only when the embedded server runs in this process; no other
    # install writes ha-mcp files into the config directory.
    return sys.modules.get("ha_mcp.backup_manager")


async def async_pre_backup(hass: HomeAssistant) -> None:
    """Hold snapshot writes, rotation and deletes until the backup is done."""
    if (store := _snapshot_store()) is not None:
        store.hold_for_ha_backup()


async def async_post_backup(hass: HomeAssistant) -> None:
    """Let snapshot writes, rotation and deletes run again."""
    if (store := _snapshot_store()) is not None:
        store.release_after_ha_backup()

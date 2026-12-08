"""A snapshot waits while Home Assistant makes a backup.

The embedded server keeps its snapshots in the config directory Core archives,
and a file written mid-archive fails the whole backup. Core's backup manager
runs ha_mcp_tools' backup platform hooks around the archive.
"""

from __future__ import annotations

import asyncio

from homeassistant.components.backup.const import DATA_MANAGER
from homeassistant.core import HomeAssistant
from homeassistant.helpers import label_registry as lr
from homeassistant.setup import async_setup_component

from ha_mcp import backup_manager as bm

from ._backup_core import add_label, snapshot_of
from ._backup_core import backup_settings as backup_settings
from ._backup_core import file_snapshot_manager as file_snapshot_manager
from ._backup_core import snapshot_manager as snapshot_manager


async def test_a_snapshot_waits_for_home_assistants_backup_to_finish(
    hass: HomeAssistant,
    label_registry: lr.LabelRegistry,
    file_snapshot_manager: bm.BackupManager,
) -> None:
    assert await async_setup_component(hass, "backup", {})
    await hass.async_block_till_done()
    core_backup = hass.data[DATA_MANAGER]
    kitchen = add_label(label_registry, "Kitchen")

    await core_backup.async_pre_backup_actions()
    try:
        capture = asyncio.create_task(snapshot_of(file_snapshot_manager, kitchen))
        done, _ = await asyncio.wait({capture}, timeout=0.5)
        assert not done, "a snapshot was written while Core archived the config dir"
    finally:
        await core_backup.async_post_backup_actions()

    assert (await capture).is_file()

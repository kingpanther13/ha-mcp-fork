"""Config entry migrations, for both entry types."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant


async def async_migrate_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Discard legacy package overrides and installation bookkeeping."""
    if entry.minor_version < 3:
        options = dict(entry.options)
        options.pop("pip_spec", None)
        data = dict(entry.data)
        data.pop("last_pip_spec", None)
        data.pop("reinstall_requested", None)
        hass.config_entries.async_update_entry(
            entry, data=data, options=options, minor_version=3
        )
    return True

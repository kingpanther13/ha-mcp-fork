"""Core's own formatting of a flow step, to compare a tool's step with."""

from __future__ import annotations

from typing import Any

from homeassistant.components.llm.flow import format_result
from homeassistant.core import HomeAssistant
from homeassistant.helpers.translation import async_get_translations

# What the component puts beside Core's keys in a step (``flow_step``).
_ADDED_STEP_KEYS = ("submit", "menu_option_descriptions")
_ADDED_FIELD_KEYS = ("option_labels", "field_labels")


def _core_fields(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out = []
    for item in items:
        core = {k: v for k, v in item.items() if k not in _ADDED_FIELD_KEYS}
        if isinstance(core.get("schema"), list):
            core["schema"] = _core_fields(core["schema"])
        out.append(core)
    return out


def cores_own(step: dict[str, Any]) -> dict[str, Any]:
    """``step`` without its flow_id and the keys the component adds."""
    core = {k: v for k, v in step.items() if k not in (*_ADDED_STEP_KEYS, "flow_id")}
    if "fields" in core:
        core["fields"] = _core_fields(core["fields"])
    return core


async def core_formats(hass: HomeAssistant, domain: str, raw: Any) -> dict[str, Any]:
    """What Core's flow formatter makes of a config flow step of ``domain``,
    without its flow_id."""
    language = hass.config.language
    strings = await async_get_translations(
        hass, language, "config", {domain, "homeassistant"}
    )
    titles = await async_get_translations(hass, language, "title", {domain})
    formatted = format_result(
        raw,
        strings,
        f"component.{domain}.config",
        fallback_title=titles.get(f"component.{domain}.title"),
    )
    return {k: v for k, v in formatted.items() if k != "flow_id"}

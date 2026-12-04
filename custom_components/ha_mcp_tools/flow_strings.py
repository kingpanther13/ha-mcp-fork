"""The translations Core's flow formatter is handed for a flow step.

Home Assistant formats a flow step for its LLM tools with
``homeassistant.components.llm.flow.format_result``, from translations its
config and repairs tools pick (``_async_finalize_flow_step`` in
``config/llm.py``, the fix-flow formatting in ``repairs/llm.py``). The same
selection is made here for what ``flow_step.py`` adds beside Core's step and
for the declared forms ``flow_outline.py`` formats.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, cast

from homeassistant.components.llm.flow import format_result

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant


async def translations(
    hass: HomeAssistant, category: str, domains: set[str]
) -> dict[str, str]:
    from homeassistant.helpers import translation

    return await translation.async_get_translations(
        hass, hass.config.language or "en", category, domains
    )


async def format_form(
    hass: HomeAssistant, domain: str, category: str, step_id: str, schema: Any
) -> list[dict[str, Any]]:
    """A declared form's fields as Core formats a form it shows."""
    from homeassistant.data_entry_flow import FlowResultType

    formatted = format_result(
        {
            "type": FlowResultType.FORM,
            "flow_id": "",
            "handler": domain,
            "step_id": step_id,
            "data_schema": schema,
        },
        await translations(hass, category, {domain}),
        f"component.{domain}.{category}",
    )
    return cast(list[dict[str, Any]], formatted["fields"])


async def _repair_strings(
    hass: HomeAssistant, step: dict[str, Any], msg: dict[str, Any]
) -> tuple[dict[str, str], str, dict[str, Any]]:
    """What Core's repairs tools hand the formatter for a fix flow step."""
    handler, key = step.get("handler"), msg.get("translation_key")
    placeholders = {"extra_placeholders": msg.get("placeholders")}
    if not isinstance(handler, str) or key is None:
        return {}, "", placeholders
    # Read under the issue's own domain, also when a step names another
    # translation_domain, as the Repairs dialog reads a fix flow's texts.
    trans = await translations(hass, "issues", {handler})
    title = trans.get(f"component.{handler}.issues.{key}.title")
    return (
        trans,
        f"component.{handler}.issues.{key}.fix_flow",
        {"fallback_title": title, **placeholders},
    )


def flow_domain(
    hass: HomeAssistant, manager_name: str, handler: Any
) -> tuple[str, str] | None:
    """The integration a config, options or subentry flow belongs to, and
    the strings category (with a subentry type) its texts live under."""
    if manager_name == "config":
        return (handler, "config") if isinstance(handler, str) else None
    entry_id, category = handler, "options"
    if manager_name == "subentries":
        if not isinstance(handler, list | tuple) or len(handler) != 2:
            return None
        entry_id, category = handler[0], f"config_subentries.{handler[1]}"
    entry = hass.config_entries.async_get_entry(str(entry_id))
    return None if entry is None else (entry.domain, category)


async def flow_strings(
    hass: HomeAssistant, manager_name: str, step: dict[str, Any], msg: dict[str, Any]
) -> tuple[dict[str, str], str, dict[str, Any]] | None:
    """The translations, base prefix and formatter arguments Core's config
    and repairs tools use for this step; ``None`` when its integration is not
    known."""
    if manager_name == "repairs":
        return await _repair_strings(hass, step, msg)
    found = flow_domain(hass, manager_name, step.get("handler"))
    if found is None:
        return None
    domain, path = found
    trans_domain = step.get("translation_domain") or domain
    if (
        step.get("translation_domain")
        and step.get("type") == "abort"
        and path.startswith("config_subentries.")
    ):
        # A subentry abort another integration owns is read under that
        # integration's config strings, as the frontend reads it.
        path = "config"
    category = path.partition(".")[0]
    domains = {domain, trans_domain}
    if category == "config":
        domains.add("homeassistant")
    trans = await translations(hass, category, domains)
    base = f"component.{trans_domain}.{path}"
    titles = await translations(hass, "title", {domain})
    kwargs: dict[str, Any] = {"fallback_title": titles.get(f"component.{domain}.title")}
    reason = step.get("reason")
    if step.get("type") == "abort" and not trans.get(f"{base}.abort.{reason}"):
        fallback = trans
        if category != "config":
            fallback = await translations(hass, "config", {"homeassistant"})
        kwargs["fallback_abort_description"] = fallback.get(
            f"component.homeassistant.config.abort.{reason}"
        )
    return trans, base, kwargs

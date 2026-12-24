"""Best-effort radio enrichment for ha_get_device single-device results."""

import logging
from typing import Any

from ..client.rest_client import HomeAssistantAPIError, HomeAssistantConnectionError
from .helpers import core_error_message
from .util_helpers import search_related

logger = logging.getLogger(__name__)


async def enrich_zha_metrics(
    client: Any, device_info: dict[str, Any], warnings: list[str]
) -> None:
    """Fetch ZHA's own record of the device and add it to device_info in-place.

    Core's ``zha/device`` answer is passed through whole as ``zha_device``
    (link quality, network address, power source, neighbours, routes,
    signature). Enrichment is best-effort, but a skipped fetch is named in
    ``warnings`` so a device answered without it is distinguishable from one
    ZHA has no record of (#1947).
    """
    try:
        zha_result = await client.send_websocket_message(
            {"type": "zha/device", "ieee": device_info["ieee_address"]}
        )
        if zha_result.get("success"):
            device_info["zha_device"] = zha_result.get("result")
        else:
            warnings.append(
                f"ZHA radio metrics unavailable: {core_error_message(zha_result.get('error') or 'request failed')}"
            )
    except (
        HomeAssistantConnectionError,
        HomeAssistantAPIError,
        TimeoutError,
        OSError,
    ) as e:
        logger.warning(
            "Could not fetch ZHA radio metrics for device %s: %s",
            device_info.get("id"),
            e,
        )
        warnings.append(f"ZHA radio metrics unavailable: {e}")


async def _core_answer(
    client: Any, message: dict[str, Any], label: str, warnings: list[str]
) -> Any:
    """Core's answer to ``message``, whole; None, with Core's own refusal named
    in ``warnings``, when Core does not serve it."""
    reply = await client.send_websocket_message(message)
    if reply.get("success"):
        return reply.get("result")
    reason = core_error_message(reply.get("error") or "request failed")
    warnings.append(f"{label} unavailable: {reason}")
    return None


async def enrich_device_page(
    client: Any, device_id: str, device_info: dict[str, Any], warnings: list[str]
) -> None:
    """Add what Home Assistant's device page shows beside the registry row.

    ``related`` is Core's ``search/related`` answer (what uses the device) and
    ``device_automations`` holds Core's device triggers, conditions and
    actions, each passed through whole.
    """
    related = await search_related(client, "device", device_id, warnings)
    if related is not None:
        device_info["related"] = related
    automations: dict[str, Any] = {}
    # Core's three device-automation list commands, by the key each fills.
    for key, command in (
        ("triggers", "device_automation/trigger/list"),
        ("conditions", "device_automation/condition/list"),
        ("actions", "device_automation/action/list"),
    ):
        found = await _core_answer(
            client,
            {"type": command, "device_id": device_id},
            f"Device {key}",
            warnings,
        )
        if found is not None:
            automations[key] = found
    device_info["device_automations"] = automations


async def enrich_mqtt_debug_info(
    client: Any, device_id: str, device_info: dict[str, Any], warnings: list[str]
) -> None:
    """Add Core's ``mqtt/device/debug_info`` answer, whole: the topics each of
    the device's entities and triggers really use, which the MQTT info dialog
    shows."""
    found = await _core_answer(
        client,
        {"type": "mqtt/device/debug_info", "device_id": device_id},
        "MQTT debug info",
        warnings,
    )
    if found is not None:
        device_info["mqtt_debug_info"] = found


async def enrich_zwave_status(
    client: Any, device_id: str, device_info: dict[str, Any], warnings: list[str]
) -> None:
    """Fetch Z-Wave node status and add to device_info in-place.

    Best-effort like the ZHA metrics, and named in ``warnings`` on failure for
    the same reason (#1947).
    """
    try:
        zwave_result = await client.send_websocket_message(
            {"type": "zwave_js/node_status", "device_id": device_id}
        )
        if zwave_result.get("success"):
            # Z-Wave JS resolves the node (a pre-provisioned device has none),
            # so its node_id comes from this reply, passed through whole.
            node_data = zwave_result.get("result", {})
            device_info["node_id"] = node_data.get("node_id")
            device_info["node_status"] = node_data
        else:
            warnings.append(
                f"Z-Wave node status unavailable: {core_error_message(zwave_result.get('error') or 'request failed')}"
            )
    except (
        HomeAssistantConnectionError,
        HomeAssistantAPIError,
        TimeoutError,
        OSError,
    ) as e:
        logger.warning(
            "Could not fetch Z-Wave node status for device %s: %s",
            device_info.get("id"),
            e,
        )
        warnings.append(f"Z-Wave node status unavailable: {e}")


async def enrich_matter_diagnostics(
    client: Any, device_id: str, device_info: dict[str, Any], warnings: list[str]
) -> None:
    """Fetch Matter node diagnostics and add to device_info in-place.

    Mirrors enrich_zwave_status: Core's ``matter/node_diagnostics`` answer is
    passed through whole, under Core's own key names, and a skipped fetch is
    named in ``warnings`` (#1947).
    """
    try:
        result = await client.send_websocket_message(
            {"type": "matter/node_diagnostics", "device_id": device_id}
        )
        if result.get("success"):
            device_info["node_diagnostics"] = result.get("result")
        else:
            warnings.append(
                f"Matter node diagnostics unavailable: {core_error_message(result.get('error') or 'request failed')}"
            )
    except (
        HomeAssistantConnectionError,
        HomeAssistantAPIError,
        TimeoutError,
        OSError,
    ) as e:
        logger.warning(
            "Could not fetch Matter node diagnostics for device %s: %s",
            device_info.get("id"),
            e,
        )
        warnings.append(f"Matter node diagnostics unavailable: {e}")

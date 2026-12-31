"""The network, hardware and web server sections of ``ha_get_system_health``,
each the whole answer of one of Core's own tools."""

from __future__ import annotations

from typing import Any

from .core_reads import CoreCall, ask_core_tools
from .response_helpers import warn_ignored

# Core's tool for each section, and whether it answers in pages.
_SECTIONS = {
    "dhcp_devices": ("dhcp__list_devices", True),
    "ssdp_devices": ("ssdp__list_devices", True),
    "zeroconf_services": ("zeroconf__list_services", True),
    "serial_ports": ("usb__list_serial_ports", False),
    "network_adapters": ("network__get_adapters", False),
    "http_config": ("http__get_config", False),
    "ip_bans": ("http__list_ip_bans", False),
    "webhooks": ("webhook__list_webhooks", False),
}
CORE_TOOL_SECTIONS = _SECTIONS.keys()


async def add_core_tool_sections(
    client: Any, result: dict[str, Any], includes: set[str], offset: int
) -> None:
    calls = {
        section: CoreCall(tool, {"offset": offset} if paged else {})
        for section, (tool, paged) in _SECTIONS.items()
        if section in includes
    }
    if offset and not any("offset" in call.args for call in calls.values()):
        warn_ignored(result, ["discovery_offset"], "no section in include has pages")
    for section, answer in (await ask_core_tools(client, calls)).items():
        failed = {"error": answer.problem}
        result[section] = failed if answer.data is None else answer.data

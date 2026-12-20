"""Wire contract constants, capabilities and limits for the WebSocket commands."""

from __future__ import annotations

import re

from homeassistant.generated.config_flows import FLOWS

from .. import helper_collections
from ..oauth_redirect_allowlist import MAX_OAUTH_CALLBACK_LENGTH, MAX_OAUTH_CALLBACKS

__all__ = [
    "ALL_SEARCH_TYPES",
    "CALL_SERVICE_DEFAULT_TIMEOUT",
    "CALL_SERVICE_MAX_TIMEOUT",
    "CAPABILITIES",
    "COLLECTION_HELPER_DOMAINS",
    "CONFIG_SEARCH_TYPES",
    "DEFAULT_LIMIT",
    "ENTITY_COMPONENTS_KEY",
    "FLOW_HELPER_DOMAINS",
    "FUZZY_THRESHOLD",
    "HELPERS_LIST_COLLECTION_DOMAINS",
    "HIDDEN_SCORE_PENALTY",
    "LIMITS",
    "MAX_OAUTH_CALLBACK_LENGTH",
    "MAX_OAUTH_CALLBACKS",
    "MAX_BODY_BYTES",
    "MAX_RESULTS",
    "REGISTRY_KINDS",
    "SCHEMA_VERSION",
    "SEARCH_TYPE_AUTOMATION",
    "SEARCH_TYPE_ENTITY",
    "SEARCH_TYPE_HELPER",
    "SEARCH_TYPE_SCENE",
    "SEARCH_TYPE_SCRIPT",
    "WS_API_PREFIX",
    "WS_BLUEPRINT_GET",
    "WS_BULK_CALL_SERVICE",
    "WS_CALL_EVENT",
    "WS_CALL_SERVICE",
    "WS_CONFIG_ENTRIES",
    "WS_DASHBOARDS",
    "WS_DASHBOARD_EDIT",
    "WS_DEVICE_GET",
    "WS_DEVICE_LIST",
    "WS_ENTITY_ALIASES",
    "WS_ENTITY_ENRICH",
    "WS_ENTITY_LOOKUP",
    "WS_ENTITY_USERS",
    "WS_HELPERS_LIST",
    "WS_HIDDEN_ENTITIES",
    "WS_INFO",
    "WS_LOGBOOK_EVENTS",
    "WS_OAUTH_CALLBACKS",
    "WS_OAUTH_CALLBACKS_UPDATE",
    "WS_OVERVIEW",
    "WS_REFERENCE_DATA",
    "WS_REGISTRIES",
    "WS_REGISTRY_FIELDS",
    "WS_REGISTRY_LOOKUP",
    "WS_SEARCH",
    "WS_SERVER_ENTRY",
    "WS_SERVICES_LIST",
    "WS_STATES",
    "WS_SYSTEM_SNAPSHOT",
    "WS_TEMPLATE_DIAGNOSE",
    "WS_TRACE_CONTEXT",
    "_SPLIT_RE",
]

# --- Wire contract -----------------------------------------------------------
WS_API_PREFIX = "ha_mcp_tools"
WS_INFO = f"{WS_API_PREFIX}/info"
WS_SEARCH = f"{WS_API_PREFIX}/search"
WS_HIDDEN_ENTITIES = f"{WS_API_PREFIX}/hidden_entities"
WS_OVERVIEW = f"{WS_API_PREFIX}/overview"
WS_HELPERS_LIST = f"{WS_API_PREFIX}/helpers_list"
WS_STATES = f"{WS_API_PREFIX}/states"
WS_BLUEPRINT_GET = f"{WS_API_PREFIX}/blueprint_get"
WS_DEVICE_GET = f"{WS_API_PREFIX}/device_get"
WS_DEVICE_LIST = f"{WS_API_PREFIX}/device_list"
WS_ENTITY_ENRICH = f"{WS_API_PREFIX}/entity_enrich"
WS_ENTITY_ALIASES = f"{WS_API_PREFIX}/entity_aliases"
WS_CONFIG_ENTRIES = f"{WS_API_PREFIX}/config_entries"
WS_REGISTRY_LOOKUP = f"{WS_API_PREFIX}/registry_lookup"
WS_SYSTEM_SNAPSHOT = f"{WS_API_PREFIX}/system_snapshot"
WS_ENTITY_LOOKUP = f"{WS_API_PREFIX}/entity_lookup"
WS_ENTITY_USERS = f"{WS_API_PREFIX}/entity_users"
WS_REGISTRIES = f"{WS_API_PREFIX}/registries"
WS_REGISTRY_FIELDS = f"{WS_API_PREFIX}/registry_fields"
WS_DASHBOARDS = f"{WS_API_PREFIX}/dashboards"
WS_DASHBOARD_EDIT = f"{WS_API_PREFIX}/dashboard_edit"
WS_SERVICES_LIST = f"{WS_API_PREFIX}/services_list"
WS_REFERENCE_DATA = f"{WS_API_PREFIX}/reference_data"
WS_LOGBOOK_EVENTS = f"{WS_API_PREFIX}/logbook_events"
WS_TRACE_CONTEXT = f"{WS_API_PREFIX}/trace_context"
WS_SERVER_ENTRY = f"{WS_API_PREFIX}/server_entry"
WS_CALL_EVENT = f"{WS_API_PREFIX}/call_event"
WS_CALL_SERVICE = f"{WS_API_PREFIX}/call_service"
WS_BULK_CALL_SERVICE = f"{WS_API_PREFIX}/bulk_call_service"
WS_TEMPLATE_DIAGNOSE = f"{WS_API_PREFIX}/template_diagnose"
WS_OAUTH_CALLBACKS = f"{WS_API_PREFIX}/oauth_callbacks"
WS_OAUTH_CALLBACKS_UPDATE = f"{WS_API_PREFIX}/oauth_callbacks_update"

# Wire-format generation of the request/response envelopes. Bumped only on an
# *incompatible* shape change to an existing command; additive fields do not
# bump it (the server checks ``schema_version >= N`` before using a new shape).
SCHEMA_VERSION = 1

# Populated by websocket_api after all feature modules have loaded.
CAPABILITIES: list[str] = []

# TRANSITIONAL(3370) Keep unconverted capabilities in the handshake.
LEGACY_CAPABILITIES: list[str] = [
    "search",
    "search_unified",
    "search_editor_bodies",
    "search_entry_references",
    "search_disabled_entities",
    "registry_name_search",
    "search_entity_membership",
    "entity_composed_name",
    "overview",
    "helpers_list",
    "states",
    "blueprint_get",
    "blueprint_text",
    "blueprint_validate",
    "blueprint_consumers",
    "blueprint_domains",
    "blueprint_yaml",
    "read_file_line_endings",
    "device_get",
    "device_list",
    "device_registry_child_semantics",
    "entity_enrich",
    "entity_aliases",
    "entity_enrich_full_name",
    "entity_enrich_has_entity_name",
    "effective_area_ids",
    "config_entries",
    "config_entries_first_enabled",
    "config_entries_subentry_data",
    "config_entries_type_filter",
    "registry_lookup",
    "system_snapshot",
    "entity_lookup",
    "entity_lookup_loaded",
    "entity_lookup_config_scene",
    "entity_users",
    "registries",
    "registry_fields",
    "dashboards",
    "dashboard_edit",
    "dashboards_doc_search",
    "dashboards_docs",
    "services_list",
    "reference_data",
    "reference_data_targets",
    "logbook_events",
    "logbook_scoped_pages",
    "trace_context",
    "search_visibility",
    "search_visibility_allowlist_authorization",
    "search_visibility_enforce",
    "hidden_entities",
    "server_entry",
    "call_event",
    "call_service",
    "bulk_call_service",
    "template_diagnose",
    "oauth_callbacks",
    "helper_schemas",
    "helper_item",
    "helper_write",
    "helpers_named",
    "entity_entry",
    "entity_restore",
    "exposure_settings",
    "sensor_option_check",
    "core_contract",
    "integration_commands",
    "integration_commands_all",
    "llm_tools",
    "todo_item",
    "update_entities",
    "flow_outline",
    "flow_step",
    "integration_search",
    "llm_tool_call",
    "scene_ignored_domains",
    "config_keys",
    "energy_suggestions",
    "config_entry_health",
    "automation_config",
    "script_lookup",
    "config_references",
    "config_file_items",
    "loaded_config",
    "recorder_status",
    "dashboard_cards",
    "history_page",
    "fault_log",
    "system_log_entries",
    "core_log_window",
    "core_log_records",
    "supervisor_log",
    "log_time_window",
    "app_details",
    "app_ingress",
    "app_ingress_frames",
]

# The registry kinds ``ha_mcp_tools/registries`` can serve. The WS schema gates
# on this so an out-of-range kind never reaches the reader; ``category`` also
# requires ``category_scopes`` (categories are scoped).
REGISTRY_KINDS = ("area", "floor", "label", "category")

# Advisory caps advertised in ``info.limits`` so no single WS frame balloons.
MAX_RESULTS = 500
MAX_BODY_BYTES = 1_000_000
LIMITS = {"max_results": MAX_RESULTS, "max_body_bytes": MAX_BODY_BYTES}

DEFAULT_LIMIT = 10


# ``call_service`` confirmation-wait bounds. The default mirrors the legacy
# ``ha_call_service`` 10s subscribe-and-sample window; the cap bounds a
# caller-supplied ``timeout`` (schema ``vol.Range``) so a single write frame can
# never park the WS connection for longer than this. ``blocking=True`` only means
# HA finished DISPATCHING — a mesh device (Zigbee/Z-Wave) may still be settling —
# so the wait is bounded and its expiry is ``partial``, never a failure (D4).
CALL_SERVICE_DEFAULT_TIMEOUT = 10.0
CALL_SERVICE_MAX_TIMEOUT = 60.0


# Fuzzy floor + hidden penalty, mirrored from the server so the two scorers do
# not drift (guarded by the golden parity test).
FUZZY_THRESHOLD = 70
HIDDEN_SCORE_PENALTY = 20

# --- Search surfaces ---------------------------------------------------------
SEARCH_TYPE_ENTITY = "entity"
SEARCH_TYPE_AUTOMATION = "automation"
SEARCH_TYPE_SCRIPT = "script"
SEARCH_TYPE_SCENE = "scene"
SEARCH_TYPE_HELPER = "helper"
SEARCH_TYPE_CONFIG_ENTRY = "config_entry"
ALL_SEARCH_TYPES = [
    SEARCH_TYPE_ENTITY,
    SEARCH_TYPE_AUTOMATION,
    SEARCH_TYPE_SCRIPT,
    SEARCH_TYPE_SCENE,
    SEARCH_TYPE_HELPER,
    SEARCH_TYPE_CONFIG_ENTRY,
]
# raw_config surfaces reached via each domain's EntityComponent in hass.data.
CONFIG_SEARCH_TYPES = (
    SEARCH_TYPE_AUTOMATION,
    SEARCH_TYPE_SCRIPT,
    SEARCH_TYPE_SCENE,
)

# Collection ("storage collection") helpers — entities in the state machine.
# Matched on entity_id / friendly_name AND the live state-attribute body (an
# input_select's ``options``, an input_number's ``min``/``max``/``step``, …).
COLLECTION_HELPER_DOMAINS = frozenset(helper_collections.FRONTEND_HELPER_DOMAINS)
# Core's generated FLOWS["helper"]: the default without the async pre-step, the
# fallback when its loader read fails, and the split that decides whose options are
# withheld (``custom_domains = flows - FLOW_HELPER_DOMAINS``). Indexed from
# options/title, NEVER entry.data.
FLOW_HELPER_DOMAINS = frozenset(FLOWS["helper"])

# Collection helper domains enumerated by ``ha_mcp_tools/helpers_list``: the
# collection helpers ``search`` indexes PLUS zone, which ``ha_get_zone`` and the
# server's ``ha_config_list_helpers`` read through it. Kept SEPARATE from
# :data:`COLLECTION_HELPER_DOMAINS` so zones are not indexed as "helpers" by
# ``ha_mcp_tools/search``.
#
# Each is read from its storage collection, which is exactly what its stock
# ``<type>/list`` handler sends. ``person/list`` also sends the YAML persons
# and ``tag/list`` adds registry names, so those two are left OUT of
# ``covered_types`` and the server lists them with ``person/list`` /
# ``tag/list``. See :func:`do_helpers_list`.
HELPERS_LIST_COLLECTION_DOMAINS = COLLECTION_HELPER_DOMAINS | frozenset({"zone"})

# Every ``EntityComponent`` self-registers here (core's
# ``entity_component.DATA_INSTANCES``), so this is how each entity's ``_config``
# is reached for a helper outside the storage. See :func:`_entity_configs`.
ENTITY_COMPONENTS_KEY = "entity_components"

_SPLIT_RE = re.compile(r"[._\-\s]+")

# Rechecking the 80 checked tools in HA-MCP #2632

**Codex produced this audit. Some findings may be wrong or out of scope.** Verify each one against current HA-MCP, the relevant Home Assistant source and the intended behavior before changing a checkbox. [The issue](https://github.com/homeassistant-ai/ha-mcp/issues/2632) also uses checks to claim work in progress. Check the linked PR and coordinate with its author first.

[Read the per-tool findings](audit.md) · [View selected live evidence](live-results.json) · [Download the searchable HTML](audit.html) to open locally

## What prompted the review

[#3354](https://github.com/homeassistant-ai/ha-mcp/issues/3354) exposed a mismatch in a checked tool. Search returned `disabled_by` for a disabled entity but rejected that same field when requested explicitly. Codex traced the checked tools beyond the checklist bullets, including shared helpers and the custom component, and compared them with Core, frontend and Supervisor source.

The review covers [HA-MCP af80ca9e](https://github.com/homeassistant-ai/ha-mcp/tree/af80ca9e1e80e9f82e2cd6373785394ded977325) and the checklist as of 13 December 2026. The [audit](audit.md) links to specific source revisions and separates source findings from live observations.

| Source assessment | Entries |
| --- | ---: |
| Behavior or capability difference | 14 |
| Handwritten logic or selected fields that may drift | 34 |
| No specific gap identified in the examined paths | 25 |
| HA-MCP-owned behavior | 6 |
| Retired alias | 1 |
| **Total** | **80** |

If every flagged finding proves actionable, **48 of 80 entries (60%)** would warrant reconsideration, leaving 32 outside that set. A difference can be intentional. Preserve independent safeguards, redaction, backups and checks that writes took effect.

## Where to start

Codex called 75 names on a disposable HAOS instance with Core 2026.12.2 and embedded HA-MCP 9.5.0. That includes a retired alias and a missing-device refusal. Five entries received source review only. Calling a tool exercises only the documented path.

The live checks reproduced eight differences across seven tools. Search had two, the disabled-entity mismatch and a dropped group-reference flag. The other six involved an automation snapshot that could run manually, a dashboard creation option, dashboard reset, Marketplace ID search, theme definitions and trigger context. The [live verification notes](audit.md#live-verification) explain the controls and what remains uncertain.

## How much work might overlap?

Nine possible groups cover **27 distinct tools**. Some share an implementation. Others share a workflow and would still require separate edits. The grouping below is a starting point for research.

| Area | Tools and source findings | What to investigate together |
| --- | --- | --- |
| Registry writes (5) | [`ha_set_area_or_floor`](audit.md#3-ha_set_area_or_floor--drift-risk), [`ha_set_device`](audit.md#22-ha_set_device--drift-risk), [`ha_set_entity`](audit.md#25-ha_set_entity--drift-risk), [`ha_config_set_label`](audit.md#47-ha_config_set_label--drift-risk), [`ha_config_set_category`](audit.md#50-ha_config_set_category--drift-risk) | Reuse registered write keys. Each setter still needs its own mapping, clear semantics and readback. Entity naming and device propagation need separate checks. |
| Helper ownership (4) | [`ha_remove_entity`](audit.md#26-ha_remove_entity--drift-risk), [`ha_config_list_helpers`](audit.md#37-ha_config_list_helpers--drift-risk), [`ha_config_set_helper`](audit.md#38-ha_config_set_helper--drift-risk), [`ha_remove_helpers_integrations`](audit.md#39-ha_remove_helpers_integrations--drift-risk) | The same SIMPLE_HELPER_TYPES classification affects discovery, routing, deletion and entity-removal advice. Test both storage helpers and flow entries. |
| Registry errors (3) | [`ha_list_floors_areas`](audit.md#2-ha_list_floors_areas--behavior-gap), [`ha_config_get_label`](audit.md#46-ha_config_get_label--behavior-gap), [`ha_config_get_category`](audit.md#49-ha_config_get_category--behavior-gap) | Check whether these separate fallback branches can retain native refusal codes through a common adapter. First confirm that changing the fallback fits the migration policy. |
| Zones (3) | [`ha_get_zone`](audit.md#78-ha_get_zone--drift-risk), [`ha_set_zone`](audit.md#79-ha_set_zone--drift-risk), [`ha_remove_zone`](audit.md#80-ha_remove_zone--drift-risk) | Resolve zone identity and storage ownership once. Verify reads, writes and removal individually, including protections for home and YAML. |
| To-do lists (3) | [`ha_get_todo`](audit.md#72-ha_get_todo--drift-risk), [`ha_set_todo_item`](audit.md#73-ha_set_todo_item--drift-risk), [`ha_remove_todo_item`](audit.md#74-ha_remove_todo_item--drift-risk) | These share a domain. List projection, supported fields and completed-item eligibility are distinct decisions. |
| Dashboards (3) | [`ha_config_set_dashboard`](audit.md#15-ha_config_set_dashboard--behavior-gap), [`ha_config_delete_dashboard`](audit.md#16-ha_config_delete_dashboard--behavior-gap), [`ha_manage_custom_tool`](audit.md#68-ha_manage_custom_tool--behavior-gap) | Pair a backed-up config reset with the command guard. The single-word creation flag is independent. Coordinate with the [existing discussion](https://github.com/homeassistant-ai/ha-mcp/issues/2632#issuecomment-7678283731). |
| Blueprint reads (2) | [`ha_config_get_automation`](audit.md#6-ha_config_get_automation--behavior-gap), [`ha_config_get_script`](audit.md#56-ha_config_get_script--behavior-gap) | Both getters use the loaded-config bridge. Check package-defined blueprints and preserve authored inputs, expansion, provenance and redaction. |
| Automation and script actions (2) | [`ha_config_set_automation`](audit.md#7-ha_config_set_automation--behavior-gap), [`ha_config_set_script`](audit.md#57-ha_config_set_script--drift-risk) | Check nested actions through shared Core reference inspection. The manual snapshot refusal is specific to automation creation. |
| Scenes (2) | [`ha_config_get_scene`](audit.md#53-ha_config_get_scene--drift-risk), [`ha_config_set_scene`](audit.md#54-ha_config_set_scene--drift-risk) | Inventory and capture belong to the same editor workflow. Check their separate selection rules before deciding whether to combine them. |

### Remaining 21 candidates

These sit outside the nine groups. Check existing work and verify each proposed change before assigning it.

**Behavior gap (5)**

[`ha_manage_energy_prefs`](audit.md#24-ha_manage_energy_prefs--behavior-gap), [`ha_get_hacs_info`](audit.md#35-ha_get_hacs_info--behavior-gap), [`ha_search`](audit.md#59-ha_search--behavior-gap), [`ha_manage_theme`](audit.md#67-ha_manage_theme--behavior-gap), [`ha_eval_template`](audit.md#75-ha_eval_template--behavior-gap)

**Drift risk (16)**

[`ha_manage_app`](audit.md#1-ha_manage_app--drift-risk), [`ha_manage_pipeline`](audit.md#5-ha_manage_pipeline--drift-risk), [`ha_manage_blueprints`](audit.md#9-ha_manage_blueprints--drift-risk), [`ha_config_set_calendar_event`](audit.md#11-ha_config_set_calendar_event--drift-risk), [`ha_config_set_dashboard_resource`](audit.md#18-ha_config_set_dashboard_resource--drift-risk), [`ha_get_device`](audit.md#21-ha_get_device--drift-risk), [`ha_config_set_group`](audit.md#33-ha_config_set_group--drift-risk), [`ha_get_automation_traces`](audit.md#42-ha_get_automation_traces--drift-risk), [`ha_get_logs`](audit.md#43-ha_get_logs--drift-risk), [`ha_set_integration`](audit.md#44-ha_set_integration--drift-risk), [`ha_get_system_health`](audit.md#45-ha_get_system_health--drift-risk), [`ha_manage_radio`](audit.md#52-ha_manage_radio--drift-risk), [`ha_list_services`](audit.md#62-ha_list_services--drift-risk), [`ha_manage_updates`](audit.md#63-ha_manage_updates--drift-risk), [`ha_manage_backup`](audit.md#66-ha_manage_backup--drift-risk), [`ha_report_issue`](audit.md#76-ha_report_issue--drift-risk)

### Rough PR estimate

One PR per group plus one per remaining candidate would give 30 PRs. The earlier estimate of **25–30 PRs** assumes up to five further combinations or exclusions. That lower end is speculative. Some groups may need to split, and some findings may already be addressed. Verify all affected callers before treating a shared fix as complete.

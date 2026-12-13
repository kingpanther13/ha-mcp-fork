# HA-MCP · Native contract audit

13 December 2026 · 80 checked entries

> Codex produced these findings. Independently verify the cited code, behavior and relevance to #2632 before changing any checklist entry. Some findings may be wrong.

[Review groups](README.md) · [Live evidence](live-results.json) · [Downloadable HTML](audit.html)

I found 14 entries with behavior or capability differences in source and 34 additional tools with copied logic or a response shape worth replacing. One of the 14 concerns a Core development feature. The other 32 entries include 25 where I found no specific defect, six HA-MCP features and one retired alias. These counts measure source findings. They do not represent 48 reproduced bugs.

## Live verification

I reproduced eight differences across seven tools on [HAOS run 49167469991](https://github.com/kingpanther13/ha-mcp-fork/actions/runs/49167469991). I called 75 of the 80 names, including the retired alias and a missing-device refusal. Five received source review only. A successful call establishes only what the observation describes.

### What ran

13 December 2026, about 21:45–21:53 UTC. The disposable fork ran Core 2026.12.2 and embedded HA-MCP 9.5.0 with File & YAML Tools and strict best practices enabled. The running and installed server tree IDs both matched src/ha_mcp at af80ca9e (2deef40b41b7f9e48f1ca3a387a9223ca0e9f99b). I used the dev MCP endpoint for tool calls and compared selected results with WebSocket commands on that same instance. Registry schema discovery, automation validation and loaded config used the installed bridge into Core. I did not use personal HA.

### Two search failures

For [#3354](https://github.com/homeassistant-ai/ha-mcp/issues/3354), I created input_boolean.audit_2632_spare and disabled it. Core confirmed disabled_by=user and no device. Ordinary search found zero. With include_disabled=true it returned the reason and a null state. An explicit result_fields request for entity_id and disabled_by failed validation. A disabled_by argument also failed validation. state_filter=disabled returned zero. With an enabled control and limit 1, total remained two and only offset 1 contained the disabled row. Filtering the first page cannot give a disabled-only count.

### A dropped reference

I created a light-group helper and a classic group with light.bed_light. Core search/related identified both. I matched the light group’s config_entry_id to the returned entry_id. Searching helpers for light.bed_light with include_config=true marked the flow group match_in_config=true and match_in_references=false. The classic group correctly retained match_in_references=true. Merge flags for the same identity before dropping duplicate rows.

### Six other differences

Direct automation creation refused a manual snapshot that Core validated and executed. Dashboard creation hid allow_single_word, and ordinary deletion could not reset the config while preserving registration. Marketplace ID text search missed a listed repository. Theme listing omitted the definitions. Trigger evaluation dropped context. See entries 7, 15, 16, 35, 67 and 75 for controls. A capability difference alone does not establish that a tool must expose every native command.

### Seven source gaps still need separate tests

The component-free refusals for areas, labels and categories (2, 46, 49) were outside this embedded setup. The two blueprint tests (6, 56) established that the loaded bridge expands the body, but the package examples and stored blueprint examples were separate fixtures. The energy change (24) requires a newer Core. The custom-tool guard (68) was absent from this tool list. I have kept all seven separate from the live reproductions.

### Checks that narrowed the findings

A fresh get_services and the two public full-detail pages covered the same 296 actions and field names. The raw placeholder map was consumed for one service. All 22 timeline pages matched the single read of 70 records for 21:45–21:48 UTC. Both log queries used the same implementation. This checks continuation, not upstream completeness or memory use. Registered area, label, category and device keys showed no demonstrated missing field on this build.

### How to read the entries

Reproduced means I observed the specific difference. Partial means I verified the mechanism with separate fixtures. Compared means I checked the named result against another response. Control means I exercised a related path. Refusal only means only the missing target was tested. Source only means I did not call that tool. The accompanying live-results.json records allowlisted values, key sets and call outcomes. It excludes raw logs, credentials and tunnel details. The original investigation used a disposable dev instance. It did not change application code, run the test suite or access personal HA.

## Review scope

I used the 80 checked names from [#2632](https://github.com/homeassistant-ai/ha-mcp/issues/2632) as the inventory. A check can mark a claim. I reviewed the current implementation, including related helpers and component code, against [native contracts](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/docs/agents/native-core-contracts.md), [component compatibility](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/docs/agents/custom-component.md#L95) and [project instructions](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/AGENTS.md). I followed the source review with a separate live check on the fork. I counted the strongest finding per name and kept checked claims and the retired name in the denominator. I did not exercise every panel action, integration, error or deployment topology. A clean source finding is provisional.

[HA-MCP af80ca9e](https://github.com/homeassistant-ai/ha-mcp/tree/af80ca9e1e80e9f82e2cd6373785394ded977325) · [Core dev d52a8e2d](https://github.com/home-assistant/core/tree/d52a8e2d2d288aaf0841a637eb1f97cac5340631) · [Core 2026.12.2 9bb855bb](https://github.com/home-assistant/core/tree/9bb855bb1b7c3ac0427c71e3f6a77af9b6a27dcd) · [Frontend 0302df6d](https://github.com/home-assistant/frontend/tree/0302df6d222575e917fff55844d7f6e7de6a536a) · [Supervisor fdf6e2b0](https://github.com/home-assistant/supervisor/tree/fdf6e2b0cdc0dcf30803a728899495cff892306c)

I indexed the public functions and their direct calls, inspected dispatch and selected dependent paths, then checked native handlers, schema definitions, UI code and alternatives. A string match was only a lead. I separated reachable behavior differences from latent drift and from deliberate permission gates, redaction, backup, conflict protection, work limits and readback. The main comparison uses development sources. I checked selected version-sensitive findings against stable. The earlier overlap scan did not determine these verdicts.

The checked rows naming Patch76 have different histories. Pipeline [#3356](https://github.com/homeassistant-ai/ha-mcp/pull/3356), service discovery [#3378](https://github.com/homeassistant-ai/ha-mcp/pull/3378) and issue reporting [#3355](https://github.com/homeassistant-ai/ha-mcp/pull/3355) were open at inspection. Radio [#3292](https://github.com/homeassistant-ai/ha-mcp/pull/3292) and YAML [#3297](https://github.com/homeassistant-ai/ha-mcp/pull/3297) / [#3320](https://github.com/homeassistant-ai/ha-mcp/pull/3320) are on master. Logs include [#3232](https://github.com/homeassistant-ai/ha-mcp/pull/3232) even though the issue text still says reopened. Search [#3266](https://github.com/homeassistant-ai/ha-mcp/pull/3266) is merged. The analysis concerns master, excluding proposed fixes on open branches.

Behavior gap means a reachable difference in fields, errors, policy or capability. Drift risk means handwritten logic or a fixed projection whose removal merits review, including code that matches today. No gap found means I found no specific duplicate requiring removal in the examined paths. HA-MCP owned and retired alias describe scope.

## Summary by finding

- **Behavior gap**  `ha_list_floors_areas`, `ha_config_get_automation`, `ha_config_set_automation`, `ha_config_set_dashboard`, `ha_config_delete_dashboard`, `ha_manage_energy_prefs`, `ha_get_hacs_info`, `ha_config_get_label`, `ha_config_get_category`, `ha_config_get_script`, `ha_search`, `ha_manage_theme`, `ha_manage_custom_tool`, `ha_eval_template`
- **Drift risk**  `ha_manage_app`, `ha_set_area_or_floor`, `ha_manage_pipeline`, `ha_manage_blueprints`, `ha_config_set_calendar_event`, `ha_config_set_dashboard_resource`, `ha_get_device`, `ha_set_device`, `ha_set_entity`, `ha_remove_entity`, `ha_config_set_group`, `ha_config_list_helpers`, `ha_config_set_helper`, `ha_remove_helpers_integrations`, `ha_get_automation_traces`, `ha_get_logs`, `ha_set_integration`, `ha_get_system_health`, `ha_config_set_label`, `ha_config_set_category`, `ha_manage_radio`, `ha_config_get_scene`, `ha_config_set_scene`, `ha_config_set_script`, `ha_list_services`, `ha_manage_updates`, `ha_manage_backup`, `ha_get_todo`, `ha_set_todo_item`, `ha_remove_todo_item`, `ha_report_issue`, `ha_get_zone`, `ha_set_zone`, `ha_remove_zone`
- **No gap found**  `ha_remove_area_or_floor`, `ha_config_remove_automation`, `ha_config_get_calendar_events`, `ha_config_remove_calendar_event`, `ha_get_camera_image`, `ha_config_get_dashboard`, `ha_config_list_dashboard_resources`, `ha_config_delete_dashboard_resource`, `ha_remove_device`, `ha_write_file`, `ha_config_list_groups`, `ha_config_remove_group`, `ha_manage_hacs`, `ha_get_history`, `ha_manage_logs`, `ha_config_remove_label`, `ha_config_remove_category`, `ha_config_remove_scene`, `ha_config_remove_script`, `ha_get_state`, `ha_call_event`, `ha_reload_core`, `ha_restart`, `ha_config_get_yaml`, `ha_config_set_yaml`
- **HA-MCP owned**  `ha_get_dashboard_screenshot`, `ha_list_files`, `ha_read_file`, `ha_delete_file`, `ha_manage_security_policy`, `ha_get_skill_guide`
- **Retired alias**  `ha_get_entity_exposure`

## Findings to address first

### Search can return a field it refuses to select

[#3354](https://github.com/homeassistant-ai/ha-mcp/issues/3354) is still explained by [pre-dispatch validation](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_search.py#L414) and [a closed set of field names](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/search/entities.py#L113). The [producer](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/websocket_api/search.py#L692) supplies disabled_by and the [adapter](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/search/component.py#L568) keeps it conditionally. The state comparison at [search.py 474](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/websocket_api/search.py#L474) cannot match registry status for a stateless entity. Use the live registry value before the [page slice](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/websocket_api/search.py#L178). Test a user-disabled entity without a device, a different disabler ahead of it, an enabled entity and a one-item page. Check count, offset, explicit projection and visibility. The [existing test](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/search/test_ha_search_names_and_entry_references.py#L267) checks the default result.

### Search has a second projection problem

For helper matches [Core-related groups and persons](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/websocket_api/search.py#L235) enter a second pass. A [helper already found by text or entry ID](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/websocket_api/search_config.py#L366) is skipped there. The [consumer treats a missing flag as false](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/search/component.py#L109). Test a helper matched by both routes and merge the reference flag before deduplication. Keep redaction intact. The [six-type external scan](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/smart_search/_deep.py#L890) is separate. Remove redundant reconstruction instead of extending the frozen absent route.

### Trigger evaluation drops correlation data

The [stable event](https://github.com/home-assistant/core/blob/9bb855bb1b7c3ac0427c71e3f6a77af9b6a27dcd/homeassistant/components/websocket_api/commands.py#L1181) includes context. The [wrapper](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_utility.py#L401) and [E2E assertion](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/core/test_templates.py#L547) stop at variables. Compare the event context ID through the public tool and keep timeout behavior distinct from a disconnected socket.

### An automation can be run manually

The [scene.create rejection](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_config_automations.py#L1383) says an empty-trigger automation can never fire. [Core supports forced runs](https://github.com/home-assistant/core/blob/9bb855bb1b7c3ac0427c71e3f6a77af9b6a27dcd/homeassistant/components/automation/services.py#L34). The [current regression test](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/automation/test_config_automation_validation.py#L220) enforces the rejection. Test an intentionally manual automation and offer snapshot advice without ruling it invalid.

### Reuse existing registry discovery

The component already [reads registered write keys](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/websocket_api/registries.py#L110) for [backup operations](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/backup_registry_items.py#L111). Ordinary setters still rebuild payloads. Core dev and the frontend have occupancy_entity_id. 2026.12.2 does not. Test by discovering the current schema and checking the full write and readback, including explicit clears.

### Separate dashboard registration from saved configuration

Core accepts [allow_single_word](https://github.com/home-assistant/core/blob/9bb855bb1b7c3ac0427c71e3f6a77af9b6a27dcd/homeassistant/components/lovelace/dashboard.py#L291) and HA-MCP [already uses it in restore](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/backup_dashboards.py#L183). Ordinary create cannot request it. Separately, the [configuration reset](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/lovelace/websocket.py#L172) needs the same backup protection as other configuration changes. Test it on a disposable dashboard and verify the registration survives.

### Preserve authored blueprint inputs

For a package-defined automation or script, compare authored input, expanded config and source location. The [bridge documents the expansion](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/loaded_config.py#L68). Core prefers the original blueprint inputs. Preserve both forms without disclosing resolved secrets.

## Tool-by-tool review

Each entry links its callable and selected evidence. Test links are literal name matches ranked by tool-name overlap with the path and by frequency. They are navigation aids only. Unit files mention all 80 entries and E2E files mention 79, with the retired alias absent. A matching test name does not establish an assertion, topology or passing result.

### 1. ha_manage_app — Drift risk

Supervisor owns the two official repository URLs and maps them to core. HA-MCP repeats both in the repository readback check. Correlate the returned store identity instead. Keep protection changes separate, the self-stop guard, redaction and the unknown-option loss warning. The generic configuration object already carries audio and ingress fields.

**Control**  The Supervisor store refresh returned no changed versions or updates. Adding an official repository and exercising URL normalization were outside this check.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_addons.py#L2677) · [HA-MCP · tools_addons.py L93](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_addons.py#L93) · [HA-MCP · tools_addons.py L1847](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_addons.py#L1847) · [HA-MCP · addon_configuration.py L78](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/addon_configuration.py#L78) · [Supervisor · __init__.py L161](https://github.com/home-assistant/supervisor/blob/fdf6e2b0cdc0dcf30803a728899495cff892306c/supervisor/store/__init__.py#L161) · [Supervisor · apps.py L126](https://github.com/home-assistant/supervisor/blob/fdf6e2b0cdc0dcf30803a728899495cff892306c/supervisor/api/apps.py#L126)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/apps/test_tools_addons_http_proxy.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/haos_only/test_zz_manage_app_tls.py#L90) · Issue references [#3286](https://github.com/homeassistant-ai/ha-mcp/issues/3286) [#3306](https://github.com/homeassistant-ai/ha-mcp/issues/3306)

### 2. ha_list_floors_areas — Behavior gap

Component reads preserve native area and floor rows, grouping also keeps unassigned and orphaned areas. The no-component failure branch replaces both native refusals with success flags and response key names. Preserve the actual error codes and messages. Caller-selected projection itself is open.

**Control**  All three initial unassigned areas matched config/area_registry/list. The component answered. The refusal path without the component remains unverified.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_areas.py#L135) · [HA-MCP · tools_areas.py L174](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_areas.py#L174) · [HA-MCP · tools_areas.py L301](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_areas.py#L301) · [Core dev · area_registry.py L24](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/area_registry.py#L24) · [Core dev · floor_registry.py L27](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/floor_registry.py#L27) · [Frontend · area_registry.ts L19](https://github.com/home-assistant/frontend/blob/0302df6d222575e917fff55844d7f6e7de6a536a/src/data/area/area_registry.ts#L19) · [HA-MCP · tools_areas.py L324](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_areas.py#L324) · [Bridge · registries.py L195](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/websocket_api/registries.py#L195) · [HA-MCP · rest_client.py L1835](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/client/rest_client.py#L1835)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/registry/test_ha_floors_areas_component_routing.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/areas/test_lifecycle.py#L28) · Issue references [#3101](https://github.com/homeassistant-ai/ha-mcp/issues/3101)

### 3. ha_set_area_or_floor — Drift risk

Separate create/update builders and cross-kind checks enumerate area and floor fields. Core dev and the frontend already accept occupancy_entity_id on areas. Stable 2026.12.2 lacks it. Derive writable fields from registered commands. Retain order operations, ID protection and label readback.

**Compared**  The lab area and alias matched Core’s registry row. I queried live area and floor write keys. Neither the area command on 2026.12.2 nor the public setter takes occupancy_entity_id. This is a development-version difference.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_areas.py#L634) · [HA-MCP · area_messages.py L60](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/area_messages.py#L60) · [HA-MCP · area_messages.py L123](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/area_messages.py#L123) · [HA-MCP · area_reorder.py](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/area_reorder.py) · [Core dev · area_registry.py L42](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/area_registry.py#L42) · [Core dev · area_registry.py L112](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/area_registry.py#L112) · [Core dev · floor_registry.py L137](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/floor_registry.py#L137) · [Frontend · area_registry.ts L19](https://github.com/home-assistant/frontend/blob/0302df6d222575e917fff55844d7f6e7de6a536a/src/data/area/area_registry.ts#L19) · [Bridge · registries.py L110](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/websocket_api/registries.py#L110) · [HA-MCP · backup_registry_items.py L111](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/backup_registry_items.py#L111) · [Core 2026.12.2 · area_registry.py L42](https://github.com/home-assistant/core/blob/9bb855bb1b7c3ac0427c71e3f6a77af9b6a27dcd/homeassistant/components/config/area_registry.py#L42)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/registry/test_area_floor_tools_on_core.py#L154) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/areas/test_lifecycle.py#L57) · Issue references [#3101](https://github.com/homeassistant-ai/ha-mcp/issues/3101)

### 4. ha_remove_area_or_floor — No gap found

Both delete commands need only the registry ID. Core deletes synchronously and reports unknown IDs with invalid_info. The wrapper selects the registry and keeps backup and error context. No local cascade model found.

**Control**  Removed the lab area by ID. The area registry returned to its initial three rows.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_areas.py#L886) · [HA-MCP · tools_areas.py L920](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_areas.py#L920) · [Core dev · area_registry.py L94](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/area_registry.py#L94) · [Core dev · floor_registry.py L79](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/floor_registry.py#L79) · [Frontend · area_registry.ts L65](https://github.com/home-assistant/frontend/blob/0302df6d222575e917fff55844d7f6e7de6a536a/src/data/area/area_registry.ts#L65)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/registry/test_area_floor_tools_on_core.py#L186) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/areas/test_lifecycle.py#L92) · Issue references [#3101](https://github.com/homeassistant-ai/ha-mcp/issues/3101)

### 5. ha_manage_pipeline — Drift risk

Two field sets reconstruct pipeline fields and nullability. Process picks an engine for conversation/process and interprets speech and failure itself. Core has a pipeline runner, storage schema, delete, language, device and debug commands. Expose the registered surfaces and keep text conversation distinct from running a pipeline. PR #3356 was open.

**Compared**  The only pipeline row equaled assist_pipeline/pipeline/list. A time question produced speech and action_done. That exercises conversation processing. I did not run an audio pipeline or verify the full edit schema.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_assist_pipeline.py#L536) · [HA-MCP · tools_assist_pipeline.py L27](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_assist_pipeline.py#L27) · [HA-MCP · tools_assist_pipeline.py L40](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_assist_pipeline.py#L40) · [HA-MCP · tools_assist_pipeline.py L445](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_assist_pipeline.py#L445) · [Core dev · pipeline.py L51](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/assist_pipeline/pipeline.py#L51) · [Core dev · websocket_api.py L63](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/assist_pipeline/websocket_api.py#L63) · [Frontend · assist_pipeline.ts L380](https://github.com/home-assistant/frontend/blob/0302df6d222575e917fff55844d7f6e7de6a536a/src/data/assist_pipeline.ts#L380)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/test_tools_assist_pipeline.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/core/test_assist_pipeline.py#L136) · Issue references Patch76

### 6. ha_config_get_automation — Behavior gap

Storage reads cover raw IDs and unloaded entries. On the loaded YAML path the bridge reads raw_config alone. Core’s getter prefers raw_blueprint_inputs. For a blueprint automation this is the difference between the authored inputs and the expanded body. Retain both with source, redaction and hash details.

**Partial**  The package automation returned YAML provenance. For a separate stored blueprint, the public getter retained use_blueprint while ha_mcp_tools/loaded_config returned expanded triggers and actions. The manual run’s trace even returned both config and blueprint_inputs. No package-defined blueprint was installed.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_config_automations.py#L281) · [HA-MCP · tools_config_automations.py L250](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_config_automations.py#L250) · [Bridge · automation_config.py](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/automation_config.py) · [Bridge · loaded_config.py](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/loaded_config.py) · [Core dev · automation.py L56](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/automation.py#L56) · [Core dev · llm.py L129](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/automation/llm.py#L129) · [Frontend · automation.ts L421](https://github.com/home-assistant/frontend/blob/0302df6d222575e917fff55844d7f6e7de6a536a/src/data/automation.ts#L421) · [Bridge · loaded_config.py L145](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/loaded_config.py#L145) · [HA-MCP · tools_config_automations.py L353](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_config_automations.py#L353) · [Core 2026.12.2 · llm.py L156](https://github.com/home-assistant/core/blob/9bb855bb1b7c3ac0427c71e3f6a77af9b6a27dcd/homeassistant/components/automation/llm.py#L156) · [Bridge · loaded_config.py L68](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/loaded_config.py#L68)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/automation/test_yaml_defined_config.py#L205) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/automation/test_python_transform.py#L33) · Issue references [#2924](https://github.com/homeassistant-ai/ha-mcp/issues/2924)

### 7. ha_config_set_automation — Behavior gap

The server refuses an empty trigger list with scene.create and says it can never fire. Core permits an empty list and allows a forced run through automation.trigger. HA-MCP even exposes run_actions. The test enforces this special rejection. Make the misroute advice advisory and replace the nested action-key walk with native inspection. Keep locks and backup.

**Reproduced**  Direct create rejected an empty triggers list with scene.create. The bridge passed the identical body to Core validation and returned status ok. I saved it as a blueprint, checked every submitted field against the loaded body, then used run_actions. A finished trace and the new scene containing zone.home disprove the claim that this can never run.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_config_automations.py#L417) · [HA-MCP · tools_config_automations.py L1318](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_config_automations.py#L1318) · [HA-MCP · automation_action_validation.py L19](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/automation_action_validation.py#L19) · [Bridge · config_references.py L265](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/config_references.py#L265) · [Core dev · script.py L1950](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/helpers/script.py#L1950) · [Core dev · automation.py L62](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/automation.py#L62) · [HA-MCP · tools_config_automations.py L1383](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_config_automations.py#L1383) · [Core 2026.12.2 · config_validation.py L2012](https://github.com/home-assistant/core/blob/9bb855bb1b7c3ac0427c71e3f6a77af9b6a27dcd/homeassistant/helpers/config_validation.py#L2012) · [Core 2026.12.2 · config_validation.py L317](https://github.com/home-assistant/core/blob/9bb855bb1b7c3ac0427c71e3f6a77af9b6a27dcd/homeassistant/helpers/config_validation.py#L317) · [Core 2026.12.2 · services.py L34](https://github.com/home-assistant/core/blob/9bb855bb1b7c3ac0427c71e3f6a77af9b6a27dcd/homeassistant/components/automation/services.py#L34) · [HA-MCP · test_config_automation_validation.py L220](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/automation/test_config_automation_validation.py#L220)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/automation/test_take_control_of_blueprint.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/automation/test_python_transform.py#L14) · Issue references [#2924](https://github.com/homeassistant-ai/ha-mcp/issues/2924) [#3239](https://github.com/homeassistant-ai/ha-mcp/issues/3239)

### 8. ha_config_remove_automation — No gap found

The same registry and config resolution reaches Core’s ID-based delete and reload hook. The YAML boundary, protection against a missing ID, backup and wait are appropriate. Core’s automation LLM surface has no equivalent delete.

**Control**  Removed the empty-trigger control automation. Its entity disappeared from get_states. The separate snapshot reproduction was retained.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_config_automations.py#L1429) · [HA-MCP · component_automation.py](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/component_automation.py) · [Core dev · view.py L148](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/view.py#L148) · [Core dev · automation.py L24](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/automation.py#L24)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/automation/test_tools_config_automations.py#L454) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/automation/test_lifecycle.py#L306) · Issue references [#2924](https://github.com/homeassistant-ai/ha-mcp/issues/2924)

### 9. ha_manage_blueprints — Drift risk

The component reimplements Core’s blueprint getter, including store resolution and value.yaml(). List flattens metadata but keeps broader detail than Core’s compact list. Use the native getter and keep extra metadata, validation, consumers, substitution, import, save and delete. Preserve the restriction to paths found in the store.

**Control**  Listed four seeded blueprints, read motion_light.yaml with yaml_source core and saved three test blueprints. Both automation and script expansion worked. The getter duplication is a source finding.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_blueprints.py#L267) · [HA-MCP · tools_blueprints.py L169](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_blueprints.py#L169) · [HA-MCP · tools_blueprints.py L212](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_blueprints.py#L212) · [Bridge · blueprint_checks.py L62](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/blueprint_checks.py#L62) · [Core dev · websocket_api.py L80](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/blueprint/websocket_api.py#L80) · [Core dev · llm.py L94](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/blueprint/llm.py#L94) · [Frontend · blueprint.ts L117](https://github.com/home-assistant/frontend/blob/0302df6d222575e917fff55844d7f6e7de6a536a/src/data/blueprint.ts#L117) · [Core dev · llm.py L136](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/blueprint/llm.py#L136) · [Bridge · blueprint_checks.py L102](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/blueprint_checks.py#L102)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/automation/test_ha_manage_blueprints_actions.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/blueprints/test_blueprints.py#L5) · Issue references [#3284](https://github.com/homeassistant-ai/ha-mcp/issues/3284)

### 10. ha_config_get_calendar_events — No gap found

The frontend’s time-window REST route returns occurrence rows, which survive the result limit. Subscription is for ongoing updates. The LLM service presentation is not a replacement for occurrence identifiers needed by edit and delete.

**Control**  The local calendar returned the created event with its UID, then the revised summary and the same UID. The date window was empty after removal.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_calendar.py#L232) · [HA-MCP · tools_calendar.py L294](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_calendar.py#L294) · [Core dev · __init__.py L447](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/calendar/__init__.py#L447) · [Core dev · llm.py L65](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/calendar/llm.py#L65) · [Frontend · calendar.ts L88](https://github.com/home-assistant/frontend/blob/0302df6d222575e917fff55844d7f6e7de6a536a/src/data/calendar.ts#L88)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/test_tools_calendar_get.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/calendar/test_calendar.py#L5) · Issue references [#3138](https://github.com/homeassistant-ai/ha-mcp/issues/3138)

### 11. ha_config_set_calendar_event — Drift risk

Create and update reconstruct the editable event schema as fixed parameters. Update correctly nests event and targets the UID. Bind the event body to the registered schema. Retain the guard against silently widening a recurrence edit and the backup.

**Control**  Created an all-day event for 23 December, then changed its location and summary using the returned UID. Readback showed the change. Recurrences and schema drift remain untested.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_calendar.py#L380) · [HA-MCP · tools_calendar.py L122](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_calendar.py#L122) · [HA-MCP · tools_calendar.py L345](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_calendar.py#L345) · [Core dev · __init__.py L95](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/calendar/__init__.py#L95) · [Core dev · __init__.py L398](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/calendar/__init__.py#L398) · [Frontend · calendar.ts L185](https://github.com/home-assistant/frontend/blob/0302df6d222575e917fff55844d7f6e7de6a536a/src/data/calendar.ts#L185)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/test_tools_calendar_rrule.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/calendar/test_calendar.py#L6) · Issue references [#3138](https://github.com/homeassistant-ai/ha-mcp/issues/3138)

### 12. ha_config_remove_calendar_event — No gap found

UID, recurrence ID and range reach the same delete command as the editor. The range-without-occurrence refusal prevents accidentally deleting a series. Keep that protection even though Core accepts a string.

**Control**  Removed only the audit event by UID. Reading 22–25 December returned no events.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_calendar.py#L591) · [HA-MCP · tools_calendar.py L122](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_calendar.py#L122) · [Core dev · __init__.py L351](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/calendar/__init__.py#L351) · [Frontend · calendar.ts L202](https://github.com/home-assistant/frontend/blob/0302df6d222575e917fff55844d7f6e7de6a536a/src/data/calendar.ts#L202)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/test_tools_calendar_delete.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/calendar/test_calendar.py#L7) · Issue references [#3138](https://github.com/homeassistant-ai/ha-mcp/issues/3138)

### 13. ha_get_camera_image — No gap found

Still bytes come from camera_proxy or image_proxy. Camera sizing belongs to Core. The image endpoint does not promise resizing. MIME normalization and measured dimensions are presentation. Capabilities and streaming do not return equivalent still bytes.

**Control**  The demo camera returned a JPEG reported as 600 × 410 with width 120 requested. A requested width does not guarantee that the camera resizes the image.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_camera.py#L178) · [HA-MCP · tools_camera.py L154](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_camera.py#L154) · [HA-MCP · tools_camera.py L227](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_camera.py#L227) · [Core dev · __init__.py L390](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/camera/__init__.py#L390) · [Core dev · __init__.py L183](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/image/__init__.py#L183) · [Frontend · camera.ts L117](https://github.com/home-assistant/frontend/blob/0302df6d222575e917fff55844d7f6e7de6a536a/src/data/camera.ts#L117)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/test_tools_camera_image_entities.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/tools/test_camera.py#L1) · Issue references [#3055](https://github.com/homeassistant-ai/ha-mcp/issues/3055)

### 14. ha_config_get_dashboard — No gap found

Dashboard list, config and search use native reads. Describe loads installed card code. Nested-key search is explicitly heuristic and distinguishes unread content. Preserve that limitation and incomplete results for browser-only cards. No independent validity decision established here.

**Control**  Listing found both audit dashboards including the one registered through Core. After native reset it still listed the hyphenated dashboard. After ordinary deletion it no longer did.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_config_dashboards.py#L1553) · [HA-MCP · tools_config_dashboards.py L274](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_config_dashboards.py#L274) · [HA-MCP · tools_config_dashboards.py L1957](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_config_dashboards.py#L1957) · [Bridge · card_definitions.py](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/card_definitions.py) · [Bridge · dashboards.py](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/websocket_api/dashboards.py) · [Core dev · websocket.py](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/lovelace/websocket.py)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/dashboard/test_dashboard_get_no_config_routing.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/dashboards/test_lifecycle.py#L108) · Issue references [#2671](https://github.com/homeassistant-ai/ha-mcp/issues/2671)

### 15. ha_config_set_dashboard — Behavior gap

The tool says new paths require a hyphen. Stable Core’s create schema exposes allow_single_word and the collection honors it. The create builder has no way to send it. Use live metadata fields, separate from the card config. Retain optimistic hashes, patch routing and the backup.

**Reproduced**  Core rejected audit2632 without the flag. The tool rejected allow_single_word as an unknown parameter. Core accepted auditnative with allow_single_word=true and the tool listed it. Ordinary audit-2632 creation with a view succeeded.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_config_dashboards.py#L2415) · [HA-MCP · tools_config_dashboards.py L2422](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_config_dashboards.py#L2422) · [HA-MCP · tools_config_dashboards.py L3089](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_config_dashboards.py#L3089) · [HA-MCP · tools_config_dashboards.py L3168](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_config_dashboards.py#L3168) · [Bridge · dashboard_edit.py](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/dashboard_edit.py) · [Core dev · const.py L95](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/lovelace/const.py#L95) · [Core dev · dashboard.py L291](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/lovelace/dashboard.py#L291) · [Core 2026.12.2 · dashboard.py L291](https://github.com/home-assistant/core/blob/9bb855bb1b7c3ac0427c71e3f6a77af9b6a27dcd/homeassistant/components/lovelace/dashboard.py#L291) · [HA-MCP · test_set_dashboard_metadata.py L91](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/dashboard/test_set_dashboard_metadata.py#L91) · [HA-MCP · backup_dashboards.py L183](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/backup_dashboards.py#L183)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/dashboard/test_dashboard_write_not_sent.py#L119) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/dashboards/test_lifecycle.py#L77) · Issue references [#2737](https://github.com/homeassistant-ai/ha-mcp/issues/2737) [#2934](https://github.com/homeassistant-ai/ha-mcp/issues/2934)

### 16. ha_config_delete_dashboard — Behavior gap

The tool deletes a dashboard registration. Core separately deletes the saved configuration while retaining the dashboard. I found no corresponding reset operation in the checked dashboard pair. Provide a distinctly named, backed-up reset with readback. Never reinterpret ordinary delete as reset. The generic delete error also omits the native refusal code.

**Reproduced**  I verified the test dashboard’s one-view config before clearing it with Core’s lovelace/config/delete. Reading it then returned config_not_found while both lists retained the registration. Calling ha_config_delete_dashboard afterward removed the registration. This is a missing operation, not a failed ordinary delete.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_config_dashboards.py#L3596) · [HA-MCP · tools_config_dashboards.py L3645](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_config_dashboards.py#L3645) · [Core dev · websocket.py L172](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/lovelace/websocket.py#L172) · [Core dev · dashboard.py L164](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/lovelace/dashboard.py#L164) · [HA-MCP · tools_config_dashboards.py L3660](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_config_dashboards.py#L3660)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/dashboard/test_tools_config_dashboards.py#L7) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/dashboards/test_lifecycle.py#L185) · Issue references [#2737](https://github.com/homeassistant-ai/ha-mcp/issues/2737) [#2934](https://github.com/homeassistant-ai/ha-mcp/issues/2934)

### 17. ha_config_list_dashboard_resources — No gap found

List copies the whole native row before adding inline decoding, sizes, hashes and pagination. YAML mode and content budget are disclosed. A newly returned row key survives.

**Compared**  The resource list matched lovelace/resources for the CSS test row. Both lists were empty after removal.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_resources.py#L175) · [HA-MCP · tools_resources.py L256](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_resources.py#L256) · [HA-MCP · resource_codec.py L302](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/resource_codec.py#L302) · [Core dev · resources.py L170](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/lovelace/resources.py#L170)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/test_tools_resources.py#L214) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/dashboards/test_resources.py#L45) · Issue references [#2737](https://github.com/homeassistant-ai/ha-mcp/issues/2737)

### 18. ha_config_set_dashboard_resource — Drift risk

URL resource types reach Core as strings, but create/update success rebuilds a response from the submitted type or URL and the returned ID. Preserve the stored result, with the existing inline size and content protections. The inline MIME map is a codec requirement.

**Compared**  A URL resource write returned resource_id, resource_type and url. Its ID, type and path matched the stored Core row. The reconstructed response lost no tested value.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_resources.py#L303) · [HA-MCP · tools_resources.py L513](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_resources.py#L513) · [HA-MCP · tools_resources.py L573](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_resources.py#L573) · [HA-MCP · tools_resources.py L753](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_resources.py#L753) · [Core dev · resources.py L135](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/lovelace/resources.py#L135) · [Core dev · const.py L48](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/lovelace/const.py#L48)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/test_tools_resources.py#L76) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/dashboards/test_resources.py#L58) · Issue references [#2737](https://github.com/homeassistant-ai/ha-mcp/issues/2737) [#2934](https://github.com/homeassistant-ai/ha-mcp/issues/2934)

### 19. ha_config_delete_dashboard_resource — No gap found

The storage collection owns deletion by resource ID. The wrapper checks storage mode and preserves backup and refusal handling. No additional resource type validation is needed on removal.

**Control**  Deleted the CSS resource using its returned ID. Core and MCP both returned an empty resource list.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_resources.py#L876) · [HA-MCP · tools_resources.py L922](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_resources.py#L922) · [Core dev · resources.py L57](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/lovelace/resources.py#L57) · [Core dev · collection.py](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/helpers/collection.py)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/test_tools_resources_core_errors.py#L97) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/dashboards/test_resources.py#L118) · Issue references [#2737](https://github.com/homeassistant-ai/ha-mcp/issues/2737)

### 20. ha_get_dashboard_screenshot — HA-MCP owned

Screenshot rendering operates on the actual dashboard. Viewports, zoom, rendering delay and image format are capture controls. The Lovelace configuration API does not render pixels. Keep the opt-in gate.

**Source only**  This embedded server did not advertise screenshot rendering.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_dashboard_screenshot.py#L116) · [HA-MCP · tools_dashboard_screenshot.py L307](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_dashboard_screenshot.py#L307) · [Frontend · lovelace.ts](https://github.com/home-assistant/frontend/blob/0302df6d222575e917fff55844d7f6e7de6a536a/src/data/lovelace.ts)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/dashboard/test_dashboard_screenshot_tool.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/tools/test_dashboard_screenshot_sidecar.py#L20) · Issue references [#2934](https://github.com/homeassistant-ai/ha-mcp/issues/2934)

### 21. ha_get_device — Drift risk

Full rows, linked devices and composite split recovery are native. Zigbee identity inference still parses MQTT names and IEEE suffixes locally. Prefer native identifiers and integration diagnostics, label any unavoidable heuristic. The optional summary has a full escape path. Device inventory cannot cover device-less entities.

**Control**  Full inventory returned two of 96 devices on the requested page. Looking up light.bed_light returned its device. No MQTT Zigbee heuristic was exercised.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_registry.py#L698) · [HA-MCP · tools_registry.py L52](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_registry.py#L52) · [HA-MCP · tools_registry.py L126](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_registry.py#L126) · [HA-MCP · tools_registry.py L447](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_registry.py#L447) · [Bridge · registry.py L513](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/websocket_api/registry.py#L513) · [Core dev · device_registry.py L107](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/device_registry.py#L107) · [Frontend · ws-device_registry.ts L83](https://github.com/home-assistant/frontend/blob/0302df6d222575e917fff55844d7f6e7de6a536a/src/data/ws-device_registry.ts#L83)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/registry/test_device_tools_on_core.py#L3) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/registry/test_device_registry.py#L4) · Issue references [#3042](https://github.com/homeassistant-ai/ha-mcp/issues/3042)

### 22. ha_set_device — Drift risk

The updater accepts only four manually mapped fields, including name_by_user. Those match today’s update command. Derive the write contract from the registered schema and return the updated entry. Preserve clear intent, preflight and backup. No missing current field established.

**Compared**  Core’s registered update keys were device_id plus area_id, disabled_by, labels and name_by_user. Assigned an audit label to the demo light’s device and read it back. No current writable field gap found.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_registry.py#L855) · [HA-MCP · tools_registry.py L596](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_registry.py#L596) · [HA-MCP · tools_registry.py L675](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_registry.py#L675) · [Core dev · device_registry.py L153](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/device_registry.py#L153) · [Core dev · llm.py](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/llm.py) · [Bridge · registries.py L110](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/websocket_api/registries.py#L110)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/registry/test_ha_set_device_registry_refs.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/registry/test_device_update.py#L4) · Issue references [#3042](https://github.com/homeassistant-ai/ha-mcp/issues/3042)

### 23. ha_remove_device — No gap found

The tool uses the current remove command after resolving the ID. Core owns composite restrictions, integration removal and refusal. The older remove_config_entry alias supplies no missing general deletion capability.

**Refusal only**  A nonexistent device ID returned RESOURCE_NOT_FOUND. I left seeded devices intact. No successful device removal or composite-device refusal was tested.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_registry.py#L958) · [HA-MCP · tools_registry.py L407](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_registry.py#L407) · [HA-MCP · tools_registry.py L991](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_registry.py#L991) · [Core dev · device_registry.py L220](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/device_registry.py#L220)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/registry/test_ha_remove_device_component_routing.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/registry/test_device_registry.py#L5) · Issue references [#3042](https://github.com/homeassistant-ai/ha-mcp/issues/3042)

### 24. ha_manage_energy_prefs — Behavior gap

Dev only. Core’s LLM update can reuse or allocate fixed-cost IDs when omitted. HA-MCP sends the save_prefs shape, which requires an ID. Use Core’s normalization where available. Retain original preference keys, live previews, duplicate prevention, metadata, panel suggestions and readback hashes. Stable lacks that new fixed-cost path.

**Control**  Core energy/get_prefs returned not_found for a fresh installation. The tool supplied empty preference lists and schema information. Stable cannot establish the Core development fixed-cost behavior.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_energy.py#L127) · [HA-MCP · tools_energy.py L53](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_energy.py#L53) · [HA-MCP · tools_energy.py L348](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_energy.py#L348) · [HA-MCP · energy_preferences.py](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/energy_preferences.py) · [Bridge · core_contract.py L91](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/core_contract.py#L91) · [Bridge · energy_suggestions.py L77](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/energy_suggestions.py#L77) · [Core dev · llm.py L279](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/energy/llm.py#L279) · [Core dev · websocket_api.py](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/energy/websocket_api.py) · [Core dev · llm.py L233](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/energy/llm.py#L233) · [Core dev · data.py L930](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/energy/data.py#L930) · [Core dev · websocket_api.py L133](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/energy/websocket_api.py#L133)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/test_tools_energy.py#L72) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/tools/test_tools_energy.py#L2) · Issue references [#3235](https://github.com/homeassistant-ai/ha-mcp/issues/3235) [#2684](https://github.com/homeassistant-ai/ha-mcp/issues/2684) [#2685](https://github.com/homeassistant-ai/ha-mcp/issues/2685)

### 25. ha_set_entity — Drift risk

The server implements the editor’s main-entity name and area behavior and builds registry changes by field. Use the installed editor behavior or an equivalent Core operation. Preserve option phases, device rename, exposure controls, bulk limits, locking and partial-write reporting.

**Compared**  I disabled the test input_boolean. Core’s entity registry and the MCP getter agreed on disabled_by=user and device_id=null. I inspected registered update keys. Name and area propagation remain untested.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_entities.py#L982) · [HA-MCP · entity_update_fields.py L165](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/entity_update_fields.py#L165) · [HA-MCP · entity_update_fields.py L252](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/entity_update_fields.py#L252) · [HA-MCP · tools_entities.py L807](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_entities.py#L807) · [Frontend · entity-registry-settings-editor.ts L1794](https://github.com/home-assistant/frontend/blob/0302df6d222575e917fff55844d7f6e7de6a536a/src/panels/config/entities/entity-registry-settings-editor.ts#L1794) · [Core dev · entity_registry.py](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/entity_registry.py)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/registry/test_entity_registry_wide.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/entities/test_entity_management.py#L27) · Issue references [#3046](https://github.com/homeassistant-ai/ha-mcp/issues/3046)

### 26. ha_remove_entity — Drift risk

The delete itself is native. The single-entity preflight infers a stored helper from a fixed platform list, unique_id and a second list call. Bulk bypasses that diagnosis. Resolve ownership from the live collection in the component. Keep per-ID outcomes and unsent tracking.

**Compared**  Removing the test input_button entity warned that its storage helper would remain. The collection still contained it. Deleting that helper separately emptied the collection. The warning was accurate in this case.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_entities.py#L1760) · [HA-MCP · entity_removal.py L40](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/entity_removal.py#L40) · [HA-MCP · entity_removal.py L80](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/entity_removal.py#L80) · [HA-MCP · storage_helper_types.py L14](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/storage_helper_types.py#L14) · [Core dev · entity_registry.py L329](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/entity_registry.py#L329) · [Bridge · helper_collections.py L107](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/helper_collections.py#L107)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/registry/test_remove_entity_error_code.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/entities/test_entity_remove.py#L1)

### 27. ha_get_entity_exposure — Retired alias

The retired name routes to ha_get_entity. The adapter asks Core about a supplied assistant before dropping that argument. Registry options and exposure reads are the active path. This verdict covers the alias only. The parent tool is unchecked.

**Control**  The retired name was absent from tools/list. Calling it directly for light.bed_light returned an entity entry with a rename warning for ha_get_entity.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/renamed_tools.py#L117) · [HA-MCP · renamed_tools.py L52](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/renamed_tools.py#L52) · [HA-MCP · renamed_tool_middleware.py L71](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/renamed_tool_middleware.py#L71) · [HA-MCP · entity_exposure.py L115](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/entity_exposure.py#L115) · [Core dev · entity_registry.py](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/entity_registry.py)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/test_renamed_tool_middleware.py#L104) · Issue references [#3046](https://github.com/homeassistant-ai/ha-mcp/issues/3046)

### 28. ha_list_files — HA-MCP owned

List and pattern matching are privileged component services. Tool-entry availability, caller token, allowed roots and traversal rules are HA-MCP access controls. No equivalent general-purpose Core directory browser was identified.

**Control**  Listed the configured custom_packages folder and found the seeded YAML definition. A filtered www listing confirmed removal of the test CSS file.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_filesystem.py#L524) · [Bridge · __init__.py L204](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/__init__.py#L204)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/files/test_tools_filesystem.py#L38) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/filesystem/test_file_operations.py#L2)

### 29. ha_read_file — HA-MCP owned

Raw file, tail and YAML path reads depend on operator-authorized files. Preserve content limits and visibility checks. A Core loaded-config view cannot give the original file or comments.

**Control**  Read the seeded package file and the newly written CSS file. The package contained both the test automation and script definitions.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_filesystem.py#L614) · [Bridge · __init__.py L212](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/__init__.py#L212) · [HA-MCP · config_file_visibility.py](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/config_file_visibility.py) · [Bridge · yaml_find.py L19](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/yaml_find.py#L19)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/visibility/test_hidden_config_file_reads.py#L186) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/filesystem/test_yaml_read.py#L43) · Issue references [#3173](https://github.com/homeassistant-ai/ha-mcp/issues/3173)

### 30. ha_write_file — No gap found

The tools entry owns literal writes and guarded edits. The post-action path inspects configured platforms and available services and distinguishes reload, failure and restart. Keep edit capability detection, backups and the separate custom-template path.

**Control**  Created a new 17-byte CSS file under www and read it through the file tool. The temporary dashboard resource used that path.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_filesystem.py#L743) · [HA-MCP · tools_filesystem.py L426](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_filesystem.py#L426) · [Bridge · file_ops.py L44](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/file_ops.py#L44) · [Bridge · file_post_action.py L54](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/file_post_action.py#L54) · [Core dev · config.py](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/config.py)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/files/test_ha_write_file_edits.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/filesystem/test_write_file_edits.py#L1) · Issue references [#2976](https://github.com/homeassistant-ai/ha-mcp/issues/2976) [#3196](https://github.com/homeassistant-ai/ha-mcp/issues/3196)

### 31. ha_delete_file — HA-MCP owned

Confirmation, allowed paths, backups and deletion belong to the privileged component. Deleting an arbitrary file is different from deleting a Core collection item. No copied Core file-deletion contract found.

**Control**  Deleted only the generated CSS file with confirmation. A filtered directory listing returned zero matches.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_filesystem.py#L915) · [Bridge · __init__.py L239](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/__init__.py#L239) · [Bridge · file_post_action.py](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/file_post_action.py)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/files/test_tools_filesystem.py#L38) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/filesystem/test_file_operations.py#L2) · Issue references [#3196](https://github.com/homeassistant-ai/ha-mcp/issues/3196)

### 32. ha_config_list_groups — No gap found

Group-domain states come from the snapshot or native states. The wrapper retains other attributes and state keys while exposing members and filling display defaults. This covers legacy groups. Config-entry group helpers belong to the flow tools.

**Compared**  The group-domain list included group.audit2632. The light group appeared separately in helper flows. Core related search included both.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_groups.py#L119) · [HA-MCP · tools_groups.py L169](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_groups.py#L169) · [HA-MCP · tools_groups.py L180](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_groups.py#L180) · [Core dev · __init__.py](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/group/__init__.py) · [Core dev · services.py L101](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/group/services.py#L101) · [Frontend · group.ts](https://github.com/home-assistant/frontend/blob/0302df6d222575e917fff55844d7f6e7de6a536a/src/data/group.ts)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/test_tools_groups.py#L112) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/groups/test_lifecycle.py#L41) · Issue references [#2824](https://github.com/homeassistant-ai/ha-mcp/issues/2824)

### 33. ha_config_set_group — Drift risk

The request manually reconstructs six optional service arguments and renames all. Derive the payload from group.set and preserve the existing pre-read, create versus update reporting and wait. The remove-only-on-create warning follows a real Core behavior.

**Compared**  Created a classic group with light.bed_light. Core exposed object_id, name, icon, entities, add_entities, remove_entities and all. No missing parameter was demonstrated.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_groups.py#L250) · [HA-MCP · tools_groups.py L342](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_groups.py#L342) · [Core dev · services.py L101](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/group/services.py#L101) · [Core dev · services.py L137](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/group/services.py#L137) · [Core dev · services.yaml](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/group/services.yaml)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/test_tools_groups.py#L220) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/groups/test_lifecycle.py#L70) · Issue references [#2824](https://github.com/homeassistant-ai/ha-mcp/issues/2824)

### 34. ha_config_remove_group — No gap found

Core only logs a missing group. The state precheck prevents false success. The actual remove uses the single object ID, then waits for disappearance when requested. No local emulation of membership changes needed.

**Control**  Removed the classic test group using its object ID and checked that it left the state list. The separate light group remained.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_groups.py#L425) · [HA-MCP · tools_groups.py L467](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_groups.py#L467) · [Core dev · services.py L131](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/group/services.py#L131)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/test_tools_groups.py#L467) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/groups/test_lifecycle.py#L183) · Issue references [#2824](https://github.com/homeassistant-ai/ha-mcp/issues/2824)

### 35. ha_get_hacs_info — Behavior gap

The Marketplace table declares id as a filterable column. The local text-search tuple omits it. Direct repository lookup by ID is a different path. Use the panel’s searchable data for text queries. Keep native detail, releases, critical and removed records.

**Reproduced**  The catalog listed repository 1330581325. Text search by eigger/hass-kocom-smarthome found one row, search by the numeric string found zero, and info by that ID succeeded. The UI filter comparison comes from frontend source. I did not interact with the browser.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_hacs.py#L108) · [HA-MCP · hacs_reads.py L29](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/hacs_reads.py#L29) · [HA-MCP · hacs_reads.py L49](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/hacs_reads.py#L49) · [Core dev · repositories.py L65](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/marketplace/websocket/repositories.py#L65) · [Frontend · repository.ts L62](https://github.com/home-assistant/frontend/blob/0302df6d222575e917fff55844d7f6e7de6a536a/src/data/marketplace/repository.ts#L62) · [Frontend · ha-marketplace-dashboard.ts L834](https://github.com/home-assistant/frontend/blob/0302df6d222575e917fff55844d7f6e7de6a536a/src/panels/marketplace/dashboards/ha-marketplace-dashboard.ts#L834)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/test_hacs_marketplace.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/hacs/test_hacs.py#L2) · Issue references [#3167](https://github.com/homeassistant-ai/ha-mcp/issues/3167)

### 36. ha_manage_hacs — No gap found

Install, version, beta, refresh, removal and acknowledgements use Marketplace commands. The apparent missing GitHub connect command starts the same reconfigure flow the tool opens. Preserve step binding, progress, readback, replacement confirmation and HA-MCP’s own repository safeguards.

**Source only**  The Marketplace checks used the read tool. No Marketplace installation, repository change or credential flow was needed.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_hacs.py#L272) · [HA-MCP · hacs_writes.py L145](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/hacs_writes.py#L145) · [HA-MCP · hacs_github.py L31](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/hacs_github.py#L31) · [HA-MCP · hacs_source.py](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/hacs_source.py) · [Core dev · __init__.py L130](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/marketplace/websocket/__init__.py#L130) · [Core dev · repository.py L265](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/marketplace/websocket/repository.py#L265) · [Frontend · websocket.ts L73](https://github.com/home-assistant/frontend/blob/0302df6d222575e917fff55844d7f6e7de6a536a/src/data/marketplace/websocket.ts#L73)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/test_hacs_actions.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/hacs/test_hacs.py#L2) · Issue references [#3167](https://github.com/homeassistant-ai/ha-mcp/issues/3167)

### 37. ha_config_list_helpers — Drift risk

Forms and flow domains are live. The storage versus flow split still depends on two copies of the frontend helper domains plus three extra collections. Tests comparing copies detect drift only afterward. Discover collection owners once and keep an explicit tool scope for unrelated stores.

**Compared**  The input_boolean form came from core_schema. I also read the light-group form, listed the flow-created group and checked a storage helper before and after removal. No new unclassified domain was available.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_config_helpers.py#L97) · [HA-MCP · tools_config_helpers.py L254](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_config_helpers.py#L254) · [HA-MCP · listing.py L173](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/config_helpers/listing.py#L173) · [HA-MCP · storage_helper_types.py L14](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/storage_helper_types.py#L14) · [Bridge · helper_collections.py L28](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/helper_collections.py#L28) · [Frontend · const.ts L12](https://github.com/home-assistant/frontend/blob/0302df6d222575e917fff55844d7f6e7de6a536a/src/panels/config/helpers/const.ts#L12) · [Core dev · collection.py](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/helpers/collection.py)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/helpers/test_helpers_list_scrub_warning.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/automation/test_helpers.py#L1055) · Issue references [#2648](https://github.com/homeassistant-ai/ha-mcp/issues/2648)

### 38. ha_config_set_helper — Drift risk

The live validator and one-step flows are the right path. Static classification happens before dispatch, so a new storage helper can still go to a flow. Reuse collection discovery for routing, schema and writes. Preserve suggested values, target binding, snapshots and post-write checks.

**Control**  The storage path created an input_boolean and input_button. The group flow produced a config entry. A local_todo helper request was refused as outside the helper catalog. This alone establishes no routing bug.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_config_helpers.py#L541) · [HA-MCP · tools_config_helpers.py L804](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_config_helpers.py#L804) · [HA-MCP · typed_config.py L20](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/config_helpers/typed_config.py#L20) · [Bridge · helper_collections.py L107](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/helper_collections.py#L107) · [Bridge · flow_step.py L134](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/flow_step.py#L134) · [Core dev · llm.py L768](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/llm.py#L768) · [Frontend · const.ts L12](https://github.com/home-assistant/frontend/blob/0302df6d222575e917fff55844d7f6e7de6a536a/src/panels/config/helpers/const.ts#L12)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/helpers/test_helper_flow_steps_real_core.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/config/test_helper_crud.py#L91) · Issue references [#2648](https://github.com/homeassistant-ai/ha-mcp/issues/2648)

### 39. ha_remove_helpers_integrations — Drift risk

Storage deletion versus entry and subentry removal still branches on SIMPLE_HELPER_TYPES. Ask the same live owner used for listing and writing. Keep explicit confirmation and verify the targeted item disappeared.

**Control**  Deleted the audit button by storage ID with confirmation. The helper list went from one to zero. The config-entry and subentry removal branches were not exercised.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_integrations.py#L1466) · [HA-MCP · tools_integrations.py L1656](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_integrations.py#L1656) · [HA-MCP · tools_integrations.py L1684](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_integrations.py#L1684) · [HA-MCP · storage_helper_types.py L14](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/storage_helper_types.py#L14) · [Bridge · helper_collections.py](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/helper_collections.py) · [Core dev · config_entries.py](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/config_entries.py)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/helpers/test_component_registry_lookup_real_core.py#L3) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/automation/test_helpers.py#L212) · Issue references [#2695](https://github.com/homeassistant-ai/ha-mcp/issues/2695)

### 40. ha_get_history — No gap found

The Core LLM history query selects a compact statistics period. It cannot replace raw history or explicit statistic types, units and pages. HA-MCP uses native recorder rows, conversion and summary commands. Compact expansion retains unknown fields. The conservative scan estimator is an explicit workload policy.

**Control**  A bounded zone.home history request returned native history data. Statistics aggregation and other recorder branches remain source-reviewed.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_history.py#L171) · [HA-MCP · tools_history.py L123](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_history.py#L123) · [HA-MCP · history_response.py L32](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/history_response.py#L32) · [HA-MCP · statistics_reads.py L182](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/statistics_reads.py#L182) · [Bridge · core_contract.py L238](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/core_contract.py#L238) · [Bridge · history_page.py](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/history_page.py) · [Core dev · llm.py L188](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/history/llm.py#L188) · [Core dev · websocket_api.py](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/recorder/websocket_api.py)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/history/test_history_helpers.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/core/test_history.py#L2) · Issue references [#2684](https://github.com/homeassistant-ai/ha-mcp/issues/2684) [#2685](https://github.com/homeassistant-ai/ha-mcp/issues/2685)

### 41. ha_manage_logs — No gap found

The fixed actions scope permitted operations. In the recorder surface I compared, statistics reads and database usage also have dedicated history and health paths. Generic data reaches native services or registered commands. Keep permission boundaries, metadata readback and the recorder drain. I found no missing current management field.

**Control**  The describe operation reported recorder/list_statistic_ids as available and returned its schema. No purge or recorder mutation was issued.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_logs_manage.py#L395) · [HA-MCP · tools_logs_manage.py L37](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_logs_manage.py#L37) · [HA-MCP · tools_logs_manage.py L101](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_logs_manage.py#L101) · [Bridge · recorder_status.py](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/recorder_status.py) · [Core dev · websocket_api.py](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/recorder/websocket_api.py) · [Core dev · __init__.py](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/logger/__init__.py)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/test_tools_logs_manage.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/core/test_logs_manage.py#L1) · Issue references [#3165](https://github.com/homeassistant-ai/ha-mcp/issues/3165)

### 42. ha_get_automation_traces — Drift risk

List, detail and context lookup use native traces. Empty-run diagnosis assumes recording is enabled when the raw trace block or stored_traces is absent and coerces the count itself. Read effective trace settings. Keep section projection and logbook correlation. Debugger controls are separate writes.

**Compared**  The manually run automation returned one finished trace. The unused blueprint automation returned zero traces and trace_storage_enabled=true. The detailed snapshot trace preserved blueprint_inputs separately. I did not force an unusual trace setting.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_traces.py#L206) · [HA-MCP · tools_traces.py L486](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_traces.py#L486) · [HA-MCP · trace_lookup.py L224](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/trace_lookup.py#L224) · [HA-MCP · trace_diagnostics.py L109](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/trace_diagnostics.py#L109) · [Core dev · __init__.py L36](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/trace/__init__.py#L36) · [Core dev · const.py L19](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/trace/const.py#L19) · [Core dev · llm.py L136](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/trace/llm.py#L136) · [Frontend · trace.ts L216](https://github.com/home-assistant/frontend/blob/0302df6d222575e917fff55844d7f6e7de6a536a/src/data/trace.ts#L216)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/automation/test_tools_traces.py#L105) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/automation/test_traces_context.py#L80) · Issue references [#3003](https://github.com/homeassistant-ai/ha-mcp/issues/3003)

### 43. ha_get_logs — Drift risk

The issue’s reopened note understates current code. Logbook uses Core’s processor and there are now raw, Supervisor and merged windows. The component imports parsing helpers but implements its own ordering boundary and continuation algorithm. Delegate overlapping queries to Core and isolate exact windows, byte limits and source attribution. Verify collisions across pages before removing any local paging.

**Compared**  Read Logbook, system entries, raw Core logs, Supervisor service logs and an app log. The combined fixed window contained 58 Core and 12 Supervisor records. All 22 pages at limit 3 concatenated to the same 70 ordered records as limit 100. No paging loss reproduced. Both reads used the wrapper.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_logs.py#L380) · [HA-MCP · log_sources_logbook.py L349](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/log_sources_logbook.py#L349) · [Bridge · logbook.py](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/websocket_api/logbook.py) · [Bridge · log_time_window.py L97](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/log_time_window.py#L97) · [Bridge · core_log_records.py L12](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/core_log_records.py#L12) · [Bridge · system_log_entries.py L56](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/system_log_entries.py#L56) · [Core dev · llm.py L295](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/system_log/llm.py#L295) · [Core dev · llm.py](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/hassio/llm.py) · [Supervisor · host.py L308](https://github.com/home-assistant/supervisor/blob/fdf6e2b0cdc0dcf30803a728899495cff892306c/supervisor/api/host.py#L308) · [Core dev · stream.py L286](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/system_log/stream.py#L286)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/test_tools_logs_fault_log.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/tools/test_logbook.py#L2) · Issue references [#2770](https://github.com/homeassistant-ai/ha-mcp/issues/2770)

### 44. ha_set_integration — Drift risk

Flow steps and arbitrary settings are forwarded, with protected entry IDs. The settings success path selects only config_entry and require_restart from the outer answer. Preserve that whole native result. Keep the separate entry-state, logging, ignore, subentry and command safeguards. No missing current settings key established. The log-level path also maps DEFAULT to the frontend’s NOTSET value.

**Compared**  Renamed the new light-group entry. The returned entry exactly matched config_entries/get. The current response did not demonstrate the suspected future field loss.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_integrations.py#L1021) · [HA-MCP · integration_entry_settings.py L97](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/integration_entry_settings.py#L97) · [HA-MCP · integration_entry_state.py L28](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/integration_entry_state.py#L28) · [HA-MCP · integration_ws_commands.py L480](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/integration_ws_commands.py#L480) · [Bridge · flow_step.py L134](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/flow_step.py#L134) · [Core dev · config_entries.py](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/config_entries.py) · [Core dev · llm.py L768](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/llm.py#L768) · [HA-MCP · integration_entry_state.py L57](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/integration_entry_state.py#L57) · [Core dev · helpers.py L155](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/logger/helpers.py#L155)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/integrations/test_integration_flow_steps.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/integrations/test_integration_management.py#L50) · Issue references [#2930](https://github.com/homeassistant-ai/ha-mcp/issues/2930) [#3242](https://github.com/homeassistant-ai/ha-mcp/issues/3242)

### 45. ha_get_system_health — Drift risk

The wrapper rebuilds repair translation keys and interpolates text that Core’s repairs tool already produces. Use its native presentation where available and enrich alongside it. Keep pending-section tracking, repair data, entry health, recorder and hardware diagnostics that system information alone does not cover.

**Compared**  All seven repair domain and issue ID pairs matched repairs/list_issues. Each tool row had a title. I did not compare every translated message or language.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_system.py#L465) · [HA-MCP · system_health_sections.py L92](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/system_health_sections.py#L92) · [HA-MCP · system_health_sections.py L155](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/system_health_sections.py#L155) · [HA-MCP · system_health_sections.py L200](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/system_health_sections.py#L200) · [Core dev · llm.py L64](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/repairs/llm.py#L64) · [Core dev · llm.py L40](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/system_health/llm.py#L40) · [Bridge · config_entry_health.py](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/config_entry_health.py)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/test_tools_system_health_sections.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/system/test_system_tools.py#L11) · Issue references [#3075](https://github.com/homeassistant-ai/ha-mcp/issues/3075) [#3242](https://github.com/homeassistant-ai/ha-mcp/issues/3242)

### 46. ha_config_get_label — Behavior gap

List and single lookup retain the rows. The no-component list refusal passes error text through SERVICE_CALL_FAILED but loses error_code. This also affects label update preflight. Retain the native code. The diagnostic for a malformed successful list is separate and useful.

**Control**  A single-label read exactly matched the native label row. The non-component refusal branch did not run.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_labels.py#L568) · [HA-MCP · tools_labels.py L635](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_labels.py#L635) · [Bridge · registries.py L29](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/websocket_api/registries.py#L29) · [Core dev · label_registry.py L28](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/label_registry.py#L28) · [Core dev · llm.py L1956](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/llm.py#L1956) · [HA-MCP · tools_labels.py L84](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_labels.py#L84) · [HA-MCP · component_registries.py L167](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/component_registries.py#L167) · [HA-MCP · rest_client.py L1835](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/client/rest_client.py#L1835)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/registry/test_label_category_tools_on_core.py#L185) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/config/test_label_crud.py#L27) · Issue references [#3078](https://github.com/homeassistant-ai/ha-mcp/issues/3078)

### 47. ha_config_set_label — Drift risk

The create/update builder names color, icon, description and name separately. They match current Core. Use the registered fields so the next addition is reachable. Keep clear semantics and the separate area assignment, verification and partial-success logic.

**Compared**  Created a label with name, description, color and icon. All four fields were registered and the result matched Core. No missing current field found.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_labels.py#L683) · [HA-MCP · tools_labels.py L514](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_labels.py#L514) · [HA-MCP · tools_labels.py L546](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_labels.py#L546) · [Bridge · registries.py L110](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/websocket_api/registries.py#L110) · [Core dev · label_registry.py L98](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/label_registry.py#L98) · [Core dev · llm.py L1981](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/llm.py#L1981) · [Bridge · registries.py L110](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/websocket_api/registries.py#L110)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/registry/test_label_area_assignment.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/config/test_label_crud.py#L54) · Issue references [#3078](https://github.com/homeassistant-ai/ha-mcp/issues/3078)

### 48. ha_config_remove_label — No gap found

Removal delegates the label ID to the registry and lets Core handle missing IDs. The backup’s inability to reconstruct every prior assignment is disclosed. No copied cascade found.

**Control**  Removed the test label. Core returned an empty label registry.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_labels.py#L799) · [HA-MCP · tools_labels.py L837](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_labels.py#L837) · [Core dev · label_registry.py L76](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/label_registry.py#L76) · [Core dev · llm.py L2044](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/llm.py#L2044)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/registry/test_label_category_tools_on_core.py#L480) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/config/test_label_crud.py#L106)

### 49. ha_config_get_category — Behavior gap

Scoped rows use Core’s own serializer. The failed no-component list branch substitutes SERVICE_CALL_FAILED and keeps the error message without the native error code. Preserve the refusal code in the same way as the update path.

**Control**  The scoped category matched the native automation category row. A component-free refusal remains untested.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_categories.py#L70) · [HA-MCP · tools_categories.py L112](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_categories.py#L112) · [Bridge · registries.py L202](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/websocket_api/registries.py#L202) · [Core dev · category_registry.py L25](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/category_registry.py#L25) · [Frontend · category_registry.ts L23](https://github.com/home-assistant/frontend/blob/0302df6d222575e917fff55844d7f6e7de6a536a/src/data/category_registry.ts#L23) · [HA-MCP · component_registries.py L196](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/component_registries.py#L196) · [HA-MCP · rest_client.py L1835](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/client/rest_client.py#L1835)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/registry/test_label_category_tools_on_core.py#L423) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/categories/test_category_crud.py#L26)

### 50. ha_config_set_category — Drift risk

The create/update builder enumerates name and icon. Use live create and update fields with scope and ID protected. The extra lookup on ambiguous invalid_info is justified because Core uses it for missing IDs and bad data.

**Compared**  Created an automation category with icon and name. The registered create keys were scope, name and icon. The row matched Core.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_categories.py#L203) · [HA-MCP · tools_categories.py L269](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_categories.py#L269) · [HA-MCP · tools_categories.py L292](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_categories.py#L292) · [Core dev · category_registry.py L46](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/category_registry.py#L46) · [Core dev · category_registry.py L99](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/category_registry.py#L99) · [Frontend · category_registry.ts L77](https://github.com/home-assistant/frontend/blob/0302df6d222575e917fff55844d7f6e7de6a536a/src/data/category_registry.ts#L77)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/registry/test_label_category_tools_on_core.py#L61) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/categories/test_category_crud.py#L56) · Issue references [#3078](https://github.com/homeassistant-ai/ha-mcp/issues/3078)

### 51. ha_config_remove_category — No gap found

Scope and ID reach the native delete handler. Its invalid_info branch specifically denotes a missing category. No local field or cascade reconstruction found.

**Control**  Removed only the new automation category. The scoped native list returned zero rows.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_categories.py#L354) · [HA-MCP · tools_categories.py L393](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_categories.py#L393) · [Core dev · category_registry.py L74](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/category_registry.py#L74) · [Frontend · category_registry.ts L89](https://github.com/home-assistant/frontend/blob/0302df6d222575e917fff55844d7f6e7de6a536a/src/data/category_registry.ts#L89)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/registry/test_label_category_tools_on_core.py#L492) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/categories/test_category_crud.py#L107)

### 52. ha_manage_radio — Drift risk

Schemas, command dispatch and service descriptions are live, but S2 guidance manually matches two literal driver-event strings to follow-up operations. Reuse the upstream event definitions where available or isolate the hints as optional. The radio-wide inventory and protected services add capabilities beyond a single integration entry. Preserve confirmations and credential filtering. The current dispatcher landed in #3292.

**Control**  Both Thread and Z-Wave discovery returned empty registrations with warnings. No inclusion or S2 event was available to test the hand-coded hints.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_radio.py#L111) · [HA-MCP · tools_radio.py L34](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_radio.py#L34) · [HA-MCP · tools_radio.py L223](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_radio.py#L223) · [HA-MCP · integration_ws_commands.py L480](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/integration_ws_commands.py#L480) · [Core dev · connection.py](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/websocket_api/connection.py) · [Core dev · websocket_api.py](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/otbr/websocket_api.py) · [HA-MCP · integration_ws_commands.py L73](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/integration_ws_commands.py#L73) · [Core dev · api.py L964](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/zwave_js/api.py#L964) · [Frontend · zwave_js.ts L442](https://github.com/home-assistant/frontend/blob/0302df6d222575e917fff55844d7f6e7de6a536a/src/data/zwave_js.ts#L442)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/radio/test_radio_zigbee.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/tools/test_radio_management.py#L1) · Issue references Patch76

### 53. ha_config_get_scene — Drift risk

Discovery rebuilds an inventory from entity and registry rows, then scans individual configs. Core has scene list and get tools. Use their answers for loaded inventory and retain storage-only lookups, body search and the YAML distinction. Avoid expanding the absent-component join.

**Control**  The audit scene matched a name query once, and its configuration contained the captured light. Storage-only and unavailable scene cases remain open.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_config_scenes.py#L137) · [HA-MCP · scene_discovery.py L141](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/scene_discovery.py#L141) · [HA-MCP · scene_discovery.py L182](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/scene_discovery.py#L182) · [HA-MCP · tools_config_scenes.py L276](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_config_scenes.py#L276) · [Core dev · llm.py L38](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/scene/llm.py#L38) · [Core dev · llm.py L118](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/scene/llm.py#L118) · [Core dev · scene.py L65](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/scene.py#L65)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/automation/test_scene_discovery.py#L68) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/scenes/test_lifecycle.py#L3) · Issue references [#3136](https://github.com/homeassistant-ai/ha-mcp/issues/3136) [#3176](https://github.com/homeassistant-ai/ha-mcp/issues/3176)

### 54. ha_config_set_scene — Drift risk

The ignored-domain list is read from the installed editor. Device capture still implements the other membership tests in Python, including category and visibility. Read the editor’s selection behavior where possible. Retain visibility protection, identity guards, hashes and capture readback.

**Compared**  Captured the single-entity demo light device. The registry linked only light.bed_light to it and the stored scene contained that light. This does not cover excluded entities or mixed devices.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_config_scenes.py#L430) · [HA-MCP · scene_capture.py L118](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/scene_capture.py#L118) · [Bridge · scene_editor.py L53](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/scene_editor.py#L53) · [HA-MCP · tools_config_scenes.py L922](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_config_scenes.py#L922) · [Frontend · ha-scene-editor.ts L731](https://github.com/home-assistant/frontend/blob/0302df6d222575e917fff55844d7f6e7de6a536a/src/panels/config/scene/ha-scene-editor.ts#L731) · [Core dev · scene.py L69](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/scene.py#L69)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/automation/test_scene_activate.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/scenes/test_lifecycle.py#L3) · Issue references [#3136](https://github.com/homeassistant-ai/ha-mcp/issues/3136) [#3176](https://github.com/homeassistant-ai/ha-mcp/issues/3176)

### 55. ha_config_remove_scene — No gap found

The pre-delete check selects automation and script from the scene-related result. Core lists exactly those two classes as consumers. Labels and contained entities have other roles. Keep that distinction, the backup and the native delete hook.

**Control**  Removed the captured scene by ID. The entity disappeared from Core’s state list.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_config_scenes.py#L1096) · [HA-MCP · tools_config_scenes.py L1169](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_config_scenes.py#L1169) · [Core dev · scene.py L35](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/scene.py#L35) · [Core dev · __init__.py](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/search/__init__.py) · [Core dev · __init__.py L541](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/search/__init__.py#L541)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/automation/test_tools_config_scenes_lookup.py#L231) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/scenes/test_lifecycle.py#L4) · Issue references [#3136](https://github.com/homeassistant-ai/ha-mcp/issues/3136) [#3176](https://github.com/homeassistant-ai/ha-mcp/issues/3176)

### 56. ha_config_get_script — Behavior gap

The loaded YAML branch reads raw_config alone. The stable Core getter prefers raw_blueprint_inputs. Preserve the original blueprint choice and inputs alongside the expanded script and source details. Keep renamed-entity and bare storage-key resolution and redaction.

**Partial**  The seeded package script reported YAML source. For a separate stored blueprint, a successful retry of the public getter preserved use_blueprint. The loaded bridge returned sequence and alias alone. The first storage read hit a transport error. No package-defined blueprint was installed.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_config_scripts.py#L141) · [HA-MCP · tools_config_scripts.py L219](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_config_scripts.py#L219) · [Bridge · loaded_config.py](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/loaded_config.py) · [Core dev · script.py L49](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/script.py#L49) · [Core dev · llm.py L170](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/script/llm.py#L170) · [Frontend · script.ts L329](https://github.com/home-assistant/frontend/blob/0302df6d222575e917fff55844d7f6e7de6a536a/src/data/script.ts#L329) · [Bridge · loaded_config.py L145](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/loaded_config.py#L145) · [HA-MCP · tools_config_scripts.py L217](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_config_scripts.py#L217) · [Core 2026.12.2 · llm.py L197](https://github.com/home-assistant/core/blob/9bb855bb1b7c3ac0427c71e3f6a77af9b6a27dcd/homeassistant/components/script/llm.py#L197) · [Bridge · loaded_config.py L68](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/loaded_config.py#L68)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/automation/test_tools_config_scripts.py#L285) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/scripts/test_lifecycle.py#L90) · Issue references [#3204](https://github.com/homeassistant-ai/ha-mcp/issues/3204)

### 57. ha_config_set_script — Drift risk

Script writes share the hand-maintained nested-step traversal used in automation reference checks. The run path also identifies payload keys locally. Derive traversal from Core’s action grammar. Preserve the execution policy, blueprint protections, category, backup and readback.

**Control**  Created and read a script with a nested if and then event. Also created a blueprint script with a substituted event. No missed reference in this sample.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_config_scripts.py#L466) · [HA-MCP · tools_config_scripts.py L834](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_config_scripts.py#L834) · [HA-MCP · script_sequence_run.py L29](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/script_sequence_run.py#L29) · [Bridge · config_references.py L265](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/config_references.py#L265) · [Core dev · script.py L1950](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/helpers/script.py#L1950) · [Core dev · script.py L55](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/script.py#L55)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/automation/test_tools_config_scripts.py#L91) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/scripts/test_python_transform.py#L14) · Issue references [#3204](https://github.com/homeassistant-ai/ha-mcp/issues/3204)

### 58. ha_config_remove_script — No gap found

The resolved storage key reaches Core’s delete hook. The result is expanded into the response. Renamed-entity and YAML checks, backup and removal wait serve independent purposes. Core’s script LLM tools provide no delete.

**Control**  Removed the nested test script. The Core state list no longer contained its entity. The separate blueprint fixture was retained.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_config_scripts.py#L1053) · [HA-MCP · tools_config_scripts.py L1104](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_config_scripts.py#L1104) · [Core dev · script.py L19](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/script.py#L19) · [Core dev · view.py L148](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/view.py#L148)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/automation/test_tools_config_scripts.py#L583) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/scripts/test_lifecycle.py#L96) · Issue references [#3204](https://github.com/homeassistant-ai/ha-mcp/issues/3204)

### 59. ha_search — Behavior gap

Confirmed #3354. The public validator rejects disabled_by even though the component carries it. The component’s runtime-state predicate cannot select the registry reason. Projection is hardcoded again in the server and the config result adapter. The absent path still scans six input domains. Derive selectable fields from safe returned records and supported enrichments. Filter the registry before counting, sorting and slicing, including device-less entries. Preserve secret scrubbing and visibility. A helper already present from text matching can also lose match_in_references during deduplication.

**Reproduced**  Two defects. The disabled device-less helper was omitted by default, returned with disabled_by=user when included, rejected on explicit projection and unselectable by reason. The light group that matched both config and Core related search lost match_in_references. The classic group retained it. See the paired checks above.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_search.py#L88) · [HA-MCP · tools_search.py L414](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_search.py#L414) · [HA-MCP · entities.py L113](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/search/entities.py#L113) · [HA-MCP · component.py L568](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/search/component.py#L568) · [Bridge · search.py L432](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/websocket_api/search.py#L432) · [Bridge · search.py L474](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/websocket_api/search.py#L474) · [Bridge · search.py L692](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/websocket_api/search.py#L692) · [HA-MCP · component.py L83](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/search/component.py#L83) · [Bridge · search_config.py L108](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/websocket_api/search_config.py#L108) · [HA-MCP · _deep.py L890](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/smart_search/_deep.py#L890) · [Core dev · llm.py L74](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/search/llm.py#L74) · [Core dev · entity_registry.py](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/helpers/entity_registry.py) · [Bridge · search.py L178](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/websocket_api/search.py#L178) · [Bridge · search_config.py L341](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/websocket_api/search_config.py#L341) · [Bridge · search_config.py L366](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/websocket_api/search_config.py#L366) · [Core dev · entity_registry.py L140](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/helpers/entity_registry.py#L140) · [HA-MCP · test_ha_search_names_and_entry_references.py L267](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/search/test_ha_search_names_and_entry_references.py#L267) · [Bridge · search.py L235](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/websocket_api/search.py#L235) · [Bridge · constants.py L338](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/websocket_api/constants.py#L338) · [Bridge · helper_collections.py L28](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/helper_collections.py#L28)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/search/test_ha_search_merge.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/tools/test_search_entities.py#L2) · Issue references [#3266](https://github.com/homeassistant-ai/ha-mcp/issues/3266) [#2697](https://github.com/homeassistant-ai/ha-mcp/issues/2697) [#2990](https://github.com/homeassistant-ai/ha-mcp/issues/2990)

### 60. ha_get_state — No gap found

Single and bulk paths keep State.as_dict and the live last_reported from the component. Requested fields and attributes use caller-selected names. No fixed rejection list like search. REST timestamp limitations are disclosed. The older fallback language in the state helper is misleading under current component_failed behavior.

**Compared**  Read zone.home state attributes. The temporary snapshot scene first returned ENTITY_NOT_FOUND and then exposed zone.home as its member after the manual run.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_search.py#L807) · [HA-MCP · state.py L53](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/search/state.py#L53) · [HA-MCP · response_helpers.py L42](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/response_helpers.py#L42) · [Bridge · registry.py L496](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/websocket_api/registry.py#L496) · [Core dev · core.py L2058](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/core.py#L2058) · [Core dev · __init__.py L209](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/api/__init__.py#L209) · [HA-MCP · component_api.py L533](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/component_api.py#L533)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/test_tools_get_states.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/core/test_state.py#L2)

### 61. ha_call_event — No gap found

The bridge fires on Core’s bus and counts exact and wildcard listeners. REST rebuilds old and new states for state_changed. Preserve context and the distinction between definitely unsent and possibly fired events. A retry after an ambiguous send risks a duplicate.

**Control**  Fired a test-only bus event and received a Core context. I did not simulate an ambiguous disconnect.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/event_call.py#L247) · [HA-MCP · event_call.py L313](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/event_call.py#L313) · [Bridge · call_event.py L10](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/websocket_api/call_event.py#L10) · [Core dev · __init__.py L334](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/api/__init__.py#L334) · [Core dev · commands.py](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/websocket_api/commands.py)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/test_ha_call_event.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/tools/test_ha_call_event.py#L2) · Issue references [#2923](https://github.com/homeassistant-ai/ha-mcp/issues/2923)

### 62. ha_list_services — Drift risk

Full service rows are reconstructed from selected top-level keys and local translation substitution. Field subkeys are better preserved. Compare Core’s action descriptions and forward the intact native row alongside enrichment. Global WebSocket and LLM tool discovery remained in open PR #3378.

**Compared**  Two full-detail pages covered the same 296 service names as a fresh get_services response. No field name was missing. Only kitchen_sink.test_service_1 lost a top-level key, description_placeholders. The tool replaced placeholders in the rendered name and description. This confirms projection without proving a bad translation.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_services.py#L70) · [HA-MCP · tools_services.py L504](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_services.py#L504) · [HA-MCP · tools_services.py L581](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_services.py#L581) · [Bridge · services.py](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/websocket_api/services.py) · [Core dev · llm.py L480](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/homeassistant/llm.py#L480) · [Core dev · llm.py L518](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/homeassistant/llm.py#L518) · [HA-MCP · integration_ws_commands.py L148](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/integration_ws_commands.py#L148)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/test_ha_list_services_component_routing.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/services/test_list_services.py#L4) · Issue references Patch76 [#2988](https://github.com/homeassistant-ai/ha-mcp/issues/2988)

### 63. ha_manage_updates — Drift risk

The component reads real classes and feature flags. When kind is missing the server copies three frontend titles and treats other hassio entities as apps. An unknown title can therefore affect bulk selection. Remove that inference, leave unknown protected, and preserve system-update exclusions, backup and install checks.

**Compared**  Core’s bridge returned 19 updates including 13 hassio entities. All 13 had a class-derived hassio_kind. The public tool showed five available updates. The title fallback did not need to run. No installation was attempted.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_updates.py#L666) · [HA-MCP · update_categories.py L10](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/update_categories.py#L10) · [Bridge · update_entities.py L26](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/update_entities.py#L26) · [HA-MCP · tools_updates.py L44](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_updates.py#L44) · [Core dev · update.py L256](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/hassio/update.py#L256) · [Frontend · update.ts L323](https://github.com/home-assistant/frontend/blob/0302df6d222575e917fff55844d7f6e7de6a536a/src/data/update.ts#L323)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/test_updates_repairs.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/updates/test_updates.py#L5) · Issue references [#3179](https://github.com/homeassistant-ai/ha-mcp/issues/3179)

### 64. ha_reload_core — No gap found

Named shortcuts route to actual services. Other domains are checked against registered reload services. The entry path uses Core’s reload endpoint and honors require_restart. No fixed catalog of reloadable integration domains found.

**Control**  Reloaded themes through the supported target. The audit theme was then present through Core and MCP.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_system.py#L207) · [HA-MCP · tools_system.py L128](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_system.py#L128) · [HA-MCP · tools_system.py L288](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_system.py#L288) · [HA-MCP · tools_system.py L379](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_system.py#L379) · [Core dev · services.py L296](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/homeassistant/services.py#L296) · [Core dev · config_entries.py](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/config_entries.py)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/test_tools_system_reload.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/system/test_system_tools.py#L9) · Issue references [#3126](https://github.com/homeassistant-ai/ha-mcp/issues/3126)

### 65. ha_restart — No gap found

The wrapper sends safe_mode to Core. An embedded restart can outlive the response, so the prechecks for configuration, migration and backup state protect the caller. Keep refusal and uncertainty reporting. These checks are expressly covered by the project guidance.

**Source only**  No restart was needed for the reproductions. The dev server was left running.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_system.py#L162) · [HA-MCP · system_restart.py L102](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/system_restart.py#L102) · [HA-MCP · system_restart.py L126](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/system_restart.py#L126) · [HA-MCP · system_restart.py L175](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/system_restart.py#L175) · [Core dev · services.py L144](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/homeassistant/services.py#L144) · [Core dev · websocket.py L69](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/backup/websocket.py#L69)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/embedded/test_ha_restart_embedded.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/system/test_system_tools.py#L8) · Issue references [#2842](https://github.com/homeassistant-ai/ha-mcp/issues/2842)

### 66. ha_manage_backup — Drift risk

The snapshot path reproduces Core’s default-agent selection from Supervisor mounts and constructs agent IDs. Explicit generation exposes a fixed subset. Use Core’s configured agents and default selection. Keep restore selection, encryption, safety backup, newest-backup guard and post-delete inventory. Edits and HA-MCP settings remain local scopes.

**Compared**  Snapshot listing returned one seeded backup. Core reported the hassio.local and kitchen_sink.syncer agents. No backup creation, restore, deletion or default selection was exercised.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/backup.py#L157) · [HA-MCP · backup_snapshot.py L155](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/backup_snapshot.py#L155) · [HA-MCP · backup_snapshot.py L175](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/backup_snapshot.py#L175) · [HA-MCP · backup_snapshot_restore.py L52](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/backup_snapshot_restore.py#L52) · [Core dev · backup.py L803](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/hassio/backup.py#L803) · [Core dev · websocket.py L233](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/backup/websocket.py#L233) · [Core dev · websocket.py L337](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/backup/websocket.py#L337) · [Frontend · backup.ts L268](https://github.com/home-assistant/frontend/blob/0302df6d222575e917fff55844d7f6e7de6a536a/src/data/backup.ts#L268) · [Frontend · backup.ts L277](https://github.com/home-assistant/frontend/blob/0302df6d222575e917fff55844d7f6e7de6a536a/src/data/backup.ts#L277)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/backup/test_backup_access.py#L238) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/auto_backup/test_capture_and_restore.py#L4) · Issue references [#2822](https://github.com/homeassistant-ai/ha-mcp/issues/2822)

### 67. ha_manage_theme — Behavior gap

The list route permanently reduces themes to names, mode names and defaults. There is no full-definition option. It also drops the native refusal code. Keep compact listing and add access to the native selected theme. Preserve engine-profile isolation and compare-before-write.

**Reproduced**  Core returned the full definitions of two seed themes. I added Audit2632 with primary-color #ab1234. Core returned that exact setting. The public list returned three names, defaults and mode names without the setting. No refusal was induced.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_themes.py#L282) · [HA-MCP · tools_themes.py L177](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_themes.py#L177) · [HA-MCP · util_helpers.py L98](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/util_helpers.py#L98) · [HA-MCP · tools_themes.py L199](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_themes.py#L199) · [HA-MCP · theme_guard.py L454](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/dashboard_screenshot/theme_guard.py#L454) · [Core dev · __init__.py L779](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/frontend/__init__.py#L779) · [HA-MCP · rest_client.py L1835](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/client/rest_client.py#L1835)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/test_manage_theme.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/themes/test_manage_theme.py#L4) · Issue references [#3152](https://github.com/homeassistant-ai/ha-mcp/issues/3152)

### 68. ha_manage_custom_tool — Behavior gap

Saved tools and execution are HA-MCP features, but the raw WebSocket policy omits the native dashboard configuration reset while covering save and dashboard deletion. Route it to a backed-up action. This is a protection gap, not a reason to discard the command guard. Source observation only.

**Source only**  The embedded tool list excluded this tool. The native dashboard reset was tested independently. The custom-tool policy finding rests on code inspection alone.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_code.py#L1307) · [HA-MCP · tools_code.py L850](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_code.py#L850) · [HA-MCP · util_helpers.py L151](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/util_helpers.py#L151) · [HA-MCP · util_helpers.py L344](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/util_helpers.py#L344) · [Core dev · websocket.py L172](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/lovelace/websocket.py#L172)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/test_extract_tool_result.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/tools/test_create_custom_tool.py#L2)

### 69. ha_manage_security_policy — HA-MCP owned

Get and update operate on HA-MCP’s own security policy. Expected-version checks, access gates and policy validation are local responsibilities. No matching Core policy schema to substitute.

**Source only**  The embedded tool list excluded this tool. No permission settings were changed.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_security_policy.py#L66) · [HA-MCP · tools_security_policy.py L132](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_security_policy.py#L132)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/test_tools_security_policy.py#L3) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/tools/test_security_policy_tool.py#L5)

### 70. ha_config_get_yaml — No gap found

File resolution and glob ordering are local. Root-key discovery uses the HA loader and round-trip tags come from its constructors. Keep parsed and original output distinct. No fixed list of Core integration fields found on this path.

**Control**  Resolved default_config to configuration.yaml and identified it without returning the contents. No unreadable files were reported.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_yaml_read.py#L490) · [HA-MCP · tools_yaml_read.py L403](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_yaml_read.py#L403) · [HA-MCP · tools_yaml_read.py L566](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_yaml_read.py#L566) · [Bridge · yaml_find.py L19](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/yaml_find.py#L19) · [Bridge · yaml_rt.py L62](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/yaml_rt.py#L62) · [Core dev · config.py](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/config.py)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/files/test_yaml_find_key.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/filesystem/test_yaml_read.py#L2) · Issue references [#2926](https://github.com/homeassistant-ai/ha-mcp/issues/2926)

### 71. ha_config_set_yaml — No gap found

The loader, platform extraction, helper discovery and validators come from Core. Only specific validation failures block the write. Others depend on post-write diagnostics. Round-trip editing, package opt-ins, protected keys and confirmation are local policy. No duplicate integration schema found. The checked row names a claimant, so implementation status still needs care. See merged changes #3297 and #3320.

**Control**  Previewed and confirmed the addition of a single new theme through the managed YAML tool. After reload, Core exposed the exact authored color.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_yaml_config.py#L194) · [HA-MCP · tools_yaml_config.py L62](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_yaml_config.py#L62) · [HA-MCP · tools_yaml_config.py L387](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_yaml_config.py#L387) · [Bridge · __init__.py L2283](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/__init__.py#L2283) · [Bridge · yaml_edit_core.py L139](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/yaml_edit_core.py#L139) · [Bridge · yaml_edit_core.py L194](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/yaml_edit_core.py#L194) · [Bridge · file_post_action.py L54](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/file_post_action.py#L54) · [Core dev · config.py L86](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/config.py#L86)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/files/test_yaml_config_tool.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/filesystem/test_yaml_config.py#L2) · Issue references Patch76

### 72. ha_get_todo — Drift risk

List discovery rebuilds a five-field row. A specific list uses native status filtering and retains item rows. For unavailable lists it reads the loaded list directly. Preserve other native state fields on demand, retain the unavailable-list distinction and compare Core’s item presentation.

**Compared**  The public list returned five fields. The native shopping list also included timestamps and context. The item lookup preserved the test UID. I did not simulate an unavailable list.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_todo.py#L304) · [HA-MCP · tools_todo.py L345](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_todo.py#L345) · [HA-MCP · tools_todo.py L372](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_todo.py#L372) · [Core dev · services.py L171](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/todo/services.py#L171) · [Core dev · __init__.py L149](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/todo/__init__.py#L149) · [Core dev · llm.py L46](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/todo/llm.py#L46)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/test_tools_todo.py#L114) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/todo/test_lifecycle.py#L86) · Issue references [#2896](https://github.com/homeassistant-ai/ha-mcp/issues/2896)

### 73. ha_set_todo_item — Drift risk

The wrapper enumerates description, due_date and due_datetime twice despite Core declaring TODO_ITEM_FIELDS and associated features. Derive editable fields there. Keep UID collision protection, explicit clears, order control, availability checks, backups and readback.

**Control**  The shopping list refused an unsupported due date. Adding just a summary worked and I updated the returned UID to completed. No evidence of a wrong feature check here.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_todo.py#L431) · [HA-MCP · tools_todo.py L535](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_todo.py#L535) · [Bridge · todo_items.py L97](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/todo_items.py#L97) · [Core dev · services.py L42](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/todo/services.py#L42) · [Core dev · services.py L125](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/todo/services.py#L125) · [Core dev · __init__.py L182](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/todo/__init__.py#L182)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/test_tools_todo.py#L199) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/todo/test_lifecycle.py#L193) · Issue references [#2896](https://github.com/homeassistant-ai/ha-mcp/issues/2896)

### 74. ha_remove_todo_item — Drift risk

Core resolves names and removes completed items with a UID. The backup selector tests only the status string and the reporting code also repeats it. Core permits a missing UID. Use Core’s eligible UID set for both, retaining availability checks and before/after accounting. I did not reproduce an incorrect deletion.

**Control**  Confirmed that the only completed item was the audit UID, removed completed items and verified zero remained. The missing-UID case was unavailable. No erroneous deletion observed.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_todo.py#L801) · [HA-MCP · tools_todo.py L81](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_todo.py#L81) · [HA-MCP · tools_todo.py L907](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_todo.py#L907) · [Bridge · todo_items.py L97](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/todo_items.py#L97) · [Core dev · services.py L156](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/todo/services.py#L156) · [Core dev · services.py L185](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/todo/services.py#L185) · [Core dev · entity.py L24](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/todo/entity.py#L24)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/test_tools_todo.py#L368) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/todo/test_lifecycle.py#L268) · Issue references [#2896](https://github.com/homeassistant-ai/ha-mcp/issues/2896)

### 75. ha_eval_template — Behavior gap

Core’s subscribe_trigger event contains variables and context. The wrapper returns only variables from the event. This loses the context needed for correlation even on stable. Preserve the event with existing timeout and cleanup. Render and condition already delegate validation.

**Reproduced**  Independent one-second time-pattern subscriptions fired. Core included variables and context in its event. The successful tool result included variables and omitted context. I compared the shapes of two events, not their IDs.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_utility.py#L419) · [HA-MCP · tools_utility.py L338](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_utility.py#L338) · [HA-MCP · tools_utility.py L401](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_utility.py#L401) · [Core dev · commands.py L827](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/websocket_api/commands.py#L827) · [Core dev · commands.py L1156](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/websocket_api/commands.py#L1156) · [Core 2026.12.2 · commands.py L1181](https://github.com/home-assistant/core/blob/9bb855bb1b7c3ac0427c71e3f6a77af9b6a27dcd/homeassistant/components/websocket_api/commands.py#L1181) · [Frontend · automation.ts L687](https://github.com/home-assistant/frontend/blob/0302df6d222575e917fff55844d7f6e7de6a536a/src/data/automation.ts#L687) · [HA-MCP · test_templates.py L547](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/core/test_templates.py#L547)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/test_tools_utility_eval_template.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/core/test_templates.py#L2) · Issue references [#3156](https://github.com/homeassistant-ai/ha-mcp/issues/3156) [#3175](https://github.com/homeassistant-ai/ha-mcp/issues/3175) [#3239](https://github.com/homeassistant-ai/ha-mcp/issues/3239)

### 76. ha_report_issue — Drift risk

Installation facts are selected from the first system_health event via a local key list. Use Core’s system-info tool for the overlapping data, distinguishing HA from the MCP host. Keep privacy minimization, redaction and the report template. PR #3355 was still open.

**Compared**  Requested only diagnostic_info. All nine ha_install values matched the corresponding health fields. Other keys such as version and timezone are outside that subobject. No report was filed.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_bug_report.py#L609) · [HA-MCP · bug_report_sources.py L136](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/bug_report_sources.py#L136) · [HA-MCP · bug_report_sources.py L260](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/bug_report_sources.py#L260) · [HA-MCP · tools_bug_report.py L832](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_bug_report.py#L832) · [Core dev · llm.py L40](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/system_health/llm.py#L40) · [Core dev · __init__.py](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/system_health/__init__.py)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/test_report_issue_filing.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/system/test_report_issue.py#L1) · Issue references Patch76

### 77. ha_get_skill_guide — HA-MCP owned

This serves HA-MCP guide files through the skill loader. Guide lookup and path restrictions are local. Updating stale prose inside individual skills is a separate content audit.

**Control**  Read the installed guide and eight references. The gated writes accepted the guide acknowledgment. This tests the embedded guide route.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/server.py#L917) · [HA-MCP · skill_loader.py L268](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/utils/skill_loader.py#L268)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/test_skills_instructions.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/tools/test_skills_resources.py#L2)

### 78. ha_get_zone — Drift risk

Stored config survives, but live occupancy is selected from two attribute names and the external path separately joins storage, registry and states. Return the native state attributes alongside configuration. Keep source, editability and the distinction between home and a stored namesake.

**Compared**  The stored passive test zone matched all native zone/list fields. The home result included persons and device_trackers. I found no lost occupancy value for the tested zones.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_zones.py#L220) · [HA-MCP · tools_zones.py L53](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_zones.py#L53) · [HA-MCP · tools_zones.py L182](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_zones.py#L182) · [HA-MCP · tools_zones.py L431](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_zones.py#L431) · [Core dev · __init__.py L651](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/zone/__init__.py#L651) · [Frontend · zone.ts](https://github.com/home-assistant/frontend/blob/0302df6d222575e917fff55844d7f6e7de6a536a/src/data/zone.ts) · [HA-MCP · tools_zones.py L436](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_zones.py#L436)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/test_ha_get_zone_component_routing.py#L1) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/zones/test_lifecycle.py#L40) · Issue references [#2707](https://github.com/homeassistant-ai/ha-mcp/issues/2707)

### 79. ha_set_zone — Drift risk

The helper bridge validates storage writes, yet the outer tool repeats its own field sets and a second home-field subset. Bind the storage payload to the live collection and home changes to Core settings. Keep the home boundary, explicit update target and normalized readback.

**Control**  Created a passive zone with radius 77 and read it back by storage ID. The native storage row matched. No home settings were changed.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_zones.py#L618) · [HA-MCP · tools_zones.py L709](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_zones.py#L709) · [HA-MCP · tools_zones.py L727](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_zones.py#L727) · [HA-MCP · zone_home.py L18](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/zone_home.py#L18) · [Core dev · __init__.py L76](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/zone/__init__.py#L76) · [Core dev · core.py L57](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/config/core.py#L57)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/test_zone_tools_core_contract.py#L100) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/zones/test_lifecycle.py#L64) · Issue references [#2707](https://github.com/homeassistant-ai/ha-mcp/issues/2707)

### 80. ha_remove_zone — Drift risk

The resolver joins zone/list, registry and sometimes state even on component installs before native deletion. Resolve identity once through the live collection and registries. Retain bare storage-ID semantics, home and YAML refusal, backup and optional wait.

**Control**  Removed the audit zone by its bare storage ID and verified an empty native storage list. The local resolver overhead is a source finding.

[Entry point](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_zones.py#L821) · [HA-MCP · tools_zones.py L526](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_zones.py#L526) · [HA-MCP · tools_zones.py L857](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/src/ha_mcp/tools/tools_zones.py#L857) · [Core dev · __init__.py L420](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/components/zone/__init__.py#L420) · [Core dev · collection.py](https://github.com/home-assistant/core/blob/d52a8e2d2d288aaf0841a637eb1f97cac5340631/homeassistant/helpers/collection.py) · [Bridge · helper_collections.py L107](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/custom_components/ha_mcp_tools/helper_collections.py#L107)

[UNIT example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/unit/test_zone_tools_core_contract.py#L98) · [E2E example](https://github.com/homeassistant-ai/ha-mcp/blob/af80ca9e1e80e9f82e2cd6373785394ded977325/tests/src/e2e/workflows/zones/test_lifecycle.py#L140) · Issue references [#2707](https://github.com/homeassistant-ai/ha-mcp/issues/2707)

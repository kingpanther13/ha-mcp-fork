# HA-MCP component findings

73 literal matches on 61 source lines. Each literal has its one-based source column. ★ marks a match retained by the narrower pass. Findings sharing a line share its explanation. [Verdict definitions](README.md#verdicts).

### A335

[custom_components/ha_mcp_tools/__init__.py:1681](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/__init__.py#L1681) — `theme`@20

**Keep.** File editor routes theme versus key operations. Not an enumeration of Core selector types.

### A336

[custom_components/ha_mcp_tools/__init__.py:1895](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/__init__.py#L1895) — `theme`@32

**Keep.** File editor routes theme versus key operations. Not an enumeration of Core selector types.

### A337

[custom_components/ha_mcp_tools/__init__.py:2006](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/__init__.py#L2006) — `theme`@16

**Keep.** File editor routes theme versus key operations. Not an enumeration of Core selector types.

### A338

[custom_components/ha_mcp_tools/__init__.py:2368](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/__init__.py#L2368) — `theme`@20

**Keep.** File editor routes theme versus key operations. Not an enumeration of Core selector types.

### A339

[custom_components/ha_mcp_tools/app_ingress.py:64](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/app_ingress.py#L64) — `text`@16

**Read.** Checks the text payload of a frame or a log response before consuming it.

### A340

[custom_components/ha_mcp_tools/automation_config.py:44](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/automation_config.py#L44) — `config`@18★

**Keep.** Defines which fields HA-MCP's own validate operation takes.

### A341

[custom_components/ha_mcp_tools/automation_config.py:48](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/automation_config.py#L48) — `trigger`@11★, `condition`@22★

**Keep.** Trigger and condition are the two description catalogs this bridge implements. It reads the actual registered platforms; these are operation selectors. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/automation/config.py)

### A342

[custom_components/ha_mcp_tools/config_references.py:193](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/config_references.py#L193) — `area`@10

**Read.** Maps a requested target kind to Core's imported ATTR_*_ID constants. The code already uses native keys.

### A343

[custom_components/ha_mcp_tools/config_references.py:194](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/config_references.py#L194) — `floor`@10

**Read.** Maps a requested target kind to Core's imported ATTR_*_ID constants. The code already uses native keys.

### A344

[custom_components/ha_mcp_tools/config_references.py:195](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/config_references.py#L195) — `label`@10

**Read.** Maps a requested target kind to Core's imported ATTR_*_ID constants. The code already uses native keys.

### A345

[custom_components/ha_mcp_tools/config_references.py:426](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/config_references.py#L426) — `target`@50

**Read.** Tests whether the registered service description actually offers target selection. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/helpers/service.py#L501)

### A346

[custom_components/ha_mcp_tools/const.py:171](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/const.py#L171) — `template`@9

**Keep.** Deliberate YAML editing permission policy. A Core-supported YAML domain need not be authorized for editing by this tool.

### A347

[custom_components/ha_mcp_tools/const.py:177](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/const.py#L177) — `mqtt`@9

**Keep.** Deliberate YAML editing permission policy. A Core-supported YAML domain need not be authorized for editing by this tool.

### A348

[custom_components/ha_mcp_tools/core_log_window.py:44](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/core_log_window.py#L44) — `file`@50

**Keep.** Validates the kind and inode encoded in a HA-MCP log cursor.

### A349

[custom_components/ha_mcp_tools/core_log_window.py:137](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/core_log_window.py#L137) — `text`@31

**Read.** Checks the text payload of a frame or a log response before consuming it.

### A350

[custom_components/ha_mcp_tools/dashboard_edit.py:81](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/dashboard_edit.py#L81) — `config`@9

**Keep.** Mutual exclusion, concurrency and error semantics for HA-MCP full dashboard edits vs patches.

### A351

[custom_components/ha_mcp_tools/dashboard_edit.py:142](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/dashboard_edit.py#L142) — `config`@16

**Keep.** Mutual exclusion, concurrency and error semantics for HA-MCP full dashboard edits vs patches.

### A352

[custom_components/ha_mcp_tools/dashboard_edit.py:145](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/dashboard_edit.py#L145) — `config`@35

**Keep.** Mutual exclusion, concurrency and error semantics for HA-MCP full dashboard edits vs patches.

### A353

[custom_components/ha_mcp_tools/entity_restore.py:67](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/entity_restore.py#L67) — `device`@20

**Mixed.** The parent-state check is an intentional restore safeguard. The component already has Core available: compare RegistryEntryDisabler.DEVICE and CONFIG_ENTRY instead of duplicating their spellings. Core handles identity and enum validation separately. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/helpers/entity_registry.py#L140)

### A354

[custom_components/ha_mcp_tools/entity_restore.py:80](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/entity_restore.py#L80) — `icon`@29, `device_class`@48

**Mixed.** A versioned restore contract legitimately restricts what may be written. The lists also duplicate native mutable registry keys across snapshot, fallback and component. Derive supported keys from the native update schema, intersect with restore policy and preserve per-field conversions; copying every readable field would be wrong. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/config/entity_registry.py#L180)

### A355

[custom_components/ha_mcp_tools/entity_restore.py:140](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/entity_restore.py#L140) — `device`@24★, `config_entry`@34★

**Mixed.** The parent-state check is an intentional restore safeguard. The component already has Core available: compare RegistryEntryDisabler.DEVICE and CONFIG_ENTRY instead of duplicating their spellings. Core handles identity and enum validation separately. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/helpers/entity_registry.py#L140)

### A356

[custom_components/ha_mcp_tools/flow_outline.py:79](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/flow_outline.py#L79) — `config`@51

**Keep.** Names the manager, target, operation or translation namespace used by this tool. These are routes or caller choices; the whole list of Core flow results is a different contract. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A357

[custom_components/ha_mcp_tools/flow_outline.py:105](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/flow_outline.py#L105) — `config`@47

**Keep.** Names the manager, target, operation or translation namespace used by this tool. These are routes or caller choices; the whole list of Core flow results is a different contract. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A358

[custom_components/ha_mcp_tools/flow_step.py:36](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/flow_step.py#L36) — `config`@21

**Keep.** Names the manager, target, operation or translation namespace used by this tool. These are routes or caller choices; the whole list of Core flow results is a different contract. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A359

[custom_components/ha_mcp_tools/flow_step.py:38](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/flow_step.py#L38) — `config`@11, `reconfigure`@32

**Keep.** Names the manager, target, operation or translation namespace used by this tool. These are routes or caller choices; the whole list of Core flow results is a different contract. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A360

[custom_components/ha_mcp_tools/flow_step.py:39](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/flow_step.py#L39) — `form`@21★, `menu`@29★

**Read.** The two values decide which steps get extra form/menu translations. The manager has already identified an open flow. This list does not decide which flow types Core considers open; name it accordingly or use enum members. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A361

[custom_components/ha_mcp_tools/flow_step.py:98](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/flow_step.py#L98) — `abort`@25

**Keep.** Names the manager, target, operation or translation namespace used by this tool. These are routes or caller choices; the whole list of Core flow results is a different contract. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A362

[custom_components/ha_mcp_tools/flow_step.py:263](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/flow_step.py#L263) — `select`@24

**Read.** Attaches different translation details to select and object selector instances in an already formatted schema. Use native selector classes/keys in the component if available; these are the two renderers, not a list of valid selectors. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/helpers/selector.py)

### A363

[custom_components/ha_mcp_tools/flow_step.py:271](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/flow_step.py#L271) — `object`@26

**Read.** Attaches different translation details to select and object selector instances in an already formatted schema. Use native selector classes/keys in the component if available; these are the two renderers, not a list of valid selectors. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/helpers/selector.py)

### A364

[custom_components/ha_mcp_tools/flow_step.py:500](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/flow_step.py#L500) — `create_entry`@30★

**Read.** Branches on the type of a flow step already returned by HA. No list of valid flow types is enforced here. Where running inside Core, the enum member can replace the literal; the caller still needs this branch. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A365

[custom_components/ha_mcp_tools/flow_step.py:524](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/flow_step.py#L524) — `abort`@43

**Keep.** Names the manager, target, operation or translation namespace used by this tool. These are routes or caller choices; the whole list of Core flow results is a different contract. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A366

[custom_components/ha_mcp_tools/flow_strings.py:58](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/flow_strings.py#L58) — `config`@24

**Keep.** Names the manager, target, operation or translation namespace used by this tool. These are routes or caller choices; the whole list of Core flow results is a different contract. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A367

[custom_components/ha_mcp_tools/flow_strings.py:59](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/flow_strings.py#L59) — `config`@26

**Keep.** Names the manager, target, operation or translation namespace used by this tool. These are routes or caller choices; the whole list of Core flow results is a different contract. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A368

[custom_components/ha_mcp_tools/flow_strings.py:87](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/flow_strings.py#L87) — `config`@56

**Keep.** Names the manager, target, operation or translation namespace used by this tool. These are routes or caller choices; the whole list of Core flow results is a different contract. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A369

[custom_components/ha_mcp_tools/helper_collections.py:269](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/helper_collections.py#L269) — `icon`@21

**Keep.** Maps the user-supplied edits this operation implements into registry changes; omitted arguments, clear semantics and per-field handling matter. This is not advertised as a complete registry schema. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/config/entity_registry.py#L180)

### A370

[custom_components/ha_mcp_tools/helper_collections.py:273](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/helper_collections.py#L273) — `icon`@39

**Keep.** Maps the user-supplied edits this operation implements into registry changes; omitted arguments, clear semantics and per-field handling matter. This is not advertised as a complete registry schema. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/config/entity_registry.py#L180)

### A371

[custom_components/ha_mcp_tools/llm_api.py:265](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/llm_api.py#L265) — `number`@42

**Unrelated.** JSON Schema integer versus number, consumed by the LLM tool adapter.

### A372

[custom_components/ha_mcp_tools/llm_tool_metadata.py:77](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/llm_tool_metadata.py#L77) — `text`@64

**Unrelated.** Checks whether an MCP content block is plain text before unwrapping it.

### A373

[custom_components/ha_mcp_tools/llm_tool_metadata.py:79](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/llm_tool_metadata.py#L79) — `text`@25★

**Unrelated.** Checks whether an MCP content block is plain text before unwrapping it.

### A374

[custom_components/ha_mcp_tools/log_time_window.py:81](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/log_time_window.py#L81) — `text`@8

**Read.** Checks the text payload of a frame or a log response before consuming it.

### A375

[custom_components/ha_mcp_tools/log_time_window.py:88](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/log_time_window.py#L88) — `text`@12

**Read.** Checks the text payload of a frame or a log response before consuming it.

### A376

[custom_components/ha_mcp_tools/search_locations.py:80](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/search_locations.py#L80) — `area`@14

**Keep.** Registry availability diagnostics and area-specific output data in the component location resolver.

### A377

[custom_components/ha_mcp_tools/search_locations.py:81](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/search_locations.py#L81) — `floor`@14

**Keep.** Registry availability diagnostics and area-specific output data in the component location resolver.

### A378

[custom_components/ha_mcp_tools/search_locations.py:82](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/search_locations.py#L82) — `entity`@14

**Keep.** Registry availability diagnostics and area-specific output data in the component location resolver.

### A379

[custom_components/ha_mcp_tools/search_locations.py:83](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/search_locations.py#L83) — `device`@14

**Keep.** Registry availability diagnostics and area-specific output data in the component location resolver.

### A380

[custom_components/ha_mcp_tools/search_locations.py:130](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/search_locations.py#L130) — `area`@70

**Keep.** Registry availability diagnostics and area-specific output data in the component location resolver.

### A381

[custom_components/ha_mcp_tools/update_entities.py:63](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/update_entities.py#L63) — `hassio`@43

**Read.** Checks the platform on the actual update entity to choose Supervisor-specific enrichment or categorization. The component can use the hassio domain constant; the platform string is not an exhaustive list. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/hassio/update.py)

### A382

[custom_components/ha_mcp_tools/websocket_api/constants.py:300](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/websocket_api/constants.py#L300) — `area`@19, `floor`@27, `label`@36

**Keep.** Selects the specific registries this HA-MCP bridge can list or resolve and looks up their actual Core registry objects. The registry argument is an HA-MCP operation selector.

### A383

[custom_components/ha_mcp_tools/websocket_api/overview.py:451](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/websocket_api/overview.py#L451) — `language`@9

**Derive.** The component calls Core Config.as_dict() and immediately filters it through a second hand-maintained key list. For example Core returns logging and radius and this wrapper drops them. Use the native dict and explicit policy exclusions if needed. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/core_config.py#L684)

### A384

[custom_components/ha_mcp_tools/websocket_api/overview.py:452](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/websocket_api/overview.py#L452) — `state`@9

**Derive.** The component calls Core Config.as_dict() and immediately filters it through a second hand-maintained key list. For example Core returns logging and radius and this wrapper drops them. Use the native dict and explicit policy exclusions if needed. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/core_config.py#L684)

### A385

[custom_components/ha_mcp_tools/websocket_api/overview.py:453](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/websocket_api/overview.py#L453) — `country`@9

**Derive.** The component calls Core Config.as_dict() and immediately filters it through a second hand-maintained key list. For example Core returns logging and radius and this wrapper drops them. Use the native dict and explicit policy exclusions if needed. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/core_config.py#L684)

### A386

[custom_components/ha_mcp_tools/websocket_api/registries.py:60](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/websocket_api/registries.py#L60) — `area`@8

**Keep.** Selects the specific registries this HA-MCP bridge can list or resolve and looks up their actual Core registry objects. The registry argument is an HA-MCP operation selector.

### A387

[custom_components/ha_mcp_tools/websocket_api/registries.py:64](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/websocket_api/registries.py#L64) — `floor`@8

**Keep.** Selects the specific registries this HA-MCP bridge can list or resolve and looks up their actual Core registry objects. The registry argument is an HA-MCP operation selector.

### A388

[custom_components/ha_mcp_tools/websocket_api/registries.py:72](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/websocket_api/registries.py#L72) — `label`@8

**Keep.** Selects the specific registries this HA-MCP bridge can list or resolve and looks up their actual Core registry objects. The registry argument is an HA-MCP operation selector.

### A389

[custom_components/ha_mcp_tools/websocket_api/registries.py:167](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/websocket_api/registries.py#L167) — `device`@16

**Keep.** Selects the specific registries this HA-MCP bridge can list or resolve and looks up their actual Core registry objects. The registry argument is an HA-MCP operation selector.

### A390

[custom_components/ha_mcp_tools/websocket_api/registries.py:169](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/websocket_api/registries.py#L169) — `entity`@37

**Keep.** Selects the specific registries this HA-MCP bridge can list or resolve and looks up their actual Core registry objects. The registry argument is an HA-MCP operation selector.

### A391

[custom_components/ha_mcp_tools/websocket_api/schemas.py:271](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/websocket_api/schemas.py#L271) — `device`@43, `entity`@53

**Keep.** Selects the specific registries this HA-MCP bridge can list or resolve and looks up their actual Core registry objects. The registry argument is an HA-MCP operation selector.

### A392

[custom_components/ha_mcp_tools/websocket_api/search_config.py:174](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/websocket_api/search_config.py#L174) — `icon`@36

**Mixed.** Search summarizes the native SceneConfig with a hand-kept attribute projection. Core exposes its NamedTuple fields directly. Read those natively; keep the deliberate ID-only summary and avoid exposing full state payloads in a discovery result. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/homeassistant/scene.py#L131)

### A393

[custom_components/ha_mcp_tools/websocket_api/search_config.py:180](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/websocket_api/search_config.py#L180) — `icon`@31

**Mixed.** Search summarizes the native SceneConfig with a hand-kept attribute projection. Core exposes its NamedTuple fields directly. Read those natively; keep the deliberate ID-only summary and avoid exposing full state payloads in a discovery result. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/homeassistant/scene.py#L131)

### A394

[custom_components/ha_mcp_tools/websocket_api/services.py:221](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/websocket_api/services.py#L221) — `device`@18★, `area`@28★, `floor`@36★, `label`@45★

**Mixed.** The four names plus the separately handled entity IDs duplicate the target dimensions in Core's TARGET_ID_KEYS. Use the native target keys to drive supported dimensions, preserving the per-registry lookup/visibility rules. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/helpers/config_validation.py#L1348)

### A395

[custom_components/ha_mcp_tools/websocket_api/visibility.py:23](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/custom_components/ha_mcp_tools/websocket_api/visibility.py#L23) — `config`@39★, `diagnostic`@49★

**Derive.** The two KNOWN_ENTITY_CATEGORIES collections mirror the entire EntityCategory enum. Validate with Core or use the enum values served by the component; retain the independent default visibility policy. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/const.py#L1045)

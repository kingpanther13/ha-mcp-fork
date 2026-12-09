# HA-MCP server findings

261 literal matches on 218 source lines. Each literal has its one-based source column. ★ marks a match retained by the narrower pass. Findings sharing a line share its explanation. [Verdict definitions](README.md#verdicts).

### A117

[src/ha_mcp/backup_calendar.py:195](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/backup_calendar.py#L195) — `location`@55

**Keep.** Duplicate event detection compares content and bounds before recreating an event; this is restore idempotency.

### A118

[src/ha_mcp/backup_calendar.py:217](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/backup_calendar.py#L217) — `location`@32

**Keep.** Copies two optional descriptive fields into a single-event recreation. Deliberately excludes recurring-series edits. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/calendar/__init__.py)

### A119

[src/ha_mcp/backup_dashboards.py:33](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/backup_dashboards.py#L33) — `config`@69

**Keep.** HA-MCP backup envelope check / decision whether a dashboard metadata update touches its icon.

### A120

[src/ha_mcp/backup_dashboards.py:208](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/backup_dashboards.py#L208) — `icon`@29

**Keep.** HA-MCP backup envelope check / decision whether a dashboard metadata update touches its icon.

### A121

[src/ha_mcp/backup_entities.py:51](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/backup_entities.py#L51) — `icon`@5

**Mixed.** A versioned restore contract legitimately restricts what may be written. The lists also duplicate native mutable registry keys across snapshot, fallback and component. Derive supported keys from the native update schema, intersect with restore policy and preserve per-field conversions; copying every readable field would be wrong. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/config/entity_registry.py#L180)

### A122

[src/ha_mcp/backup_entities.py:53](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/backup_entities.py#L53) — `device_class`@5

**Mixed.** A versioned restore contract legitimately restricts what may be written. The lists also duplicate native mutable registry keys across snapshot, fallback and component. Derive supported keys from the native update schema, intersect with restore policy and preserve per-field conversions; copying every readable field would be wrong. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/config/entity_registry.py#L180)

### A123

[src/ha_mcp/backup_entities.py:61](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/backup_entities.py#L61) — `icon`@29, `device_class`@48

**Mixed.** A versioned restore contract legitimately restricts what may be written. The lists also duplicate native mutable registry keys across snapshot, fallback and component. Derive supported keys from the native update schema, intersect with restore policy and preserve per-field conversions; copying every readable field would be wrong. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/config/entity_registry.py#L180)

### A124

[src/ha_mcp/backup_groups.py:27](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/backup_groups.py#L27) — `icon`@25

**Keep.** Restores the name/icon saved for a group and sends the recorded membership separately.

### A125

[src/ha_mcp/backup_helper_target.py:98](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/backup_helper_target.py#L98) — `entity`@18

**Keep.** HA-MCP's backup format and target dispatch. File, entity and integration are snapshot kinds owned by the backup manager.

### A126

[src/ha_mcp/backup_helper_target.py:231](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/backup_helper_target.py#L231) — `entity`@18

**Keep.** HA-MCP's backup format and target dispatch. File, entity and integration are snapshot kinds owned by the backup manager.

### A127

[src/ha_mcp/backup_manager.py:274](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/backup_manager.py#L274) — `config`@40

**Keep.** HA-MCP's backup format and target dispatch. File, entity and integration are snapshot kinds owned by the backup manager.

### A128

[src/ha_mcp/backup_manager.py:311](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/backup_manager.py#L311) — `integration`@9

**Keep.** HA-MCP's backup format and target dispatch. File, entity and integration are snapshot kinds owned by the backup manager.

### A129

[src/ha_mcp/backup_manager.py:416](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/backup_manager.py#L416) — `file`@28

**Keep.** HA-MCP's backup format and target dispatch. File, entity and integration are snapshot kinds owned by the backup manager.

### A130

[src/ha_mcp/backup_manager.py:822](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/backup_manager.py#L822) — `entity`@52

**Keep.** HA-MCP's backup format and target dispatch. File, entity and integration are snapshot kinds owned by the backup manager.

### A131

[src/ha_mcp/backup_manager.py:1536](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/backup_manager.py#L1536) — `entity`@36

**Keep.** HA-MCP's backup format and target dispatch. File, entity and integration are snapshot kinds owned by the backup manager.

### A132

[src/ha_mcp/backup_manager.py:1538](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/backup_manager.py#L1538) — `integration`@36

**Keep.** HA-MCP's backup format and target dispatch. File, entity and integration are snapshot kinds owned by the backup manager.

### A133

[src/ha_mcp/backup_manager.py:1684](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/backup_manager.py#L1684) — `entity`@62

**Keep.** HA-MCP's backup format and target dispatch. File, entity and integration are snapshot kinds owned by the backup manager.

### A134

[src/ha_mcp/backup_registry_items.py:74](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/backup_registry_items.py#L74) — `area`@19★, `floor`@27★

**Keep.** Dispatch and identity handling for the registry-item types supported by this backup/compare operation. Other native registries are not automatically restorable.

### A135

[src/ha_mcp/backup_registry_items.py:428](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/backup_registry_items.py#L428) — `area`@16

**Keep.** Dispatch and identity handling for the registry-item types supported by this backup/compare operation. Other native registries are not automatically restorable.

### A136

[src/ha_mcp/backup_registry_items.py:458](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/backup_registry_items.py#L458) — `label`@36

**Keep.** Dispatch and identity handling for the registry-item types supported by this backup/compare operation. Other native registries are not automatically restorable.

### A137

[src/ha_mcp/backup_registry_items.py:472](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/backup_registry_items.py#L472) — `label`@18

**Keep.** Dispatch and identity handling for the registry-item types supported by this backup/compare operation. Other native registries are not automatically restorable.

### A138

[src/ha_mcp/backup_registry_items.py:485](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/backup_registry_items.py#L485) — `device`@49★, `entity`@59★

**Keep.** Dispatch and identity handling for the registry-item types supported by this backup/compare operation. Other native registries are not automatically restorable.

### A139

[src/ha_mcp/backup_registry_items.py:508](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/backup_registry_items.py#L508) — `device`@45

**Keep.** Dispatch and identity handling for the registry-item types supported by this backup/compare operation. Other native registries are not automatically restorable.

### A140

[src/ha_mcp/client/admin_routes.py:24](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/client/admin_routes.py#L24) — `template`@20

**Keep.** HTTP route classified for administrative access; independent access policy.

### A141

[src/ha_mcp/client/rest_client.py:969](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/client/rest_client.py#L969) — `hassio`@58

**Derive.** Repeats the implementation of Core's is_hassio(hass). Use that helper inside Core; a component-free caller can consume installation information already exposed by HA. Preserve the operation-specific consequence of the check. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/helpers/hassio.py#L9)

### A142

[src/ha_mcp/policy/evaluator.py:502](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/policy/evaluator.py#L502) — `config`@57

**Keep.** Addressing syntax in HA-MCP's policy evaluator.

### A143

[src/ha_mcp/policy/evaluator.py:505](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/policy/evaluator.py#L505) — `config`@33

**Keep.** Addressing syntax in HA-MCP's policy evaluator.

### A144

[src/ha_mcp/settings_ui/_handlers_advanced.py:94](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/settings_ui/_handlers_advanced.py#L94) — `addon`@18

**Keep.** Settings origin, editability rules or theme color roles defined by HA-MCP.

### A145

[src/ha_mcp/settings_ui/_handlers_backups.py:365](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/settings_ui/_handlers_backups.py#L365) — `addon`@36, `file`@45

**Keep.** Settings origin, editability rules or theme color roles defined by HA-MCP.

### A146

[src/ha_mcp/settings_ui/_handlers_server.py:422](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/settings_ui/_handlers_server.py#L422) — `addon`@36, `file`@45

**Keep.** Settings origin, editability rules or theme color roles defined by HA-MCP.

### A147

[src/ha_mcp/settings_ui/_handlers_server.py:521](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/settings_ui/_handlers_server.py#L521) — `addon`@22

**Keep.** Settings origin, editability rules or theme color roles defined by HA-MCP.

### A148

[src/ha_mcp/settings_ui/_handlers_server.py:523](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/settings_ui/_handlers_server.py#L523) — `file`@25

**Keep.** Settings origin, editability rules or theme color roles defined by HA-MCP.

### A149

[src/ha_mcp/settings_ui/_theme.py:41](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/settings_ui/_theme.py#L41) — `text`@30

**Keep.** Settings origin, editability rules or theme color roles defined by HA-MCP.

### A150

[src/ha_mcp/tools/addon_connection_hints.py:69](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/addon_connection_hints.py#L69) — `esphome`@13

**Keep.** Special ESPHome connection advice gated on the app slug and port. Core flow-source vocabulary cannot supply this advice.

### A151

[src/ha_mcp/tools/app_reads.py:113](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/app_reads.py#L113) — `text`@16

**Read.** Looks for the text member of an app response to consume the data actually returned.

### A152

[src/ha_mcp/tools/area_messages.py:83](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/area_messages.py#L83) — `area`@16

**Keep.** Chooses the creation/update message appropriate to the area or floor operation.

### A153

[src/ha_mcp/tools/area_messages.py:85](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/area_messages.py#L85) — `floor`@18

**Keep.** Chooses the creation/update message appropriate to the area or floor operation.

### A154

[src/ha_mcp/tools/auto_backup.py:476](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/auto_backup.py#L476) — `integration`@53

**Keep.** Backup dispatch by HA-MCP snapshot target.

### A155

[src/ha_mcp/tools/auto_backup.py:485](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/auto_backup.py#L485) — `file`@21

**Keep.** Backup dispatch by HA-MCP snapshot target.

### A156

[src/ha_mcp/tools/automation_errors.py:84](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/automation_errors.py#L84) — `trigger`@26

**Derive.** Copies the three legacy and modern automation section spellings. Core's automation config already canonicalizes them in _backward_compat_schema before its platform schema. Read/validate through that native path; retain caller-facing diagnostics and write safeguards. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/automation/config.py#L78)

### A157

[src/ha_mcp/tools/automation_errors.py:85](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/automation_errors.py#L85) — `condition`@28

**Derive.** Copies the three legacy and modern automation section spellings. Core's automation config already canonicalizes them in _backward_compat_schema before its platform schema. Read/validate through that native path; retain caller-facing diagnostics and write safeguards. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/automation/config.py#L78)

### A158

[src/ha_mcp/tools/automation_errors.py:86](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/automation_errors.py#L86) — `action`@25

**Derive.** Copies the three legacy and modern automation section spellings. Core's automation config already canonicalizes them in _backward_compat_schema before its platform schema. Read/validate through that native path; retain caller-facing diagnostics and write safeguards. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/automation/config.py#L78)

### A159

[src/ha_mcp/tools/automation_errors.py:169](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/automation_errors.py#L169) — `trigger`@32★, `condition`@43★

**Keep.** Trigger and condition are the two description catalogs this bridge implements. It reads the actual registered platforms; these are operation selectors. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/automation/config.py)

### A160

[src/ha_mcp/tools/automation_errors.py:198](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/automation_errors.py#L198) — `condition`@53

**Keep.** Checks malformed input to add a targeted suggestion after Core has rejected it. Core still decides validity. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/automation/config.py#L78)

### A161

[src/ha_mcp/tools/automation_errors.py:243](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/automation_errors.py#L243) — `trigger`@29★, `condition`@40★

**Keep.** Trigger and condition are the two description catalogs this bridge implements. It reads the actual registered platforms; these are operation selectors. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/automation/config.py)

### A162

[src/ha_mcp/tools/backup.py:175](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/backup.py#L175) — `import`@17

**Keep.** Backup action names, identifier normalization and output labels belong to HA-MCP.

### A163

[src/ha_mcp/tools/backup.py:464](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/backup.py#L464) — `entity`@48

**Keep.** Backup action names, identifier normalization and output labels belong to HA-MCP.

### A164

[src/ha_mcp/tools/backup.py:711](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/backup.py#L711) — `text`@46

**Keep.** Backup action names, identifier normalization and output labels belong to HA-MCP.

### A165

[src/ha_mcp/tools/backup_access.py:30](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/backup_access.py#L30) — `import`@18

**Keep.** Backup action names, identifier normalization and output labels belong to HA-MCP.

### A166

[src/ha_mcp/tools/backup_access.py:176](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/backup_access.py#L176) — `hassio`@6

**Keep.** Explicit backup-access policy for service names/proxy routes. Core accepting a call would not authorize it.

### A167

[src/ha_mcp/tools/backup_access.py:177](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/backup_access.py#L177) — `hassio`@6

**Keep.** Explicit backup-access policy for service names/proxy routes. Core accepting a call would not authorize it.

### A168

[src/ha_mcp/tools/backup_access.py:178](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/backup_access.py#L178) — `hassio`@6

**Keep.** Explicit backup-access policy for service names/proxy routes. Core accepting a call would not authorize it.

### A169

[src/ha_mcp/tools/backup_access.py:179](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/backup_access.py#L179) — `hassio`@6

**Keep.** Explicit backup-access policy for service names/proxy routes. Core accepting a call would not authorize it.

### A170

[src/ha_mcp/tools/backup_access.py:223](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/backup_access.py#L223) — `hassio`@43

**Keep.** Explicit backup-access policy for service names/proxy routes. Core accepting a call would not authorize it.

### A171

[src/ha_mcp/tools/backup_snapshot.py:101](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/backup_snapshot.py#L101) — `hassio`@20

**Derive.** Repeats the implementation of Core's is_hassio(hass). Use that helper inside Core; a component-free caller can consume installation information already exposed by HA. Preserve the operation-specific consequence of the check. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/helpers/hassio.py#L9)

### A172

[src/ha_mcp/tools/best_practice_checker.py:146](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/best_practice_checker.py#L146) — `action`@29

**Mixed.** Best-practice rule needs to recognize a service action. The service/action aliases duplicate Core syntax; normalize/classify with Core while preserving the advisory policy. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/helpers/config_validation.py#L2209)

### A173

[src/ha_mcp/tools/best_practice_checker.py:252](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/best_practice_checker.py#L252) — `template`@41

**Keep.** Targets a particular construct for an opinionated best-practice warning or traversal. Core accepting that construct does not decide whether HA-MCP should warn. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/helpers/config_validation.py#L2209)

### A174

[src/ha_mcp/tools/best_practice_checker.py:498](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/best_practice_checker.py#L498) — `choose`@8

**Keep.** Targets a particular construct for an opinionated best-practice warning or traversal. Core accepting that construct does not decide whether HA-MCP should warn. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/helpers/config_validation.py#L2209)

### A175

[src/ha_mcp/tools/best_practice_checker.py:677](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/best_practice_checker.py#L677) — `device`@24

**Keep.** Targets a particular construct for an opinionated best-practice warning or traversal. Core accepting that construct does not decide whether HA-MCP should warn. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/helpers/config_validation.py#L2209)

### A176

[src/ha_mcp/tools/best_practice_checker.py:690](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/best_practice_checker.py#L690) — `template`@24

**Keep.** Targets a particular construct for an opinionated best-practice warning or traversal. Core accepting that construct does not decide whether HA-MCP should warn. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/helpers/config_validation.py#L2209)

### A177

[src/ha_mcp/tools/best_practice_checker.py:850](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/best_practice_checker.py#L850) — `choose`@8

**Keep.** Targets a particular construct for an opinionated best-practice warning or traversal. Core accepting that construct does not decide whether HA-MCP should warn. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/helpers/config_validation.py#L2209)

### A178

[src/ha_mcp/tools/best_practice_variables.py:107](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/best_practice_variables.py#L107) — `ignore`@9

**Unrelated.** Jinja/token parsing for linting template variables; neither token is a config-entry source.

### A179

[src/ha_mcp/tools/best_practice_variables.py:108](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/best_practice_variables.py#L108) — `import`@9

**Unrelated.** Jinja/token parsing for linting template variables; neither token is a config-entry source.

### A180

[src/ha_mcp/tools/blueprint_sources.py:57](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/blueprint_sources.py#L57) — `file`@31

**Keep.** Source labels for HA-MCP blueprint discovery.

### A181

[src/ha_mcp/tools/bug_report_sources.py:144](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/bug_report_sources.py#L144) — `hassio`@5

**Keep.** Privacy boundary on environment details and URL hosts in bug reports. The field subset is intentional.

### A182

[src/ha_mcp/tools/bug_report_sources.py:234](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/bug_report_sources.py#L234) — `external`@33

**Keep.** Privacy boundary on environment details and URL hosts in bug reports. The field subset is intentional.

### A183

[src/ha_mcp/tools/component_automation.py:89](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/component_automation.py#L89) — `trigger`@32★, `condition`@43★

**Keep.** Trigger and condition are the two description catalogs this bridge implements. It reads the actual registered platforms; these are operation selectors. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/automation/config.py)

### A184

[src/ha_mcp/tools/component_config_reads.py:156](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/component_config_reads.py#L156) — `loaded`@12

**Read.** Checks that a scene lookup supplied its boolean loaded field. It is a key-presence check, not a comparison against ConfigEntryState.LOADED.

### A185

[src/ha_mcp/tools/component_devices.py:121](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/component_devices.py#L121) — `device`@40

**Read.** Checks that the component's device lookup returned a device record.

### A186

[src/ha_mcp/tools/component_flow.py:67](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/component_flow.py#L67) — `form`@29★

**Read.** Branches on the type of a flow step already returned by HA. No list of valid flow types is enforced here. Where running inside Core, the enum member can replace the literal; the caller still needs this branch. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A187

[src/ha_mcp/tools/config_entry_backup.py:107](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/config_entry_backup.py#L107) — `integration`@18

**Keep.** Integration identifies the snapshot kind in HA-MCP's restore route.

### A188

[src/ha_mcp/tools/config_entry_flow.py:63](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/config_entry_flow.py#L63) — `device_class`@9

**Keep.** Allowlist of safe labels to include in an error message. It suppresses potentially sensitive field names; it does not restrict fields HA accepts.

### A189

[src/ha_mcp/tools/config_entry_flow.py:64](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/config_entry_flow.py#L64) — `icon`@9

**Keep.** Allowlist of safe labels to include in an error message. It suppresses potentially sensitive field names; it does not restrict fields HA accepts.

### A190

[src/ha_mcp/tools/config_entry_flow.py:66](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/config_entry_flow.py#L66) — `state`@9

**Keep.** Allowlist of safe labels to include in an error message. It suppresses potentially sensitive field names; it does not restrict fields HA accepts.

### A191

[src/ha_mcp/tools/config_entry_flow.py:67](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/config_entry_flow.py#L67) — `state_class`@9

**Keep.** Allowlist of safe labels to include in an error message. It suppresses potentially sensitive field names; it does not restrict fields HA accepts.

### A192

[src/ha_mcp/tools/config_entry_flow.py:69](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/config_entry_flow.py#L69) — `unit_of_measurement`@9

**Keep.** Allowlist of safe labels to include in an error message. It suppresses potentially sensitive field names; it does not restrict fields HA accepts.

### A193

[src/ha_mcp/tools/config_entry_flow_form.py:54](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/config_entry_flow_form.py#L54) — `constant`@29★

**Read.** Reads the fixed value from the serialized constant field actually offered by the flow. Choosing a submitted value remains necessary. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/helpers/selector.py)

### A194

[src/ha_mcp/tools/config_entry_flow_form.py:106](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/config_entry_flow_form.py#L106) — `action`@16

**Keep.** Guard against malformed agent-supplied action lists accepted by the action selector. The safeguard has a separate purpose from the selector schema. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/helpers/selector.py)

### A195

[src/ha_mcp/tools/config_file_visibility.py:299](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/config_file_visibility.py#L299) — `file`@25

**Keep.** File and YAML are HA-MCP backup types checked by visibility policy.

### A196

[src/ha_mcp/tools/config_flows_in_progress.py:110](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/config_flows_in_progress.py#L110) — `reauth`@76★

**Keep.** Prevents ignoring an existing entry's reauth flow because that could replace the entry. The native source tag is real; the refusal is an HA-MCP safeguard. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/config_entries.py#L2353)

### A197

[src/ha_mcp/tools/config_helpers/create.py:160](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/config_helpers/create.py#L160) — `icon`@14

**Keep.** Maps the user-supplied edits this operation implements into registry changes; omitted arguments, clear semantics and per-field handling matter. This is not advertised as a complete registry schema. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/config/entity_registry.py#L180)

### A198

[src/ha_mcp/tools/config_helpers/create.py:161](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/config_helpers/create.py#L161) — `area`@14

**Keep.** Maps the user-supplied edits this operation implements into registry changes; omitted arguments, clear semantics and per-field handling matter. This is not advertised as a complete registry schema. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/config/entity_registry.py#L180)

### A199

[src/ha_mcp/tools/config_helpers/create.py:251](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/config_helpers/create.py#L251) — `icon`@14

**Keep.** Maps the user-supplied edits this operation implements into registry changes; omitted arguments, clear semantics and per-field handling matter. This is not advertised as a complete registry schema. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/config/entity_registry.py#L180)

### A200

[src/ha_mcp/tools/config_helpers/flow.py:157](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/config_helpers/flow.py#L157) — `icon`@29

**Keep.** Maps the user-supplied edits this operation implements into registry changes; omitted arguments, clear semantics and per-field handling matter. This is not advertised as a complete registry schema. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/config/entity_registry.py#L180)

### A201

[src/ha_mcp/tools/config_helpers/flow.py:327](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/config_helpers/flow.py#L327) — `icon`@51

**Keep.** Maps the user-supplied edits this operation implements into registry changes; omitted arguments, clear semantics and per-field handling matter. This is not advertised as a complete registry schema. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/config/entity_registry.py#L180)

### A202

[src/ha_mcp/tools/config_helpers/icon_route.py:32](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/config_helpers/icon_route.py#L32) — `icon`@57

**Read.** Checks whether the live helper form actually offers the icon field; already reads native capability.

### A203

[src/ha_mcp/tools/config_helpers/registry.py:175](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/config_helpers/registry.py#L175) — `area`@25

**Keep.** Maps requested metadata to its registry, identifier and diagnostic labels. The values trigger distinct registry reads. The native registry supplies the records.

### A204

[src/ha_mcp/tools/config_helpers/registry.py:176](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/config_helpers/registry.py#L176) — `label`@26

**Keep.** Maps requested metadata to its registry, identifier and diagnostic labels. The values trigger distinct registry reads. The native registry supplies the records.

### A205

[src/ha_mcp/tools/config_helpers/registry.py:178](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/config_helpers/registry.py#L178) — `floor`@27

**Keep.** Maps requested metadata to its registry, identifier and diagnostic labels. The values trigger distinct registry reads. The native registry supplies the records.

### A206

[src/ha_mcp/tools/config_helpers/registry.py:219](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/config_helpers/registry.py#L219) — `area`@24

**Keep.** Maps requested metadata to its registry, identifier and diagnostic labels. The values trigger distinct registry reads. The native registry supplies the records.

### A207

[src/ha_mcp/tools/config_helpers/registry.py:233](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/config_helpers/registry.py#L233) — `floor`@24

**Keep.** Maps requested metadata to its registry, identifier and diagnostic labels. The values trigger distinct registry reads. The native registry supplies the records.

### A208

[src/ha_mcp/tools/config_helpers/registry.py:239](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/config_helpers/registry.py#L239) — `area`@14

**Keep.** Maps requested metadata to its registry, identifier and diagnostic labels. The values trigger distinct registry reads. The native registry supplies the records.

### A209

[src/ha_mcp/tools/config_helpers/registry.py:240](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/config_helpers/registry.py#L240) — `label`@16

**Keep.** Maps requested metadata to its registry, identifier and diagnostic labels. The values trigger distinct registry reads. The native registry supplies the records.

### A210

[src/ha_mcp/tools/config_helpers/registry.py:242](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/config_helpers/registry.py#L242) — `floor`@15

**Keep.** Maps requested metadata to its registry, identifier and diagnostic labels. The values trigger distinct registry reads. The native registry supplies the records.

### A211

[src/ha_mcp/tools/config_helpers/registry.py:333](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/config_helpers/registry.py#L333) — `area`@16

**Keep.** Maps requested metadata to its registry, identifier and diagnostic labels. The values trigger distinct registry reads. The native registry supplies the records.

### A212

[src/ha_mcp/tools/config_helpers/registry.py:798](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/config_helpers/registry.py#L798) — `icon`@73

**Keep.** Maps the user-supplied edits this operation implements into registry changes; omitted arguments, clear semantics and per-field handling matter. This is not advertised as a complete registry schema. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/config/entity_registry.py#L180)

### A213

[src/ha_mcp/tools/config_helpers/update.py:282](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/config_helpers/update.py#L282) — `icon`@22

**Keep.** Maps the user-supplied edits this operation implements into registry changes; omitted arguments, clear semantics and per-field handling matter. This is not advertised as a complete registry schema. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/config/entity_registry.py#L180)

### A214

[src/ha_mcp/tools/config_helpers/update.py:283](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/config_helpers/update.py#L283) — `area`@22

**Keep.** Maps the user-supplied edits this operation implements into registry changes; omitted arguments, clear semantics and per-field handling matter. This is not advertised as a complete registry schema. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/config/entity_registry.py#L180)

### A215

[src/ha_mcp/tools/config_helpers/update.py:364](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/config_helpers/update.py#L364) — `icon`@14

**Keep.** Maps the user-supplied edits this operation implements into registry changes; omitted arguments, clear semantics and per-field handling matter. This is not advertised as a complete registry schema. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/config/entity_registry.py#L180)

### A216

[src/ha_mcp/tools/config_write_errors.py:48](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/config_write_errors.py#L48) — `action`@53

**Mixed.** The early check for mistaken script/automation shape copies legacy/current automation key spellings. Let Core validate or canonicalize first, keeping the tailored explanation. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/automation/config.py#L78)

### A217

[src/ha_mcp/tools/config_write_errors.py:60](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/config_write_errors.py#L60) — `trigger`@25

**Mixed.** The early check for mistaken script/automation shape copies legacy/current automation key spellings. Let Core validate or canonicalize first, keeping the tailored explanation. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/automation/config.py#L78)

### A218

[src/ha_mcp/tools/dashboard_list_checks.py:64](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/dashboard_list_checks.py#L64) — `config`@21

**Keep.** HA-MCP distinguishes config, patch and transform inputs for diagnostics.

### A219

[src/ha_mcp/tools/device_control.py:391](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/device_control.py#L391) — `color_temp`@14

**Adjacent.** This line translates the legacy mireds argument for clients. The adjacent _DOMAIN_PARAMS table, used to forward the result, silently drops other valid light service fields, including hs_color and transition. Use native service fields for dispatch; handle legacy input conversion separately. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/light/services.yaml#L188)

### A220

[src/ha_mcp/tools/device_control.py:755](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/device_control.py#L755) — `action`@49

**Keep.** Required keys and error handling for HA-MCP's action/operation wrapper.

### A221

[src/ha_mcp/tools/flow_steps_rest.py:64](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/flow_steps_rest.py#L64) — `config`@18, `reconfigure`@28, `reauth`@43

**Keep.** Names the manager, target, operation or translation namespace used by this tool. These are routes or caller choices; the whole list of Core flow results is a different contract. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A222

[src/ha_mcp/tools/flow_steps_rest.py:79](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/flow_steps_rest.py#L79) — `config`@46

**Keep.** Names the manager, target, operation or translation namespace used by this tool. These are routes or caller choices; the whole list of Core flow results is a different contract. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A223

[src/ha_mcp/tools/flow_steps_rest.py:132](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/flow_steps_rest.py#L132) — `create_entry`@49★

**Read.** Branches on the type of a flow step already returned by HA. No list of valid flow types is enforced here. Where running inside Core, the enum member can replace the literal; the caller still needs this branch. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A224

[src/ha_mcp/tools/flow_steps_rest.py:173](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/flow_steps_rest.py#L173) — `config`@27

**Keep.** Names the manager, target, operation or translation namespace used by this tool. These are routes or caller choices; the whole list of Core flow results is a different contract. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A225

[src/ha_mcp/tools/flow_steps_rest.py:177](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/flow_steps_rest.py#L177) — `reconfigure`@27

**Keep.** Names the manager, target, operation or translation namespace used by this tool. These are routes or caller choices; the whole list of Core flow results is a different contract. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A226

[src/ha_mcp/tools/flow_steps_rest.py:248](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/flow_steps_rest.py#L248) — `create_entry`@44★

**Read.** Branches on the type of a flow step already returned by HA. No list of valid flow types is enforced here. Where running inside Core, the enum member can replace the literal; the caller still needs this branch. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A227

[src/ha_mcp/tools/flow_target.py:11](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/flow_target.py#L11) — `config`@20, `reconfigure`@41, `reauth`@56

**Keep.** Names the manager, target, operation or translation namespace used by this tool. These are routes or caller choices; the whole list of Core flow results is a different contract. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A228

[src/ha_mcp/tools/flow_target.py:14](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/flow_target.py#L14) — `create_entry`@22★, `abort`@38★

**Derive.** A second definition of when a flow has ended. Core publishes FLOW_NOT_COMPLETE_STEPS and the manager owns whether a flow is still in progress. Preserve unknown/future-result handling instead of blindly inverting a membership test. Use the native lifecycle through the component; preserve native REST results in fallback. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A229

[src/ha_mcp/tools/flow_target.py:37](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/flow_target.py#L37) — `config`@29

**Keep.** Names the manager, target, operation or translation namespace used by this tool. These are routes or caller choices; the whole list of Core flow results is a different contract. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A230

[src/ha_mcp/tools/flow_target.py:79](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/flow_target.py#L79) — `abort`@28★, `reconfigure`@55★, `reauth`@70★

**Mixed.** abort is a Core result; reconfigure and reauth here are HA-MCP targets whose successful operation may abort. Preserve success interpretation; use the native result/target evidence. Not a list of all valid Core values. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A231

[src/ha_mcp/tools/flow_target.py:95](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/flow_target.py#L95) — `config`@23

**Keep.** Names the manager, target, operation or translation namespace used by this tool. These are routes or caller choices; the whole list of Core flow results is a different contract. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A232

[src/ha_mcp/tools/flow_target.py:97](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/flow_target.py#L97) — `config`@24

**Keep.** Names the manager, target, operation or translation namespace used by this tool. These are routes or caller choices; the whole list of Core flow results is a different contract. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A233

[src/ha_mcp/tools/flow_target.py:99](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/flow_target.py#L99) — `reauth`@33★, `reconfigure`@43★

**Read.** Compares the native source of a live flow for identity/routing. SOURCE_REAUTH and SOURCE_RECONFIGURE exist in Core; use them in component code. The caller's choice of which flow to operate remains. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/config_entries.py#L2353)

### A234

[src/ha_mcp/tools/flow_target.py:101](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/flow_target.py#L101) — `reconfigure`@24★, `reauth`@39★

**Keep.** Names the manager, target, operation or translation namespace used by this tool. These are routes or caller choices; the whole list of Core flow results is a different contract. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A235

[src/ha_mcp/tools/flow_target.py:103](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/flow_target.py#L103) — `config`@24

**Keep.** Names the manager, target, operation or translation namespace used by this tool. These are routes or caller choices; the whole list of Core flow results is a different contract. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A236

[src/ha_mcp/tools/hacs_github.py:41](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/hacs_github.py#L41) — `loaded`@17★

**Read.** Reads the returned config-entry state to distinguish a loaded integration. It does not list all possible entry states; native ConfigEntryState.LOADED is available inside HA. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/config_entries.py#L2353)

### A237

[src/ha_mcp/tools/hacs_github.py:120](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/hacs_github.py#L120) — `form`@56★

**Read.** Branches on the type of a flow step already returned by HA. No list of valid flow types is enforced here. Where running inside Core, the enum member can replace the literal; the caller still needs this branch. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A238

[src/ha_mcp/tools/hacs_source.py:65](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/hacs_source.py#L65) — `loaded`@42

**Read.** Reads the returned config-entry state to distinguish a loaded integration. It does not list all possible entry states; native ConfigEntryState.LOADED is available inside HA. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/config_entries.py#L2353)

### A239

[src/ha_mcp/tools/helpers.py:193](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/helpers.py#L193) — `config`@21

**Keep.** HA-MCP distinguishes config, patch and transform inputs for diagnostics.

### A240

[src/ha_mcp/tools/helpers.py:217](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/helpers.py#L217) — `config`@38★

**Keep.** HA-MCP distinguishes config, patch and transform inputs for diagnostics.

### A241

[src/ha_mcp/tools/ignored_entries.py:18](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/ignored_entries.py#L18) — `ignore`@31★

**Keep.** Normalization and refusal for a single already-selected ignored entry. Core reports domain-wide flow support even for ignored records; the guard prevents a known failed or unsafe operation. Keep it. A list filter would lose the record the caller is asking about. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/config_entries.py#L2353)

### A242

[src/ha_mcp/tools/ignored_entries.py:25](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/ignored_entries.py#L25) — `ignore`@31★

**Keep.** Normalization and refusal for a single already-selected ignored entry. Core reports domain-wide flow support even for ignored records; the guard prevents a known failed or unsafe operation. Keep it. A list filter would lose the record the caller is asking about. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/config_entries.py#L2353)

### A243

[src/ha_mcp/tools/integration_entry_settings.py:73](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/integration_entry_settings.py#L73) — `ignore`@39

**Keep.** Checks mutually exclusive arguments for HA-MCP's integration operations.

### A244

[src/ha_mcp/tools/integration_flow_steps.py:98](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/integration_flow_steps.py#L98) — `reauth`@49

**Keep.** Names the manager, target, operation or translation namespace used by this tool. These are routes or caller choices; the whole list of Core flow results is a different contract. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A245

[src/ha_mcp/tools/integration_flow_steps.py:156](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/integration_flow_steps.py#L156) — `config`@52

**Keep.** Names the manager, target, operation or translation namespace used by this tool. These are routes or caller choices; the whole list of Core flow results is a different contract. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A246

[src/ha_mcp/tools/integration_flow_steps.py:157](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/integration_flow_steps.py#L157) — `config`@45

**Keep.** Names the manager, target, operation or translation namespace used by this tool. These are routes or caller choices; the whole list of Core flow results is a different contract. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A247

[src/ha_mcp/tools/integration_flow_steps.py:271](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/integration_flow_steps.py#L271) — `reauth`@27

**Keep.** Names the manager, target, operation or translation namespace used by this tool. These are routes or caller choices; the whole list of Core flow results is a different contract. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A248

[src/ha_mcp/tools/integration_flow_steps.py:459](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/integration_flow_steps.py#L459) — `config`@28

**Keep.** Names the manager, target, operation or translation namespace used by this tool. These are routes or caller choices; the whole list of Core flow results is a different contract. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A249

[src/ha_mcp/tools/integration_schema.py:36](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/integration_schema.py#L36) — `reconfigure`@34

**Keep.** Names the manager, target, operation or translation namespace used by this tool. These are routes or caller choices; the whole list of Core flow results is a different contract. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A250

[src/ha_mcp/tools/integration_schema.py:98](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/integration_schema.py#L98) — `form`@40★

**Read.** Branches on the type of a flow step already returned by HA. No list of valid flow types is enforced here. Where running inside Core, the enum member can replace the literal; the caller still needs this branch. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A251

[src/ha_mcp/tools/integration_schema.py:156](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/integration_schema.py#L156) — `reconfigure`@24

**Keep.** Names the manager, target, operation or translation namespace used by this tool. These are routes or caller choices; the whole list of Core flow results is a different contract. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A252

[src/ha_mcp/tools/integration_set_flow.py:51](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/integration_set_flow.py#L51) — `reauth`@53★

**Read.** Compares the native source of a live flow for identity/routing. SOURCE_REAUTH and SOURCE_RECONFIGURE exist in Core; use them in component code. The caller's choice of which flow to operate remains. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/config_entries.py#L2353)

### A253

[src/ha_mcp/tools/integration_set_flow.py:89](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/integration_set_flow.py#L89) — `config`@23

**Keep.** Names the manager, target, operation or translation namespace used by this tool. These are routes or caller choices; the whole list of Core flow results is a different contract. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A254

[src/ha_mcp/tools/log_sources_logbook.py:586](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/log_sources_logbook.py#L586) — `state`@13

**Read.** Identifies state rows without a name in returned Logbook data for display.

### A255

[src/ha_mcp/tools/reference_validator.py:23](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/reference_validator.py#L23) — `entity`@30, `device`@40, `area`@50, `floor`@58, `label`@67

**Keep.** Enumerates the reference kinds for which this validator has handlers; service is an operation kind too.

### A256

[src/ha_mcp/tools/scene_discovery.py:78](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/scene_discovery.py#L78) — `entity`@27★

**Keep.** Search categories used for the HA-MCP response or for selecting a component search operation.

### A257

[src/ha_mcp/tools/script_sequence_run.py:54](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/script_sequence_run.py#L54) — `action`@24

**Mixed.** Service-call detection in the pre-execution guard repeats native action alias/classification logic. Core's determine_script_action and validation schema already describe those spellings. Keep the permission check and templated-action refusal. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/helpers/config_validation.py#L2209)

### A258

[src/ha_mcp/tools/search/component.py:130](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/search/component.py#L130) — `config_entry`@49

**Keep.** Search categories used for the HA-MCP response or for selecting a component search operation.

### A259

[src/ha_mcp/tools/search/component.py:613](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/search/component.py#L613) — `config_entry`@68

**Keep.** Search categories used for the HA-MCP response or for selecting a component search operation.

### A260

[src/ha_mcp/tools/search/entities.py:49](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/search/entities.py#L49) — `state`@5

**Mixed.** State is a real Core field, while score and match_type in the same tuple belong to HA-MCP. The tool uses this tuple to build an input allowlist that rejects returned disabled_by. Derive native selectable fields from the served contract; keep search-owned metadata. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/config/entity_registry.py#L180)

### A261

[src/ha_mcp/tools/search/entities.py:62](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/search/entities.py#L62) — `area`@40, `floor`@48

**Keep.** Opt-in enriched, human-readable fields of the search tool. Area and floor names require registry joins; these are not all fields of a Core entity row. They should not constrain which native fields may be projected. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/config/entity_registry.py#L180)

### A262

[src/ha_mcp/tools/search/entities.py:613](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/search/entities.py#L613) — `area`@45, `floor`@53

**Adjacent.** These checks drive a server-side, component-free join of multiple native endpoints for names. The helper explicitly performs the join; #2632 calls for native fallback data plus a capability warning when the component-only enrichment is unavailable. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/config/entity_registry.py#L180)

### A263

[src/ha_mcp/tools/search/entities.py:627](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/search/entities.py#L627) — `area`@30★, `floor`@38★, `label`@47★

**Adjacent.** These checks drive a server-side, component-free join of multiple native endpoints for names. The helper explicitly performs the join; #2632 calls for native fallback data plus a capability warning when the component-only enrichment is unavailable. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/config/entity_registry.py#L180)

### A264

[src/ha_mcp/tools/search/notes.py:51](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/search/notes.py#L51) — `config_entry`@13

**Keep.** Search categories used for the HA-MCP response or for selecting a component search operation.

### A265

[src/ha_mcp/tools/search/registry_names.py:22](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/search/registry_names.py#L22) — `area`@52★, `floor`@60★, `label`@69★

**Keep.** Visibility safeguard restricts which registry name-search categories can be served without exposing hidden items. Broadening to every native registry type would change that policy.

### A266

[src/ha_mcp/tools/search/state.py:114](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/search/state.py#L114) — `state`@46

**Read.** Confirms a returned response has its state member.

### A267

[src/ha_mcp/tools/smart_search/graph.py:77](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/smart_search/graph.py#L77) — `area`@6, `device`@14, `floor`@24, `label`@33, `config_entry`@42, `integration`@58, `entity`@73

**Keep.** Classifies related items as membership versus consumer references for a rename-impact question. Core's related graph supplies the items; it does not label the response with HA-MCP's impact buckets. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/search/__init__.py#L70)

### A268

[src/ha_mcp/tools/system_health_sections.py:337](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/system_health_sections.py#L337) — `hassio`@8

**Derive.** Repeats the implementation of Core's is_hassio(hass). Use that helper inside Core; a component-free caller can consume installation information already exposed by HA. Preserve the operation-specific consequence of the check. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/helpers/hassio.py#L9)

### A269

[src/ha_mcp/tools/system_health_sections.py:377](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/system_health_sections.py#L377) — `ignore`@36★

**Mixed.** Filtering ignored config entries repeats a native selection where Core's async_entries supports include_ignore. Use that when selecting inside the component. A tool explicitly listing ignored records still needs an ignore predicate or native equivalent; retain its intended selection. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/config_entries.py#L2353)

### A270

[src/ha_mcp/tools/system_health_sections.py:384](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/system_health_sections.py#L384) — `loaded`@30★

**Read.** Reads the returned config-entry state to distinguish a loaded integration. It does not list all possible entry states; native ConfigEntryState.LOADED is available inside HA. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/config_entries.py#L2353)

### A271

[src/ha_mcp/tools/tools_areas.py:277](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_areas.py#L277) — `area`@28★, `floor`@36★

**Keep.** The area/floor tool deliberately supports two kinds, with different endpoints, identity keys and edit behavior. These are its operations and routing.

### A272

[src/ha_mcp/tools/tools_areas.py:360](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_areas.py#L360) — `area`@20

**Keep.** The area/floor tool deliberately supports two kinds, with different endpoints, identity keys and edit behavior. These are its operations and routing.

### A273

[src/ha_mcp/tools/tools_areas.py:501](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_areas.py#L501) — `area`@20

**Keep.** The area/floor tool deliberately supports two kinds, with different endpoints, identity keys and edit behavior. These are its operations and routing.

### A274

[src/ha_mcp/tools/tools_areas.py:635](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_areas.py#L635) — `area`@21★, `floor`@29★

**Keep.** The area/floor tool deliberately supports two kinds, with different endpoints, identity keys and edit behavior. These are its operations and routing.

### A275

[src/ha_mcp/tools/tools_areas.py:857](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_areas.py#L857) — `area`@24

**Keep.** The area/floor tool deliberately supports two kinds, with different endpoints, identity keys and edit behavior. These are its operations and routing.

### A276

[src/ha_mcp/tools/tools_areas.py:887](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_areas.py#L887) — `area`@21★, `floor`@29★

**Keep.** The area/floor tool deliberately supports two kinds, with different endpoints, identity keys and edit behavior. These are its operations and routing.

### A277

[src/ha_mcp/tools/tools_areas.py:905](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_areas.py#L905) — `area`@47

**Keep.** The area/floor tool deliberately supports two kinds, with different endpoints, identity keys and edit behavior. These are its operations and routing.

### A278

[src/ha_mcp/tools/tools_areas.py:906](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_areas.py#L906) — `area`@39

**Keep.** The area/floor tool deliberately supports two kinds, with different endpoints, identity keys and edit behavior. These are its operations and routing.

### A279

[src/ha_mcp/tools/tools_assist_pipeline.py:43](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_assist_pipeline.py#L43) — `language`@5

**Derive.** _PIPELINE_FIELDS explicitly mirrors the Core pipeline write schema and is used to whitelist outgoing keys. Get the create/update schema from Core; do not send the read-only pipeline ID. Core's command schema declares acknowledge_media_id and this helper drops it from a sample payload. Core's Pipeline model also omits it, so this proves schema drift, not successful end-to-end support for that field. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/assist_pipeline/pipeline.py#L69)

### A280

[src/ha_mcp/tools/tools_assist_pipeline.py:381](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_assist_pipeline.py#L381) — `language`@55

**Keep.** Ordered fallback for selecting a usable processing language from a pipeline. This is a preference order, not the pipeline schema. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/assist_pipeline/pipeline.py#L69)

### A281

[src/ha_mcp/tools/tools_assist_pipeline.py:433](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_assist_pipeline.py#L433) — `language`@18

**Read.** Serializes the supplied conversation call parameters, including its language.

### A282

[src/ha_mcp/tools/tools_blueprints.py:273](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_blueprints.py#L273) — `import`@36

**Keep.** Public blueprint operation names; import means importing a blueprint.

### A283

[src/ha_mcp/tools/tools_blueprints.py:425](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_blueprints.py#L425) — `import`@26

**Keep.** Public blueprint operation names; import means importing a blueprint.

### A284

[src/ha_mcp/tools/tools_bug_report.py:590](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_bug_report.py#L590) — `hassio`@16

**Derive.** Repeats the implementation of Core's is_hassio(hass). Use that helper inside Core; a component-free caller can consume installation information already exposed by HA. Preserve the operation-specific consequence of the check. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/helpers/hassio.py#L9)

### A285

[src/ha_mcp/tools/tools_bug_report.py:855](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_bug_report.py#L855) — `addon`@34

**Keep.** HA-MCP installation classification and settings-source edit rules.

### A286

[src/ha_mcp/tools/tools_config_automations.py:122](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_config_automations.py#L122) — `trigger`@5

**Derive.** Copies the three legacy and modern automation section spellings. Core's automation config already canonicalizes them in _backward_compat_schema before its platform schema. Read/validate through that native path; retain caller-facing diagnostics and write safeguards. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/automation/config.py#L78)

### A287

[src/ha_mcp/tools/tools_config_automations.py:124](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_config_automations.py#L124) — `condition`@5

**Derive.** Copies the three legacy and modern automation section spellings. Core's automation config already canonicalizes them in _backward_compat_schema before its platform schema. Read/validate through that native path; retain caller-facing diagnostics and write safeguards. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/automation/config.py#L78)

### A288

[src/ha_mcp/tools/tools_config_automations.py:126](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_config_automations.py#L126) — `action`@5

**Derive.** Copies the three legacy and modern automation section spellings. Core's automation config already canonicalizes them in _backward_compat_schema before its platform schema. Read/validate through that native path; retain caller-facing diagnostics and write safeguards. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/automation/config.py#L78)

### A289

[src/ha_mcp/tools/tools_dev.py:425](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_dev.py#L425) — `form`@32★

**Read.** Branches on the type of a flow step already returned by HA. No list of valid flow types is enforced here. Where running inside Core, the enum member can replace the literal; the caller still needs this branch. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A290

[src/ha_mcp/tools/tools_dev.py:543](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_dev.py#L543) — `addon`@40, `file`@49

**Keep.** HA-MCP installation classification and settings-source edit rules.

### A291

[src/ha_mcp/tools/tools_dev.py:685](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_dev.py#L685) — `create_entry`@38★

**Read.** Branches on the type of a flow step already returned by HA. No list of valid flow types is enforced here. Where running inside Core, the enum member can replace the literal; the caller still needs this branch. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A292

[src/ha_mcp/tools/tools_dev.py:959](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_dev.py#L959) — `addon`@35, `file`@44

**Keep.** HA-MCP installation classification and settings-source edit rules.

### A293

[src/ha_mcp/tools/tools_dev.py:1563](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_dev.py#L1563) — `addon`@22

**Keep.** HA-MCP installation classification and settings-source edit rules.

### A294

[src/ha_mcp/tools/tools_dev.py:1572](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_dev.py#L1572) — `file`@34

**Keep.** HA-MCP installation classification and settings-source edit rules.

### A295

[src/ha_mcp/tools/tools_dev.py:1665](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_dev.py#L1665) — `addon`@22

**Keep.** HA-MCP installation classification and settings-source edit rules.

### A296

[src/ha_mcp/tools/tools_dev.py:1975](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_dev.py#L1975) — `create_entry`@34★

**Read.** Branches on the type of a flow step already returned by HA. No list of valid flow types is enforced here. Where running inside Core, the enum member can replace the literal; the caller still needs this branch. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A297

[src/ha_mcp/tools/tools_hacs.py:54](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_hacs.py#L54) — `abort`@64

**Keep.** Maps HACS tool operations to accepted tool arguments. Abort and ignore are argument/action names.

### A298

[src/ha_mcp/tools/tools_hacs.py:57](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_hacs.py#L57) — `config`@10, `abort`@31

**Keep.** Maps HACS tool operations to accepted tool arguments. Abort and ignore are argument/action names.

### A299

[src/ha_mcp/tools/tools_hacs.py:283](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_hacs.py#L283) — `ignore`@17

**Keep.** Maps HACS tool operations to accepted tool arguments. Abort and ignore are argument/action names.

### A300

[src/ha_mcp/tools/tools_integrations.py:167](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_integrations.py#L167) — `form`@25

**Read.** Branches on the type of a flow step already returned by HA. No list of valid flow types is enforced here. Where running inside Core, the enum member can replace the literal; the caller still needs this branch. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A301

[src/ha_mcp/tools/tools_integrations.py:309](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_integrations.py#L309) — `reconfigure`@32

**Keep.** Names the manager, target, operation or translation namespace used by this tool. These are routes or caller choices; the whole list of Core flow results is a different contract. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A302

[src/ha_mcp/tools/tools_integrations.py:964](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_integrations.py#L964) — `form`@42★

**Read.** Branches on the type of a flow step already returned by HA. No list of valid flow types is enforced here. Where running inside Core, the enum member can replace the literal; the caller still needs this branch. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A303

[src/ha_mcp/tools/tools_labels.py:530](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_labels.py#L530) — `icon`@14

**Keep.** Maps the user-supplied edits this operation implements into registry changes; omitted arguments, clear semantics and per-field handling matter. This is not advertised as a complete registry schema. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/config/entity_registry.py#L180)

### A304

[src/ha_mcp/tools/tools_logs.py:164](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_logs.py#L164) — `system`@22★

**Keep.** Log source names and allowed combinations exposed by HA-MCP.

### A305

[src/ha_mcp/tools/tools_logs.py:341](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_logs.py#L341) — `system`@56★

**Keep.** Log source names and allowed combinations exposed by HA-MCP.

### A306

[src/ha_mcp/tools/tools_logs.py:384](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_logs.py#L384) — `system`@17

**Keep.** Log source names and allowed combinations exposed by HA-MCP.

### A307

[src/ha_mcp/tools/tools_registry.py:58](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_registry.py#L58) — `mqtt`@18

**Keep.** Recognizes Zigbee2MQTT identifiers published through MQTT. Core supplies identifiers; its MQTT flow-source enum cannot identify a Zigbee2MQTT naming convention.

### A308

[src/ha_mcp/tools/tools_registry.py:106](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_registry.py#L106) — `mqtt`@21

**Keep.** Recognizes Zigbee2MQTT identifiers published through MQTT. Core supplies identifiers; its MQTT flow-source enum cannot identify a Zigbee2MQTT naming convention.

### A309

[src/ha_mcp/tools/tools_service.py:467](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_service.py#L467) — `action`@10

**Keep.** Required keys and error handling for HA-MCP's action/operation wrapper.

### A310

[src/ha_mcp/tools/tools_service.py:487](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_service.py#L487) — `action`@6

**Keep.** Required keys and error handling for HA-MCP's action/operation wrapper.

### A311

[src/ha_mcp/tools/tools_service.py:519](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_service.py#L519) — `action`@35

**Keep.** Required keys and error handling for HA-MCP's action/operation wrapper.

### A312

[src/ha_mcp/tools/tools_system.py:1089](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_system.py#L1089) — `ignore`@52★

**Mixed.** Filtering ignored config entries repeats a native selection where Core's async_entries supports include_ignore. Use that when selecting inside the component. A tool explicitly listing ignored records still needs an ignore predicate or native equivalent; retain its intended selection. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/config_entries.py#L2353)

### A313

[src/ha_mcp/tools/tools_updates.py:270](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_updates.py#L270) — `hassio`@35

**Read.** Checks the platform on the actual update entity to choose Supervisor-specific enrichment or categorization. The component can use the hassio domain constant; the platform string is not an exhaustive list. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/hassio/update.py)

### A314

[src/ha_mcp/tools/tools_updates.py:625](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_updates.py#L625) — `hassio`@39

**Read.** Checks the platform on the actual update entity to choose Supervisor-specific enrichment or categorization. The component can use the hassio domain constant; the platform string is not an exhaustive list. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/hassio/update.py)

### A315

[src/ha_mcp/tools/tools_zones.py:728](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/tools_zones.py#L728) — `icon`@26

**Keep.** Maps the user-supplied edits this operation implements into registry changes; omitted arguments, clear semantics and per-field handling matter. This is not advertised as a complete registry schema. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/config/entity_registry.py#L180)

### A316

[src/ha_mcp/tools/update_categories.py:22](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/update_categories.py#L22) — `hassio`@20

**Adjacent.** The matched platform comparison routes a real registry result. Its fallback _HASSIO_TITLES separately copies Core/OS/Supervisor titles to determine update type; the component already reads the concrete HA update entity class. Prefer that native result and mark unavailable fallback detail explicitly. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/components/hassio/update.py)

### A317

[src/ha_mcp/tools/update_repairs.py:135](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/tools/update_repairs.py#L135) — `create_entry`@33★

**Read.** Branches on the type of a flow step already returned by HA. No list of valid flow types is enforced here. Where running inside Core, the enum member can replace the literal; the caller still needs this branch. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/data_entry_flow.py#L29)

### A318

[src/ha_mcp/transforms/component_helpers.py:66](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/transforms/component_helpers.py#L66) — `icon`@54

**Keep.** Tool schema transformation excludes common name/icon fields from integration-specific inputs. Those fields are handled separately.

### A319

[src/ha_mcp/utils/domain_handlers.py:67](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/utils/domain_handlers.py#L67) — `state`@30★

**Unused.** The matched state_attributes, quick_actions or parameters describe static domain metadata. The production consumers of get_domain_handler consult valid_actions; no production reader of these particular entries was found. Remove unused declarations before designing a Core lookup. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/helpers/service.py#L501)

### A320

[src/ha_mcp/utils/domain_handlers.py:125](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/utils/domain_handlers.py#L125) — `state`@30★

**Unused.** The matched state_attributes, quick_actions or parameters describe static domain metadata. The production consumers of get_domain_handler consult valid_actions; no production reader of these particular entries was found. Remove unused declarations before designing a Core lookup. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/helpers/service.py#L501)

### A321

[src/ha_mcp/utils/domain_handlers.py:147](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/utils/domain_handlers.py#L147) — `duration`@36

**Unused.** The matched state_attributes, quick_actions or parameters describe static domain metadata. The production consumers of get_domain_handler consult valid_actions; no production reader of these particular entries was found. Remove unused declarations before designing a Core lookup. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/helpers/service.py#L501)

### A322

[src/ha_mcp/utils/domain_handlers.py:157](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/utils/domain_handlers.py#L157) — `state`@30★

**Unused.** The matched state_attributes, quick_actions or parameters describe static domain metadata. The production consumers of get_domain_handler consult valid_actions; no production reader of these particular entries was found. Remove unused declarations before designing a Core lookup. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/helpers/service.py#L501)

### A323

[src/ha_mcp/utils/domain_handlers.py:165](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/utils/domain_handlers.py#L165) — `state`@30★

**Unused.** The matched state_attributes, quick_actions or parameters describe static domain metadata. The production consumers of get_domain_handler consult valid_actions; no production reader of these particular entries was found. Remove unused declarations before designing a Core lookup. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/helpers/service.py#L501)

### A324

[src/ha_mcp/utils/domain_handlers.py:170](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/utils/domain_handlers.py#L170) — `trigger`@73

**Mixed.** The table is consulted to reject actions in the bulk selector and device control. Derive native automation service availability from registered services and retain explicit shortcut names (on/off etc.) as HA-MCP aliases. Core does not own those shortcuts. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/helpers/service.py#L501)

### A325

[src/ha_mcp/utils/domain_handlers.py:172](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/utils/domain_handlers.py#L172) — `trigger`@48

**Unused.** The matched state_attributes, quick_actions or parameters describe static domain metadata. The production consumers of get_domain_handler consult valid_actions; no production reader of these particular entries was found. Remove unused declarations before designing a Core lookup. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/helpers/service.py#L501)

### A326

[src/ha_mcp/utils/domain_handlers.py:173](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/utils/domain_handlers.py#L173) — `state`@30

**Unused.** The matched state_attributes, quick_actions or parameters describe static domain metadata. The production consumers of get_domain_handler consult valid_actions; no production reader of these particular entries was found. Remove unused declarations before designing a Core lookup. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/helpers/service.py#L501)

### A327

[src/ha_mcp/utils/domain_handlers.py:182](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/utils/domain_handlers.py#L182) — `state`@30★, `unit_of_measurement`@39★

**Unused.** The matched state_attributes, quick_actions or parameters describe static domain metadata. The production consumers of get_domain_handler consult valid_actions; no production reader of these particular entries was found. Remove unused declarations before designing a Core lookup. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/helpers/service.py#L501)

### A328

[src/ha_mcp/utils/domain_handlers.py:190](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/utils/domain_handlers.py#L190) — `state`@30★, `device_class`@39★

**Unused.** The matched state_attributes, quick_actions or parameters describe static domain metadata. The production consumers of get_domain_handler consult valid_actions; no production reader of these particular entries was found. Remove unused declarations before designing a Core lookup. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/helpers/service.py#L501)

### A329

[src/ha_mcp/utils/domain_handlers.py:202](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/utils/domain_handlers.py#L202) — `state`@13

**Unused.** The matched state_attributes, quick_actions or parameters describe static domain metadata. The production consumers of get_domain_handler consult valid_actions; no production reader of these particular entries was found. Remove unused declarations before designing a Core lookup. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/helpers/service.py#L501)

### A330

[src/ha_mcp/utils/domain_handlers.py:241](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/utils/domain_handlers.py#L241) — `state`@30★

**Unused.** The matched state_attributes, quick_actions or parameters describe static domain metadata. The production consumers of get_domain_handler consult valid_actions; no production reader of these particular entries was found. Remove unused declarations before designing a Core lookup. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/helpers/service.py#L501)

### A331

[src/ha_mcp/utils/operation_manager.py:264](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/utils/operation_manager.py#L264) — `state`@23

**Read.** Checks whether the expected value refers to state itself or to an attribute in a live state record.

### A332

[src/ha_mcp/utils/python_sandbox.py:521](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/utils/python_sandbox.py#L521) — `config`@25

**Keep.** Sandbox variable-name restriction owned by HA-MCP.

### A333

[src/ha_mcp/visibility/model.py:51](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/visibility/model.py#L51) — `diagnostic`@34★, `config`@48★

**Keep.** Default list of entity categories hidden by HA-MCP. This is a visibility decision; a new Core category must not automatically become hidden. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/const.py#L1045)

### A334

[src/ha_mcp/visibility/resolver.py:30](https://github.com/homeassistant-ai/ha-mcp/blob/1e3d1e9c3507dbc18d05a8357cb2decf78f44afb/src/ha_mcp/visibility/resolver.py#L30) — `config`@38★, `diagnostic`@48★

**Derive.** The two KNOWN_ENTITY_CATEGORIES collections mirror the entire EntityCategory enum. Validate with Core or use the enum values served by the component; retain the independent default visibility policy. [Native source](https://github.com/home-assistant/core/blob/75c9cebdc3bfc891520c653592443fd8d13ca88c/homeassistant/const.py#L1045)

# Research: errors that blame a detected, current `ha_mcp_tools` component

Notes gathered while fixing #3393 and reviewing #3400 (2026-12-12/13). They back the
issue that links here, so the work does not have to be repeated. Everything marked
**live** was run through MCP on the fork's dev environment
(`.github/workflows/dev-ha-env.yml`, Docker, Home Assistant 2026.12.2); everything
marked **read** was only read in the source. Code references are to upstream master at
`438d05959` unless a commit of #3400 is named.

## 1. The three modes

| Mode | What it is | Status |
|---|---|---|
| 1. Embedded | The server ships inside the component and runs in Home Assistant's process. | Main install. |
| 2. External with the component | App, Docker or standalone server; the integration is installed. | Supported. |
| 3. External without the component | App, Docker or standalone server; no integration. | Routes frozen; features that need the component say to install it. `legacy_component_fallback` puts a mode 2 server with an outdated or failing component on these routes for users who choose the old behaviour. |

## 2. One path serves all three (read)

`src/ha_mcp/tools/component_api.py`:

- `get_component_caps` / `_probe_component_caps`: the handshake. Sends `ha_mcp_tools/info`
  over Home Assistant's WebSocket and caches a `ComponentCaps` (`schema_version`,
  `component_version`, `capabilities`, `limits`, `timezone`) per client.
- `component_supports`: "current" is decided here, by capabilities. The server requires
  `REQUIRED_CAPABILITIES`, every capability the component of its own release advertises
  (a unit test holds the two lists equal). A component missing one is
  `COMPONENT_OUTDATED`: "The installed ha_mcp_tools component does not offer X. Update it
  via the Marketplace and restart Home Assistant."
- `ask_component`: sends one command. `None` when no component serves it; a command not
  sent, refused or answered without a result goes to `component_failed`.
- `component_failed(what, reason, error)`: three branches.
  1. `error` is an error reply (dict): `raise_core_refusal`, Core's code and text,
     prefixed with the command name.
  2. `error` is an exception: `exception_to_structured_error`.
  3. only a reason ("lookup unavailable: …", "malformed", "answered without a result"):
     `COMPONENT_COMMAND_FAILED` with the default suggestions "Update the ha_mcp_tools
     component if it is older than this server" and "Report this issue with
     ha_report_issue if it persists".
  A command Core does not know (`unknown_command`) is routed to `component_outdated`.
  With `legacy_component_fallback` on, all of these take the no-component route instead.
- `_noting_restart`: on an external server, puts "If Home Assistant started less than 30
  seconds ago, try again: it may still be setting the component up." first in the
  suggestions of every error raised by `component_failed` and `component_outdated`.
- `component_unusable_warning(caps, without)`: the warning for a read that came without
  the component's part. `caps is None`: "No ha_mcp_tools component answered, so … Install
  it …". Otherwise: "The ha_mcp_tools component is outdated or failed its command, so …
  Update it …".
- `component_unanswered`: no component answers. An external server takes its
  no-component route; the embedded server raises (`refuse_in_embedded`).

Size of the surface on master (read, counted with grep):

- `component_failed(` is called in about 40 modules under `src/ha_mcp`.
- `component_unusable_warning(` has 27 call sites (search notes, logs, history,
  statistics, entities, traces, blueprints, validation middleware, app ingress).
- `COMPONENT_INSTALL_HINT` is used in 13 modules, mostly inside module-level strings.
- Hand-written install/update advice outside those helpers:
  `backup_registry_items.py`, `tools/scene_capture.py`, `tools/config_helpers/listing.py`,
  `tools/config_file_visibility.py`, `tools/dashboard_card_describe.py`,
  `tools/log_sources_logbook.py`, `tools/trace_lookup.py`,
  `tools/component_config_reads.py`, `tools/integration_entry_health.py`,
  `tools/automation_registry_details.py`, `tools/tools_filesystem.py`,
  `settings_ui/_handlers_oauth_callbacks.py`, `update_check.py`, `tools/util_helpers.py`.

## 3. There is no "Home Assistant reachable, component unreachable" network case (read)

A component command is an ordinary Home Assistant WebSocket command.
`ask_component` calls `client.send_websocket_message({"type": "ha_mcp_tools/…"})`, and the
handshake calls `get_websocket_client(url=client.base_url, token=client.token)`: the same
URL and token as every other tool call. There is no separate endpoint.

Two real exceptions:

- The window after a restart (section 6).
- In the app, some reads go straight to Supervisor (`http://supervisor/…`,
  `client/rest_client.py`), so they work while Core is down.

## 4. #3393: a current component is told to update (live)

Automation with a templated list target
(`target: {entity_id: ['{{ tracking }}', '{{ unreliable }}']}`). On master the
component's `automation_config` lookup raised `TypeError` (fixed by #3395).

| Server | `ha_config_get_automation` result |
|---|---|
| Embedded, master | `COMPONENT_COMMAND_FAILED`, suggestions: "Update the ha_mcp_tools component if it is older than this server", "Report this issue with ha_report_issue if it persists" |
| Standalone, #3400 `a2b1d5fb5` | same code; suggestions: the 30-second restart note, the update line, the report line |
| Embedded, #3400 `a2b1d5fb5` | same code; only "Report this issue with ha_report_issue if it persists" |

`hash_only=True`, the config id instead of the entity id, and
`ha_config_set_automation(force_replace=True)` failed the same way; the edit was not
saved. The component had passed the handshake in every case, so by the server's own test
it was current when it was told to update.

Home Assistant's own Related lookup failed on the same automation:
WebSocket `search/related` returned `unknown_error`, with
`TypeError: expected string or bytes-like object, got 'Template'` from
`homeassistant/components/search/__init__.py` (`_async_search_automation`). The root is
`_referenced_extract_ids` in `homeassistant/helpers/script.py`, which adds the items of a
list as they are, so a templated item stays a `Template`.

## 5. A route that never asks the component reports that it failed (live)

Embedded server, healthy component, #3400 `bcb48c9a9`:

| Call | Result |
|---|---|
| `ha_search(query="overview", search_types=["dashboard"], include_disabled=True)` | `partial: true`, warning and `partial_reason`: "The ha_mcp_tools component failed its command, so disabled registry entries were not searched. Report this issue with ha_report_issue if it persists." |
| same, without `include_disabled` | `partial: false`, no such warning |
| `ha_search(query="seed", search_types=["automation"], include_disabled=True)` | `partial: false`, no such warning |

On a server without #3400 the same warning read "… is outdated or failed its command …
Update it via the Marketplace and restart Home Assistant."

Cause (read): the component's `ha_mcp_tools/search` command has no dashboard surface, so
a dashboard-only search is sent whole to the non-component search
(`_dashboard_split_serviceable` in `tools/search/component.py`).
`tools/tools_search.py` and the helpers in `tools/search/notes.py` key on one flag,
`component_answered`. False means "never asked", "absent" or "failed" alike, and the
warning text picks "failed". #3400 `db5e2cc64` fixes this one case by requiring
`registry_eligible`; the flag is unchanged.

A sweep for other cases (live, embedded, healthy component, #3400 `bcb48c9a9`): 45
normal read calls, none returned a warning or error that blames the component.
Covered: `ha_get_entity` (list, one entity), `ha_get_state`, `ha_get_history` (states,
summary, statistics), `ha_get_logs` (error_log plain / level / structured /
integration, system plain / integration, fault_log, logbook default / 72 h / one
entity, logger), `ha_search` (plain, entity id, `include_disabled`, helper,
config_entry, dashboard, dashboard + automation + `include_disabled`, `registry_type`),
`ha_get_overview`, `ha_get_automation_traces`, `ha_manage_logs(describe=True)` (two
actions), `ha_manage_blueprints(list)`, `ha_get_integration`, `ha_get_device`,
`ha_list_services`, `ha_list_floors_areas`, `ha_get_zone`, `ha_manage_updates`,
`ha_get_system_health`, `ha_config_get_automation`, `ha_config_get_scene`,
`ha_config_get_label`, `ha_get_todo`.
Not covered: write tools, the Supervisor and journal log paths (HAOS only), the
context-id trace lookup, an external server.

## 6. The window after a restart (live)

Standalone server, #3400 `db5e2cc64`, Home Assistant 2026.12.2. `ha_restart`, then two
component-backed reads every few seconds. Times are seconds after the restart was
requested.

| Time | `ha_config_get_automation(hash_only=True)` | `ha_get_entity()` |
|---|---|---|
| 0 s | `CONNECTION_FAILED` "Failed to connect to Home Assistant WebSocket"; first suggestion is the 30-second note | |
| 3 s to 33 s | `COMPONENT_COMMAND_FAILED` (text below) | success, from Core's own list, with a warning (text below) |
| 36 s on | success, no warning | success, no warning |

Error during the window:

```
code: COMPONENT_COMMAND_FAILED
message: The ha_mcp_tools component handshake failed: ha_mcp_tools/info is not registered,
  although Home Assistant has the component's config entry. Update the ha_mcp_tools
  component via the Marketplace, or reload its HA-MCP Server entry, and restart Home
  Assistant.
suggestions:
  - If Home Assistant started less than 30 seconds ago, try again: it may still be
    setting the component up.
  - Update the ha_mcp_tools component if it is older than this server
  - Report this issue with ha_report_issue if it persists
```

Warning on the read that succeeded during the window:

```
The ha_mcp_tools component could not be asked (ha_mcp_tools/info is not registered,
although Home Assistant has the component's config entry. Update the ha_mcp_tools
component via the Marketplace, or reload its HA-MCP Server entry, and restart Home
Assistant.), so the listing comes without entity_info (names and areas).
```

What this shows:

- Nothing was wrong; Home Assistant was starting. Both texts tell the user to update,
  reload and restart. Restarting again would start the window over.
- The 30-second note reaches an error but not the warning on a read that degraded.
- The calls still failed 33 seconds after the restart was requested, so "30 seconds"
  is too short as a figure to give the user.
- During the window a read answered from the no-component route although the component
  is installed.

How it gets there (read, `_probe_component_caps` and `_after_failed_probe`): `info` is
answered with `unknown_command`; `_entry_set_up` finds an enabled config entry of the
component, so the probe records "installed and not answering" for
`_TRANSIENT_NEGATIVE_CACHE_TTL_S` (30 s) and `get_component_caps` raises through
`component_failed`. Strict readers (`ha_get_entity`) catch that as
`ComponentDiscoveryError` and use `component_unasked_warning`. If the WebSocket cannot be
connected, or the config-entry read itself fails, the probe records "not answered" and an
external server with no earlier handshake takes its no-component route; that branch was
not hit in the run above.

## 7. Component version in development builds (read)

- `scripts/dev_version.sh`: a development build is `<next release>.dev<commit count>`
  (for example `10.0.0.dev4016`), and "the component's pre-release (which reports the
  plain `<next release>`) satisfies a `MIN_COMPONENT_VERSION` floor raised for that
  release".
- `.github/workflows/publish-dev.yml` stamps
  `stamp_component_version.py --version "${VERSION%.dev*}" --pin "$VERSION"`: the
  component gets the number without the suffix, the server keeps it.
- `scripts/stamp_component_version.py` refuses a component version that is not `X.Y.Z`
  (`_PLAIN_VERSION`).
- `docs/agents/custom-component.md` (Version cycle): "Existing server clients parse the
  component version as integers, so only the server build version carries the dev
  suffix."
- The parser: `_version_tuple` in `tools/tools_filesystem.py`,
  `tuple(int(segment) for segment in version.split("."))`. A `.devN` segment raises
  `ValueError`, which the File & YAML tools gate reports as a malformed version.

So every development build's component reports the same plain number, and two
development builds cannot be told apart by it. A branch, E2E or dev-environment build
is not stamped at all and reports the last release's number for server and component
(the dev environment showed `9.5.0` while the dev channel was at `10.0.0.devN`).

To make the component report its server's exact version: a parser that accepts `.devN`
(and the `MIN_COMPONENT_VERSION` comparison with it), the stamp script's rule, the
`publish-dev.yml` step, and a check that Home Assistant accepts a `.devN` version in
`manifest.json` (not checked).

## 8. Docs as they stand (read)

- `docs/agents/custom-component.md` (Compatibility): "The `legacy_component_fallback`
  setting (off by default; the embedded server does not offer it and ignores it) is the
  one exception … It exists for a user who cannot update the component yet. It
  re-enables routes that already exist and is no reason to write, extend or repair
  one". It does not mention a user who chooses to keep the old behaviour.
- The no-component routes are called "frozen" (`docs/agents/native-core-contracts.md`).
- The setting is described in the agent docs and in the settings page's help text only;
  the README and the site do not mention it.

## 9. Findings checked and not reproduced (live, embedded, #3400 `a2b1d5fb5`)

Raised in review of #3400 as places where the embedded server could still say to
install or update the component. None reproduced through normal calls.

| Claim | What was run | Result |
|---|---|---|
| Backup diff warning (`backup_registry_items.py`) | Set aliases on an entity, took an edit backup, reordered the aliases, diffed the backup | Plain patch, no warning. Needs the entry to be deleted between two reads inside one diff call. |
| Helper describe note (`config_helpers/describe.py`) | `ha_config_list_helpers(describe=True)` for all twelve simple helper types | `source: core_schema` for all. Core sets them all up as `bootstrap.DEFAULT_INTEGRATIONS` outside recovery mode, and recovery mode sets up no config entries (`_get_domains`). |
| Logbook native fallback (`log_sources_logbook.py`) | `ha_get_logs(source="logbook", hours_back=72)` | 51 entries through the component. Needs an advertised command to answer `unknown_command`. |
| Blueprint store warning (`tools_blueprints.py`) | `ha_manage_blueprints(list)`, plus `domain="template"` and a misspelt domain | All three stores named, no warning; the misspelt domain is a validation error. `blueprint_domains` always returns a list. |
| Update listing fallback (`update_entities.py`) | `ha_manage_updates()` | Normal listing. Needs the bridge to refuse; #3400 `2a37732a1` makes that the tool's error on the embedded server. |

## 10. Design options

**A. Change the shared helpers.** Key them on "passed the handshake", not on the mode.
For a detected, current component: a handler that raised is that error; a malformed
reply is an internal error; "outdated" stays for a missing capability only; the warning
helper never says "failed" for a route that did not ask. Small; the handshake and its
caches keep running on the embedded server.

**B. One link per mode.** An interface between the tools and the component:
embedded calls the handlers in process (no handshake, no capability check, no
connection states); external with the component keeps the WebSocket link; external
without the component keeps the frozen routes. Removes the class of problem and would
let the embedded build leave out the no-component routes. Open questions, not looked
into: which thread and event loop the embedded server's calls run on and how an
in-process call reaches Home Assistant's loop; what skipping the WebSocket command's
admin check means under `SECURITY.md`; how the roughly 40 modules move to the interface.

Either way the rule is the same for modes 1 and 2, and mode 3 is untouched.

## 11. Reproducing

```bash
# an environment on a branch of your fork (docs/dev-ha-env.md)
gh workflow run dev-ha-env.yml -R <you>/ha-mcp -f track_ref=<branch> \
  -f platform=docker -f server=embedded|standalone -f public_key="…"

# one call
uv run python .github/dev-ha-env/mcpshim.py dev-ha-env-urls.txt call ha_search \
  '{"query": "overview", "search_types": ["dashboard"], "include_disabled": true}'
```

Restart window: on a standalone environment call `ha_restart(confirm=True)`, then call
`ha_config_get_automation(entity_id="automation.e2e_seed_automation", hash_only=True)`
and `ha_get_entity()` in turn every few seconds for two minutes and note each result's
error code, message, first suggestion and warnings.

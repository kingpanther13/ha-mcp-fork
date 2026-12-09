# Audit of handwritten Home Assistant field and value lists

I reviewed every result of the fork run. In HA-MCP's own code, 20 literal matches on 17 lines directly duplicate a native definition or rule. Another 26 matches on 18 lines mix native rules with behavior HA-MCP owns. These counts measure string occurrences. For example, three separate hits point to one Core config projection.

- [Every site explicitly named in the original #3308 report](issue-3308.md)
- [Current server findings](server.md) · [Current component findings](component.md) · [Vendored library findings](vendored.md)
- [Every match on the historical revision](historical.md) · [Successful fork run and raw JSONL artifacts](https://github.com/kingpanther13/ha-mcp-fork/actions/runs/48356975165)

## Where reading Core helps

| Area | What I found |
|---|---|
| Search | The handwritten base-field tuple feeds a validator that rejects the returned registry field `disabled_by`. Native result fields and search-owned keys such as `score` need different treatment. The opt-in enrichment list names derived output. Its component-free implementation separately rebuilds names with several registry reads. [Field list](server.md#a260) · [Fallback join](server.md#a262) |
| Assist pipelines | Core 2026.12.1 declares `acknowledge_media_id` in its pipeline write schema. Executing HA-MCP's existing field projection with that key and a name returned only the name. Core's own pipeline model also omits the field. The schema mismatch is verified. A successful native write or loss of a persisted setting is unproven. [HA-MCP finding](server.md#a279) · [Native schema](https://github.com/home-assistant/core/blob/2026.12.1/homeassistant/components/assist_pipeline/pipeline.py#L69-L84) · [Native model](https://github.com/home-assistant/core/blob/2026.12.1/homeassistant/components/assist_pipeline/models.py#L44-L61) |
| Overview | The component obtains `Config.as_dict()` and filters it again. Eight native keys fall outside its field list on this Core release, including `logging`, `radius`, `debug` and `recovery_mode`. Evaluate disclosure policy independently for settings such as paths. [Component finding](component.md#a383) |
| Device control | The matched line converts legacy color temperature. Its neighboring dispatch allowlist is the actionable finding. Executing the shipped light parameter helper with `brightness`, `hs_color` and `transition` forwarded only `brightness`. All three appear in Core's light service definition. The domain action table also rejects calls before native dispatch. Keep tool shortcuts and derive service support from HA. [Parameter routing](server.md#a219) · [Action validation](server.md#a324) |
| Entity visibility | Both the server and component restate the full `EntityCategory` enum. The same two strings in the default hidden-category setting are a separate policy choice. [Server copy](server.md#a334) · [Component copy](component.md#a395) · [Default to keep](server.md#a333) |
| Automation and script syntax | Multiple consumers copy Core's modern/legacy automation root keys or service-action aliases. Core normalizes the spelling and classifies script actions. The malformed-input, permission and data-loss safeguards have independent purposes. [Error localization](server.md#a156) · [Write validation](server.md#a286) · [Script guard](server.md#a257) · [Best-practice checks](server.md#a172) |
| Flow completion and installation type | Core's flow manager owns completion and exposes its open-step set. HA-MCP maintains a terminal-step pair. Four sites independently repeat Core's implementation of `is_hassio(hass)`. A caller comparing the type of an actual returned step to decide what to display is a different case. [Completion](server.md#a228) · [Installation type](server.md#a141) · [Example of a legitimate flow read](component.md#a360) |
| Registry, targets and scenes | Entity restore has a deliberately restricted write scope plus duplicated native field/enum spellings. Service discovery enumerates target dimensions that Core publishes. Scene search has a hand-built field reader as well as a deliberate ID-only summary. Preserve those policies when deriving the native portions. [Entity snapshot](server.md#a121) · [Restore safeguard](component.md#a355) · [Target dimensions](component.md#a394) · [Scene summary](component.md#a392) |
| Integration and update selection | Core supports filtering ignored config entries in its registry. Separate operations intentionally inspect or refuse a particular ignored entry. The component already reads the native Supervisor update class, but the server fallback also interprets titles using a copied table. [Registry selection](server.md#a269) · [Intentional refusal](server.md#a242) · [Update fallback](server.md#a316) |

## Verdicts

| Verdict | First-party literal matches | Meaning |
|---|---:|---|
| Derive | 20 | Core supplies the definition or behavior the code duplicates. |
| Mixed | 26 | Derive the native portion. Keep the operation-specific behavior or safeguard. |
| Adjacent | 7 | The literal points to an implementation with a separate native-contract problem. The explanation identifies it. |
| Unused | 13 | Static metadata with no production reader found for that field. Removing dead metadata is sufficient. |
| Read | 42 | The caller already reads an actual native or protocol response and needs the value to choose behavior. |
| Keep | 221 | Intentional policy, routing, output or operation scope that reading Core would not supply. |
| Unrelated | 5 | The word belongs to another vocabulary. All 119 vendored matches are also in this category. |
| **First-party total** | **334** | **279 source lines in 111 files.** |

## Reproduction and coverage

I scanned HA-MCP upstream commit `1e3d1e9c` with the vocabulary from pinned Core `2026.12.1`. The workflow ran on the audit branch of the fork. No Home Assistant instance was used. The light and pipeline examples above are isolated executions of the shipped Python helper bodies with example inputs. The other verdicts come from source and call-site inspection, not operational reproductions.

Issue #3308 gives the scan method, counts and examples. I could not locate its executable or its complete machine-readable output. The [reconstructed scanner](scan.py) covers both production roots including their vendored dependencies. It reads Core's enum and selector declarations, reports strings in comparisons and list/set/tuple expressions, and records which hits match the narrower rule. It reports a literal once by file, line and column. Python treats type-argument tuples, including multi-value `Literal[...]`, as tuple nodes too. No production code or permanent CI gate was changed.

| Revision and scope | Broad literal matches | Broad source lines | Narrow literal matches | Narrow source lines |
|---|---:|---:|---:|---:|
| Current, first party | 334 | 279 | 82 | 54 |
| Current, including vendored code | 453 | 395 | 95 | 67 |
| Original revision, first party | 360 | 298 | 115 | 76 |
| Original revision, including vendored code | 477 | 412 | 128 | 89 |

The original issue reported 263 broad hits and 71 narrower hits. The historical rerun does **not** reproduce those aggregate numbers. All source locations explicitly named in #3308 were recovered and reviewed, including the dashboard route list removed by #3297 and the reload-state list removed by #3316. The five Core vocabulary sources were compared across the two HA-MCP revisions' pinned Core releases. Four files were identical and the fifth had an identical relevant `EntityCategory` declaration. The historical results cover the reconstruction's entire output; the identity of every unpublished original hit cannot be verified.

The narrow check retained only 6 of the 20 direct-copy literal matches. It missed the overview field list and the Assist pipeline mirror. An audit restricted to narrow matches would therefore miss real copies, while a blanket ban on every match would flag policy, normal wire-value reads and vendored code.

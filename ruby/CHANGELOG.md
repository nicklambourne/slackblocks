# Changelog

## [Unreleased]

- Add native rich-text color, file and canvas message references, with exact timestamp strings, seven style flags and context-aware file validation. Existing file blocks, APIs and runtime floors remain unchanged (spec 1.10.0).

- Add native rich-text dates with whole-second timestamps, Slack token templates, timezone/URL/fallback fields and eight style flags. Preserve existing APIs and runtime floors (spec 1.9.0).

- Add native emoji styling with underline and explicit-false preservation. Existing constructors, positional arguments and runtime floors remain unchanged. Shared contract 1.8.0.

- Add native auth-provider blocks for modals and App Home, including explicit connection state, plain-text fields, overflow interactions and stable fallback blocks.

- Add optional rich-text channel tab links through native APIs. Existing channel mentions and positional arguments remain compatible.

- Serialize native null slots in table `column_settings` as empty default-setting objects (`{}`), preserving column positions, nullable native readers and explicit wrapping/alignment values. Slack rejects literal null slots during message delivery. Supported checked parsers accept legacy nulls and emit canonical objects; native equality may differ after decoding, while wire round trips remain stable. Runtime floors and package versions are unchanged.

- Accept Markdown blocks in modals and App Home, ordinary tables in modals, and alerts in App Home (shared contract 1.7.0). Preserve nested surface validation and the 200-character alert bound; enforce the documented 12,000-code-point Markdown total per view. Runtime floors and package version are unchanged.

## [4.0.0] — 2026-11-14

- Coordinate the ten-language 4.0.0 release with shared contract 1.6.0. Supported runtime floors are unchanged. See the 4.0.0 migration guide for Go imports, sparse-setting types and stricter validation.

- Require non-empty numeric display labels in both plain and data tables, matching the isolated Slack validation probe.

- Preserve skipped columns in sparse table column settings through native APIs and supported parsers. Null entries count toward the existing 20-column-settings limit.

- Add numeric plain-table cells and enforce Slack’s documented 10,000-character per-table and message-wide limits (spec 1.6.0). Count displayed cell text as Unicode code points, including composed blocks and attachments; ragged rows and partial column settings remain valid. Previously accepted over-limit tables now fail validation. Supported runtime floors are unchanged.

## [3.2.0] — 2026-10-31

- Add native layout blocks, rows and items with typed widths/alignment, closed child and fallback roles, checked nesting and receiving-surface validation (spec 1.5.0).
- Preserve confirmed top-level message/view block counting, supported runtime minimums, legacy container-only behavior, and existing chart/text limits. No unconfirmed recursive block budget is imposed.
- Add a runnable ten-language layout recipe and rendered preview; preserve outgoing 3.1.0 documentation.

## [3.1.0] — 2026-10-28

- Coordinate this release with the new Haskell implementation and ten-language documentation. Existing runtime support remains unchanged.

## [3.0.0] — 2026-10-24

- Add native button `agent_prompt` and `agent_prompt_display` fields, Unicode prompt-length validation and the display/prompt dependency (spec 1.4.0). Document interaction acknowledgement regardless of Slackbot AI availability. Existing button calls remain compatible.

- Release the coordinated 3.0.0 API across all nine implementations; supported language/runtime minimums remain unchanged.
- Breaking: number-input bounds are strings in stored values and getters; numeric construction conveniences remain. See the migration guide before upgrading.
- Freeze the 2.8.0 documentation and fix shared language/version selector artwork and arrows across documentation versions.

- SB-006: reject messages with more than two data visualization blocks after composition, including attachment charts. The rule does not impose a two-chart limit on views.

- SB-003: reject explicitly supplied `focus_on_load` on external multi-selects, including false. Omit this deprecated parameter; other selectors retain focus support.
- Reject negative external-query thresholds, empty supplied static options/groups and malformed date/time strings, matching the retained Slack structural probes. Date shape checks do not add a calendar-validity guarantee; empty image alt text remains accepted (SB-013).

- Reject a plain-text input whose supplied `min_length` exceeds `max_length` (`out-of-range`); equal, zero-minimum and omitted bounds remain supported (SB-013).

- Correct number-input bounds to string wire values, retain native numeric convenience arguments, and reject nonfinite/inverted bounds (SB-001, spec 1.3.0). Bound getters now return strings; reflection/signature consumers must migrate.

- Clarify that `submit_disabled`, including explicit false, is configuration-modal-only; ordinary modal examples omit it (SB-015).

## [2.8.0] — 2026-10-18

- Coordinate the first Elixir implementation release; existing language support remains unchanged.

## [2.7.0] — 2026-10-11

- Add the PHP implementation to the coordinated release and documentation.

## [2.6.0] — 2026-10-09

- Keep application metadata outside message-wide Block Kit text totals.

- Release alongside the new native Rust implementation; supported language versions are unchanged.

## [2.5.0] — 2026-09-28

- Initial Ruby implementation of the shared Block Kit model.

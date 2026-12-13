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
- Breaking: change `tableBlockColumnSettings` entries to `Maybe ColumnSettings`: wrap existing settings in `Just` and use `Nothing` to skip a column.

- Add numeric plain-table cells and enforce Slack’s documented 10,000-character per-table and message-wide limits (spec 1.6.0). Count displayed cell text as Unicode code points, including composed blocks and attachments; ragged rows and partial column settings remain valid. Previously accepted over-limit tables now fail validation. Supported runtime floors are unchanged.

## [3.2.0] — 2026-10-31

- Add native layout blocks, rows and items with typed widths/alignment, closed child and fallback roles, checked nesting and receiving-surface validation (spec 1.5.0).
- Preserve confirmed top-level message/view block counting, supported runtime minimums, legacy container-only behavior, and existing chart/text limits. No unconfirmed recursive block budget is imposed.
- Add a runnable ten-language layout recipe and rendered preview; preserve outgoing 3.1.0 documentation.

## [3.1.0] — 2026-10-28

- Add the complete shared Block Kit contract with checked immutable values, native field records, closed roles and Aeson encoding.
- Include strict JSON ingress, exact decimal bounds, composition/editing helpers and separate tested HTTP consumers. Reject unrepresentable numeric encodings and range-check bounded integers before exponent expansion.
- Support GHC 9.6.7 through the tested 9.14 series, independent locked/lower/latest dependency graphs, compiled public API checks, source archives and native Haddock documentation.
- Join the ten-language coordinated release with verified source/documentation artifacts and fresh Hackage consumers.

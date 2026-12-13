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

- Validate ordered plain-text bounds, nonnegative external-query thresholds, nonempty supplied static lists, ASCII date shape and 24-hour times through native constructors, changes and JSON ingress/egress (SB-013). Preserve omitted fields, zero thresholds, empty image alt text and application-owned calendar rules.

- Enforce the aggregate two-chart message limit across native message blocks, attachments and container children; leave views and opaque metadata unaffected (SB-006).

- Reject explicit `focus_on_load` on external multi-selects, including false (SB-003). The compatibility option remains available; omit it or use nil. Other selectors retain focus support.

- Correct number-input bounds to preserved decimal strings, retaining numeric constructor/change conveniences and exact ordering (SB-001, spec 1.3.0). Stored fields now contain strings.

- Clarify that `submit_disabled`, including explicit false, is configuration-modal-only; ordinary modal examples omit it (SB-015).

## [2.8.0] — 2026-10-18

- Add all 89 modeled Block Kit values, 360 fields, shared validation and checked JSON ingress/egress as native immutable Elixir structs.
- Add tagged and raising constructors/changes, Jason encoding, components, colors, workflows and Block Kit Builder URLs.
- Support Elixir 1.16.3+ and compatible Erlang/OTP 26.2+ runtime pairs on 64-bit systems, including a tested Rebar3 consumer and standalone OTP release.
- Provide executable community-client, direct Req and webhook sending examples, plus an interaction-response payload example.
- Include native documentation, conformance, independent API auditing, property tests and standalone Hex artifact checks.
- Keep publication disabled pending completion of the train, account setup and maintainer approval.

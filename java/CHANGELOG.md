# Changelog

All notable changes to the Java package are documented here. Java versions move
in lockstep with the Python, TypeScript, and Go packages.

## [Unreleased]

- Add rich-text citations and five typed sources.

- Support underline, highlight, client highlight and unlink on rich text and links.

- Add task icons and optional title hiding.

- Control search in single static menus.

- Support optional disabled controls and plain-text reasons on 26 element types. A reason requires an explicitly disabled control and allows up to 150 characters.

- Limit App Home to six data visualization blocks, including charts in layouts. A seventh chart now fails validation. Messages retain their separate two-chart limit.

## [4.0.2] — 2026-12-13

All ten packages use shared contract 1.10.0. Existing constructors and minimum runtime versions remain supported.

- Style inline emoji with seven optional flags, including underline. Explicit `false` survives serialization. Emoji reject `code` even when set to false.
- Format rich-text dates with whole Unix seconds, Slack format tokens, an optional timezone, URL, fallback and eight style flags.
- Add inline colors, files and canvas message references to rich-text sections and quotes. Copy the original Slack timestamp string for canvas references. Only a file's display text counts toward table text limits.
- In App Home, omit `style.unlink` on emoji, colors, files and canvas references. Slack can return an error even after storing the view.
- Link a channel mention to a specific tab and add authentication provider blocks with explicit connection state and fallback content to modals and App Home.
- Use Markdown in modals and App Home, tables in modals and alerts in App Home. Validation applies the 12,000-character Markdown total per view and the 200-character alert limit.
- Serialize skipped `column_settings` slots as `{}` so Slack accepts sparse tables. Native nullable inputs still work. Update snapshots that expect literal `null`. Checked parsers accept either form and write default objects.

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

- Reject header dividers at the accordion helper boundary with a clear field path.
- SB-006: reject messages with more than two data visualization blocks after composition, including attachment charts. The rule does not impose a two-chart limit on views.

- SB-003: reject explicitly supplied `focus_on_load` on external multi-selects, including false. Omit this deprecated parameter; other selectors retain focus support.
- Reject negative external-query thresholds, empty supplied static options/groups and malformed date/time strings, matching the retained Slack structural probes. Date shape checks do not add a calendar-validity guarantee; empty image alt text remains accepted (SB-013).

- Reject a plain-text input whose supplied `min_length` exceeds `max_length` (`out-of-range`); equal, zero-minimum and omitted bounds remain supported (SB-013).

- Correct number-input bounds to string wire values, retain native numeric convenience arguments, and reject nonfinite/inverted bounds (SB-001, spec 1.3.0). Bound getters now return strings; reflection/signature consumers must migrate.

- Clarify that `submit_disabled`, including explicit false, is configuration-modal-only; ordinary modal examples omit it (SB-015).
- Enforce the existing 150-character placeholder limit for external, user, channel and conversation selectors, including multi-select variants; Unicode code points are counted.

## [2.8.0] — 2026-10-18

- Coordinate the first Elixir implementation release; existing language support remains unchanged.

## [2.7.0] — 2026-10-11

- Add the PHP implementation to the coordinated release and documentation.

## [2.6.0] — 2026-10-09

- Keep application metadata outside message-wide Block Kit text totals.

- Release alongside the new native Rust implementation; supported language versions are unchanged.
- Update the Slack Java SDK to 1.52.0.

## [2.5.0] — 2026-09-28

### Changed

- Validation now rejects plain-text, email, URL, number, date picker, time picker, and
  rich text input placeholders over 150 characters (only the plain-text input was
  checked before), and dispatch-action configurations whose `trigger_actions_on` list
  is empty or has more than two triggers.
- A raw `dispatch_action_config` set through `wireField` without
  `trigger_actions_on` is now rejected as missing-required, matching Slack's
  `blocks.validate`.
- `VideoBlock` `alt_text` now accepts up to 2000 characters, including an empty
  string, matching Slack's validator (previously 1 to 200 characters).
- `DataTableBlock` now rejects `column_settings` supplied through `wireField` or
  raw JSON with `INVALID_USAGE`; Slack supports `column_settings` only on the
  plain `table` block.
- Validation follows Slack's `blocks.validate` more closely (spec 1.2.0):
  - New limits: rich text list `indent` 0-8, `offset` 0 or more, and list, quote,
    and preformatted `border` 0-1; image block `title` 2000 characters; image
    element `image_url` 3000 and `alt_text` 2000; video `thumbnail_url` and
    `video_url` 3000, `title_url` and `provider_icon_url` 2000; view
    `external_id` 255; plain-text input `min_length` 0-3000 and `max_length` 1
    or more; rich text input `min_lines` and `max_lines` 1-100; multi-select
    `max_selected_items` 1 or more; data table `row_header_column_index` 0 or
    more; table `column_settings` at most 20; container `child_blocks` at least
    one; plan `tasks` at most 50 with unique `task_id`s.
  - Message payloads, webhook messages, and message responses reject more than
    12,000 characters of markdown block text or 20,000 characters of data table
    cell text across the whole message.
  - Newly required: `SlackIcon` `name`, `PlanBlock` `tasks`, `TaskCardBlock`
    `status` (including plan tasks), `NumberInputElement` `isDecimalAllowed`,
    `Attachment` `blocks`, and `WorkflowButtonElement` `actionId`.
    `IconButtonElement` `icon` and `FileBlock` `source` are required too but keep
    their `trash` and `remote` defaults. Getters keep their 2.x return types.
  - A task card placed as a block, rather than as a plan task, cannot be
    `pending`.
  - Slack file IDs must match `^F[A-Z0-9]{8,}$`, and conversation filter
    `include` must be non-empty and contain only `im`, `mpim`, `private`, and
    `public`.
  - A table's `column_settings` no longer has to have one entry per column.
- `input` blocks are now accepted in messages, and `data_visualization` blocks
  in App Home.
- `ImageBlock` accepts a Slack-hosted image through `slackFile(SlackFile)`, read
  back with `getSlackFile()`; exactly one of `imageUrl` and `slackFile` is
  required. `getImageUrl()` keeps its `String` return type and throws
  `IllegalStateException` when the block uses a Slack file.
- `RichTextInputElement.initialValue` now takes a `RichTextBlock` (and
  `getInitialValue()` returns one), since Slack rejects a bare rich text
  element there. This is a source-incompatible change for callers that passed a
  `RichTextText`.
- `actionId` is now optional on buttons, checkboxes, date, datetime and time
  pickers, email, URL, number, plain-text and file inputs, overflow menus, radio
  buttons, and every select and multi-select, and nothing is sent when it is
  omitted; rich text inputs and workflow buttons still require it. Their
  `getActionId()` keeps its `String` return type and throws
  `IllegalStateException` when no action identifier is set.
- Validation now accepts an empty markdown block, a modal or home tab with no
  blocks, a `url` source URL of any length, and `table` rows with different
  numbers of cells (`DataTableBlock` rows must still match).

## [2.4.0] — 2026-09-17

This coordinated release introduces the C# package, published to NuGet as
`Slackblocks`, and moves all five packages onto one shared release number. The
Java public API and wire format are unchanged.

### Changed

- Update the Gson runtime dependency to 2.14.0 and JSpecify to 1.0.1. Both
  still target Java 8 bytecode, so the Java 17 minimum is unchanged.
- Maven Central releases publish automatically once Central validates the
  bundle.
- Coordinated release validation now requires the Python, TypeScript, Java, and
  C# package manifests and all five language changelogs to agree before any
  tags are created.
- The C# package is generated from the same `java/generator/model.json` as the
  Java builders, so field documentation and limits stay consistent across both.

## [2.3.0] — 2026-09-16

The first public Java release of slackblocks, versioned in step with the Python,
TypeScript, and Go packages. The package supports Java 17 and newer.

### Added

- Immutable values with concrete fluent builders for Slack Block Kit
  composition objects, elements, blocks, messages, attachments, responses,
  modals, and App Home payloads.
- Typed builder methods: text fields accept a string or a `PlainText`/`Text`
  object, nested fields accept their Slack type, and closed value sets use enums
  such as `ButtonStyle`, `AlertLevel`, `ContainerWidth`, and `TaskStatus`.
- Rich text style methods (`bold`, `italic`, `strike`, `code`, and mention
  highlighting) and a reusable `RichTextStyle`.
- Validation at `build()` for required fields, string and collection limits,
  mutually exclusive fields, supported block surfaces, and modal submission
  rules. `ValidationException` reports a stable category and a path rooted at
  the Java type being built.
- Direct Slack Java SDK interoperability: blocks implement `LayoutBlock`,
  elements extend `BlockElement`, and text objects extend `TextObject`.
- Higher-level `Accordion` and `Paginator` components that expand into ordinary
  Slack blocks.
- A `wireField` escape hatch for Slack fields that do not have a named method
  yet, restricted to JSON-compatible values.
- Shared valid and invalid conformance coverage, built through the named
  builder methods, against the same JSON fixtures as the Python, TypeScript,
  and Go implementations.
- Language-specific guides and a generated API reference that documents limits,
  required fields, and exceptions; every Java documentation snippet is compiled
  and checked in CI.
- Java 17, 21, 25, and latest-JDK CI with google-java-format, Error Prone, and
  NullAway, reproducible source generation, signed Maven Central publishing,
  and coordinated release automation.

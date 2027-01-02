# Changelog

All notable changes to the Go module are documented here. Go releases use the
same version number as the Python, TypeScript, and Java packages.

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
- Update the optional Go 1.26 SDK integration profile to slack-go v0.36.0. Keep the Go 1.22 / SDK v0.17.3 default and Go 1.25 / SDK v0.23.1 profile unchanged. The SDK changes RTM group-rename fields, Events API challenge/call-rejected shapes and decoding into reused values; review the compatibility guide before selecting it. Existing SDK security regressions remain enforced.

## [4.0.0] — 2026-11-14

- Breaking: move the module and all imports from `github.com/nicklambourne/slackblocks/go/v3` to `github.com/nicklambourne/slackblocks/go/v4`. Run `go get github.com/nicklambourne/slackblocks/go/v4@v4.0.0`, update imports, then `go mod tidy` and your tests.

- Coordinate the ten-language 4.0.0 release with shared contract 1.6.0. Supported runtime floors are unchanged. See the 4.0.0 migration guide for Go imports, sparse-setting types and stricter validation.

- Require non-empty numeric display labels in both plain and data tables, matching the isolated Slack validation probe.

- Preserve skipped columns in sparse table column settings through native APIs and supported parsers. Null entries count toward the existing 20-column-settings limit.

- Add numeric plain-table cells and enforce Slack’s documented 10,000-character per-table and message-wide limits (spec 1.6.0). Count displayed cell text as Unicode code points, including composed blocks and attachments; ragged rows and partial column settings remain valid. Previously accepted over-limit tables now fail validation. Supported runtime floors are unchanged.

- Add a separately tested slack-go v0.35.0 integration profile for Go 1.26+, retaining the v0.30.1 file-URL token-disclosure fix and adding the v0.35.0 body-only interaction parser fix. Preserve the Go 1.22 / SDK v0.17.3 default and Go 1.25 / SDK v0.23.1 profile; applications must explicitly select the newer SDK to receive its fixes.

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
- Move the module and imports to `github.com/nicklambourne/slackblocks/go/v3`. Go 1.22 remains supported; the optional slack-go v0.23.1 profile requires Go 1.25.
- Freeze the 2.8.0 documentation and fix shared language/version selector artwork and arrows across documentation versions.

- Expose the existing rich-text link unsafe field on its concrete native builder.
- SB-006: reject messages with more than two data visualization blocks after composition, including attachment charts. The rule does not impose a two-chart limit on views.

- SB-003: reject explicitly supplied `focus_on_load` on external multi-selects, including false. Omit this deprecated parameter; other selectors retain focus support.
- Add `RawNumberBuilder.ValueNumber(json.Number)` for exact numeric wire values without float64 rounding; retain `Value(float64)` and document builder ownership, omission and cross-language API differences (SB-021).

- Reject negative external-query thresholds, empty supplied static options/groups and malformed date/time strings, matching the retained Slack structural probes. Date shape checks do not add a calendar-validity guarantee; empty image alt text remains accepted (SB-013).

- Reject a plain-text input whose supplied `min_length` exceeds `max_length` (`out-of-range`); equal, zero-minimum and omitted bounds remain supported (SB-013).

- Correct number-input bounds to string wire values, retain native numeric convenience arguments, and reject nonfinite/inverted bounds (SB-001, spec 1.3.0). Bound getters now return strings; reflection/signature consumers must migrate.

- Clarify that `submit_disabled`, including explicit false, is configuration-modal-only; ordinary modal examples omit it (SB-015).
- Enforce the existing 150-character placeholder limit for external, user, channel and conversation selectors, including multi-select variants; Unicode code points are counted.

- Document native response URL visibility, replacement and delete-only payloads with executable examples.

- Reject supplied empty or unknown button/confirmation styles, column alignments,
  rich-text list styles and response visibility values with `TypeMismatch`.
  Omitting optional setters retains existing omissions and defaults.

- Return `TypeMismatch` with the nested field path for typed nil builders instead
  of panicking during parent `Build` or JSON marshaling. Optional fields are
  omitted by leaving their setters uncalled, not by supplying nil.

## [2.8.0] — 2026-10-18

- Coordinate the first Elixir implementation release; existing language support remains unchanged.

## [2.7.0] — 2026-10-11

- Add the PHP implementation to the coordinated release and documentation.

## [2.6.0] — 2026-10-09

- Keep application metadata outside message-wide Block Kit text totals.

- Release alongside the new native Rust implementation; supported language versions are unchanged.

## [2.5.0] — 2026-09-28

### Changed

- Validation now rejects email, URL, number, date picker, time picker, and rich text
  input placeholders over 150 characters, and dispatch-action configurations whose
  `trigger_actions_on` list is empty or has more than two triggers. Plain-text input
  placeholders were already limited to 150 characters.
- A dispatch-action configuration without `trigger_actions_on` is now rejected with
  `MissingRequired`, matching Slack's `blocks.validate`.
- Video block `alt_text` now accepts up to 2000 characters, including an empty
  string, matching Slack's validator (previously 1 to 200 characters).
- `Validate` now rejects `column_settings` on a `data_table` block with
  `InvalidUsage`; Slack supports `column_settings` only on the plain `table`
  block.
- Validation now follows Slack's `blocks.validate` more closely. Newly rejected:
  - Rich text list `indent` outside 0-8, negative `offset`, and list, quote, and
    preformatted `border` outside 0-1; image block `title` over 2000 characters;
    video `thumbnail_url` or `video_url` over 3000 and `title_url` or
    `provider_icon_url` over 2000 characters; view `external_id` over 255
    characters; plain-text input `min_length` outside 0-3000 or `max_length`
    below 1; rich text input `min_lines` or `max_lines` outside 1-100;
    multi-select `max_selected_items` below 1; negative data table
    `row_header_column_index`; more than 20 table `column_settings`; containers
    with no child blocks; and plans with more than 50 tasks or duplicate
    `task_id`s.
  - Conversation filters with an empty `include` list or a type other than
    `im`, `mpim`, `private`, or `public`, including filters on raw
    conversation selects passed to `Validate`.
  - Slack file IDs that do not match `^F[A-Z0-9]{8,}$`, in `NewSlackFile` and in
    image `slack_file` objects passed to `Validate`.
  - Messages, message responses, and webhook messages whose markdown blocks
    total more than 12,000 characters or whose data table cells total more
    than 20,000 characters.
  - A standalone task card with `pending` status (`TypeMismatch`). Plan tasks
    can still be `pending`.
  - Missing required fields (`MissingRequired`), checked at `Build`: a Slack
    icon's `Name`, a plan's `Tasks`, a task card's `Status` (also for plan
    tasks), a number input's `IsDecimalAllowed`, an attachment's `Blocks`, and
    a workflow button's `ActionID`. Icon buttons and file blocks still default
    `icon` and `source`.
- Newly accepted: `input` blocks in messages, `data_visualization` blocks in
  App Home, and tables with fewer or more `column_settings` than columns (up
  to 20).
- `ActionID` is now optional on every interactive element except rich text
  inputs and workflow buttons; when it is not set, no `action_id` is sent. The
  255-character limit still applies when it is set.
- Also newly accepted: task card source URLs of any length (including empty),
  empty markdown block text, modals and App Home tabs with no blocks, and
  `table` rows with different numbers of cells (`data_table` rows must still
  match).
- `ImageBlockBuilder` gains `SlackFile`; an image block needs exactly one of
  `ImageURL` or `SlackFile`.
- `RichTextInputBuilder.InitialValue` now takes a `*RichTextBlockBuilder`
  instead of a `*RichTextBuilder`, since Slack requires a `rich_text` block.

## [2.4.0] — 2026-09-17

This coordinated release introduces the C# package, published to NuGet as
`Slackblocks`, and moves all five packages onto one shared release number. The
Go public API and wire format are unchanged.

### Changed

- Coordinated release validation now requires the Python, TypeScript, Java, and
  C# package manifests and all five language changelogs to agree before any
  tags are created.
- Project documentation now includes the C# implementation alongside the
  existing Python, TypeScript, Go, and Java variants.

## [2.3.0] — 2026-09-16

This coordinated release introduces the Java package and replaces the `any`
parameters on Go builder methods with typed parameters. The wire format is
unchanged.

### Changed (breaking for Go callers)

- Builder methods take typed parameters instead of `any`. Nested fields accept
  role interfaces (`Block`, `Element`, `InputElement`, `ContextElement`,
  `ContextActionsElement`, `TableCell`, `DataTableCell`, `Chart`,
  `RichTextBlockElement`, `RichTextSectionElement`, and `TextObject`) or a
  concrete builder such as `*ConfirmationBuilder`. Only slackblocks builders
  implement the interfaces, so a value of the wrong kind no longer compiles.
- Text fields take a `string`. Pass a text object with the new companion
  method, such as `TitleObject` or `FieldObjects`.
- Enumerated fields take named string types with constants, such as
  `ButtonStyle` and `ButtonStylePrimary`. Untyped string constants still
  compile.
- Rich text styles take `RichTextStyle`, table rows take typed slices such as
  `[]TableCell`, numeric chart and cell values take `float64`, and message
  metadata takes `Object`.
- `NewAccordion().Sections` takes `*AccordionSectionBuilder` values and
  `NewPaginator().Blocks` takes `Block` values.
- Raw `Object` values and maps are no longer accepted by typed fields; use
  `Set(field, value)` for wire-format values.
- Builder documentation now states each field's Slack limit, whether it is
  required, and links to Slack's reference, and a test runs every Go snippet
  in the Using Blocks guide.

### Changed

- Coordinated release validation now requires the Python, TypeScript, and Java
  package manifests and all four language changelogs to agree before any tags
  are created.
- Project documentation now includes the Java implementation alongside the
  existing Python, TypeScript, and Go variants.

## [2.2.0] — 2026-09-02

The first public Go release of slackblocks, versioned in step with the Python
and TypeScript packages. The module supports Go 1.22 and newer.

### Added

- Fluent concrete builders for Slack Block Kit composition objects, elements,
  blocks, messages, attachments, responses, modals, and App Home payloads.
- Typed validation errors and complete payload validation for required fields,
  length and collection limits, supported block surfaces, and modal submission
  rules.
- Direct `slack-go/slack` interoperability: top-level block builders implement
  `slack.Block` and can be passed directly to `slack.MsgOptionBlocks`.
- Shared conformance coverage against the same valid and invalid JSON fixtures
  used by the Python and TypeScript implementations.
- Higher-level `Accordion` and `Paginator` components that expand into ordinary
  Slack blocks.
- Dedicated documentation, examples, generated-builder verification, and a CI
  matrix covering Go 1.22 and the latest stable Go release.

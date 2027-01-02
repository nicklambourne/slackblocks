# Changelog

All notable changes to `slackblocks` are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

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
- Reject non-finite numeric cells while preserving arbitrary-size Python integers.

- Add numeric plain-table cells and enforce Slack’s documented 10,000-character per-table and message-wide limits (spec 1.6.0). Count displayed cell text as Unicode code points, including composed blocks and attachments; ragged rows and partial column settings remain valid. Previously accepted over-limit tables now fail validation. Supported runtime floors are unchanged.

## [3.2.0] — 2026-10-31

- Add native layout blocks, rows and items with typed widths/alignment, closed child and fallback roles, checked nesting and receiving-surface validation (spec 1.5.0).
- Preserve confirmed top-level message/view block counting, supported runtime minimums, legacy container-only behavior, and existing chart/text limits. No unconfirmed recursive block budget is imposed.
- Add a runnable ten-language layout recipe and rendered preview; preserve outgoing 3.1.0 documentation.
- Preserve real nested layout/container/fallback locations in surface-validation errors. `Block.from_dict` recognizes layout and raises the documented `NotImplementedError` for unsupported nested parsing.

## [3.1.0] — 2026-10-28

- Coordinate this release with the new Haskell implementation and ten-language documentation. Existing runtime support remains unchanged.

## [3.0.0] — 2026-10-24

- Add native button `agent_prompt` and `agent_prompt_display` fields, Unicode prompt-length validation and the display/prompt dependency (spec 1.4.0). Document interaction acknowledgement regardless of Slackbot AI availability. Existing button calls remain compatible.

- Release the coordinated 3.0.0 API across all nine implementations; supported language/runtime minimums remain unchanged.
- Breaking: number-input bounds are strings in stored values and getters; numeric construction conveniences remain. See the migration guide before upgrading.
- Freeze the 2.8.0 documentation and fix shared language/version selector artwork and arrows across documentation versions.

- Validate typed parser discriminators and consistently coerce named/wire button styles; document the supported parse subset.

- Add native confirmation style, workflow confirmation, emoji skin tone and message metadata fields.

- Preserve accepted legacy `Attachment.fields` values as JSON objects, including
  `short=False`. Fields-only legacy content uses an explicit `blocks=[]`.
- Distinguish omitted response visibility from explicit `ephemeral=False`, which
  now emits `response_type: "in_channel"`. The no-argument wire default is unchanged.
- Explicitly re-export the public Python API for strict installed-package type checking.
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

- Release alongside the new native Rust implementation; supported language versions are unchanged.
- Update development type checking to mypy 2.4 and refresh its locked dependencies.

## [2.5.0] — 2026-09-28

### Changed

- `WorkflowButton` now rejects an `accessibility_label` longer than 75 characters,
  matching Slack's limit and the shared conformance contract.
- `DispatchActionConfiguration` without `trigger_actions_on` now raises
  `MissingRequiredError` instead of `LengthError`.
- `VideoBlock` now accepts `alt_text` of up to 2000 characters, including an
  empty string, matching Slack's validator (previously 1 to 200 characters).
- `StaticMultiSelectMenu` and `ExternalMultiSelectMenu` no longer cap
  `initial_options` at 100; Slack documents and enforces no such limit.
- Validation now follows Slack's `blocks.validate`. Newly rejected:
  - out-of-range `RichTextList` `indent` (0-8), `offset` (0 or more) and
    `border` (0-1), and `RichTextQuote` / `RichTextCodeBlock` `border` (0-1);
  - `PlainTextInput` `min_length` outside 0-3000 or `max_length` below 1;
    `max_selected_items` below 1 on all five multi-select menus; a negative
    `DataTableBlock` `row_header_column_index`;
  - an `ImageBlock` `title` over 2000 characters, an `Image` element
    `image_url` over 3000 or `alt_text` over 2000, `VideoBlock`
    `thumbnail_url` / `video_url` over 3000 and `title_url` /
    `provider_icon_url` over 2000, and a view `external_id` over 255;
  - more than 20 `TableBlock` `column_settings`, a `ContainerBlock` with no
    child blocks, and a `PlanBlock` with more than 50 tasks or duplicate
    `task_id`s;
  - a `ConversationFilter` whose `include` is empty or names anything other
    than `im`, `mpim`, `private` or `public`;
  - a `SlackFile` `id` that does not match `^F[A-Z0-9]{8,}$`;
  - messages (`Message`, `MessageResponse`, `WebhookMessage`) whose markdown
    blocks total more than 12,000 characters or whose data tables total more
    than 20,000 characters of cell text, counting attachment blocks;
  - a standalone `TaskCardBlock` with `pending` status in a message or
    attachment (plan tasks may still be `pending`).
- Newly required, raising `MissingRequiredError` when omitted (signatures are
  unchanged): `PlanBlock` `tasks`, `TaskCardBlock` `status`, `SlackIcon`
  `name`, `NumberInput` `is_decimal_allowed`, `Attachment` `blocks`, and
  `WorkflowButton` `action_id`. `WorkflowButton` gains the `action_id`
  keyword argument, which it now renders.
- `ImageBlock` accepts a `slack_file` keyword argument (and parses it in
  `from_dict`); exactly one of `image_url` and `slack_file` is required, so
  `image_url` is now optional.
- `RichTextInput` `initial_value` now takes a `RichTextBlock` instead of a
  rich text element, and `RichTextInput` gains `min_lines` and `max_lines`
  (1-100).
- `TableBlock` no longer requires one `column_settings` entry per column.
- Messages now accept `InputBlock`, and `HomeTabView` accepts
  `DataVisualizationBlock`.
- `action_id` is now optional (and omitted from the payload when unset) on
  every interactive element except `RichTextInput` and `WorkflowButton`; it
  defaults to `None`, except on `CheckboxGroup`, `OverflowMenu`,
  `RadioButtonGroup` and `StaticMultiSelectMenu`, where a required `options`
  follows it, so pass `action_id=None` there.
- Newly accepted: a `URLSource` `url` of any length, an empty `MarkdownBlock`
  `text`, a view with no blocks, and `TableBlock` rows with different numbers
  of cells.

## [2.4.0] — 2026-09-17

This coordinated release introduces the C# package, published to NuGet as
`Slackblocks`, and moves all five packages onto one shared release number. The
Python public API and wire format are unchanged.

### Changed

- Coordinated release validation now requires the Python, TypeScript, Java, and
  C# package manifests and all five language changelogs to agree before any
  tags are created.
- Project documentation now includes the C# implementation alongside the
  existing Python, TypeScript, Go, and Java variants.

## [2.3.0] — 2026-09-16

This coordinated release introduces the Java package while moving Python,
TypeScript, Go, and Java onto one shared release number. The Python public API
and wire format are unchanged.

### Changed

- Coordinated release validation now requires the Python, TypeScript, and Java
  package manifests and all four language changelogs to agree before any tags
  are created.
- Project documentation now includes the Java implementation alongside the
  existing Python, TypeScript, and Go variants.

## [2.2.0] — 2026-08-29

This coordinated release introduces the fluent TypeScript API while keeping the Python
and TypeScript packages on one release number. Python constructor signatures are
unchanged.

### Changed

- Complete message payloads now enforce Slack's 50-block and 100-attachment limits and
  require a non-empty channel.
- Message, modal, and App Home block collections now reject blocks that Slack does not
  support on that surface.
- Modals containing an input block now require submit text, matching Slack's view rules.
- The shared cross-language conformance contract is now version 1.1.0 and covers these
  complete-payload rules in both implementations.

## [2.1.1] — 2026-08-16

A documentation and packaging-metadata patch; no library behaviour changes.

### Changed

- The PyPI page now carries Homepage, Repository, Documentation, and Changelog
  links (`[project.urls]` was previously misplaced and silently dropped from
  the wheel metadata).
- The README leads with the new language-neutral project logo, links to the
  current documentation site paths, and shows the quickstart's rendered
  message.
- Wheels are built with current Hatchling again (Core Metadata 2.5), now that
  Twine 7 validates it; the temporary `hatchling<1.28` pin is retired.

## [2.1.0] — 2026-08-14

The 2.1 release adds the current generation of Block Kit blocks while keeping
the Python and TypeScript packages on one coordinated release number.

### Added

- Support for `AlertBlock`, `CardBlock`, `CarouselBlock`, `ContainerBlock`,
  `ContextActionsBlock`, `DataTableBlock`, `DataVisualizationBlock`,
  `TaskCardBlock`, and `PlanBlock`, together with their supporting elements
  and composition objects.
- Shared valid and invalid conformance cases for the new block families, with
  coverage checks that require both language implementations to handle every
  registered capability.

### Changed

- **`FileInput` now emits `"type": "file_input"` in its JSON** (the field
  was previously deliberately omitted from the rendered payload).
- **`HeaderBlock` now enforces the 150-character limit on pre-built `Text`
  objects** (previously only plain strings were length-checked) **and
  converts `mrkdwn` `Text` to `plain_text`**, matching the Slack API's
  requirement that header text be plain text.
- **`InputBlock` now accepts `FileInput` elements.**
- **`block_id` values longer than 255 characters now raise `LengthError`**
  (previously they were accepted and passed through to the Slack API
  unchecked).
- Documentation now covers the new blocks with Python, JSON, and rendered
  Slack previews.
- The project is now a multi-package workspace with coordinated Python and
  TypeScript releases.

## [2.0.0] — 2026-05-15

The 2.0 release. First final release of the modernised line.

`slackblocks 2.x` requires **Python 3.10 or newer**. Users on Python 3.8 or 3.9
should pin to the `1.x` release line; see the
[Compatibility](https://nicklambourne.github.io/slackblocks/latest/usage/compatibility/)
docs page for details.

### Added

- **`MarkdownBlock`** for Slack's 2024 GitHub-flavored Markdown block type
  (1-12000 character `text` field). Used for AI / agentic app outputs.
  ([#198], [#199])
- **`VideoBlock`** for embedding video content with `alt_text`,
  `thumbnail_url`, `title`, `video_url`, plus six optional fields.
  ([#200], [#201])
- **`PlainText`** and **`Markdown`** thin subclasses of `Text` that remove
  the boilerplate of constructing plain-text or `mrkdwn`-flavored text:
  `PlainText("Hi", emoji=True)` instead of
  `Text("Hi", type_=TextType.PLAINTEXT, emoji=True)`. ([#202], [#203])
- **`block_kit_builder_url(payload, team_id=None)`** utility that turns any
  block, list of blocks, message, view, or raw dict into a
  [Block Kit Builder](https://app.slack.com/block-kit-builder) URL for
  browser-based preview. ([#204], [#205])
- **`Workflow.from_url(url, **params)`** classmethod factory that collapses
  the four-deep nested workflow construction (`Workflow` -> `Trigger` ->
  `customizable_input_parameters` -> `InputParameter`) into a single call.
  ([#206], [#207])
- **`from_dict()`** parsers for round-tripping Slack JSON back into
  `slackblocks` objects. Supported now: every composition object
  (`Text`, `Option`, `OptionGroup`, `Confirm`, `ConversationFilter`,
  `DispatchActionConfiguration`, `InputParameter`, `SlackFile`, `Trigger`,
  `Workflow`) and the basic blocks (`DividerBlock`, `FileBlock`,
  `HeaderBlock`, `MarkdownBlock`, `ImageBlock`, `SectionBlock`,
  `ContextBlock`, `VideoBlock`). Element-level and rich-text round-tripping
  is deferred to follow-up phases. ([#208], [#209])
- Top-level **`Block.from_dict(data)`** dispatcher that reads `data["type"]`
  and routes to the right subclass. `Block` is now exported from the
  package root. ([#208], [#209])
- Five new **typed exception subclasses** of `InvalidUsageError` so
  consumer code can `except` for specific failure categories instead of
  string-matching the message: `LengthError`, `RangeError`,
  `TypeMismatchError`, `MutualExclusivityError`, `MissingRequiredError`.
  Existing `except InvalidUsageError` blocks continue to catch every
  subclass unchanged. ([#196], [#197])
- **`PEP 561` `py.typed` marker file** so downstream type checkers honour
  `slackblocks`' inline annotations. ([#164], [#165])
- **Compatibility docs page** ([`usage/compatibility.md`](usage/compatibility.md))
  documenting which Python versions each release line supports. ([#166], [#167])
- **`PEP 585` / `PEP 604` annotation syntax** across the codebase
  (`list[X]`, `X | Y`) plus `from __future__ import annotations` in every
  module. ([#170], [#171])
- **`PEP 613` `TypeAlias`** declarations on the public type aliases:
  `TextLike`, `ButtonStyleLike`, `ButtonStyleName`, `ColumnAlignment`,
  `ConversationType`. ([#194], [#195])
- **`Literal` type narrowing** for string-valued enums:
  `Button.style: ButtonStyle | Literal["primary", "danger"] | None`,
  `ColumnSettings.align: Literal["left", "center", "right"] | None`,
  `ConversationFilter.include` items typed as
  `Literal["im", "mpim", "private", "public"]`. mypy / pyright now reject
  misspellings at type-check time. ([#190], [#191])
- **`@overload` on `Text.to_text`** so the return type narrows to `Text`
  when `allow_none=False` (the default), and to `Text | None` when
  `allow_none=True`. ([#192], [#193])
- Internal `slackblocks/_core.py` module providing a shared `Resolvable`
  protocol, recursive `resolve()` walker, and `omit_none()` helper. The
  walker structurally eliminates the entire class of bugs that produced
  eight Phase 1 P0 fixes (forgotten `._resolve()` calls on nested
  objects). ([#174], [#175])

### Changed

- **Minimum Python version raised to 3.10** (was 3.8.1). Bump version to
  `2.0.0.dev0`. ([#168], [#169])
- **Tooling migrated from `black` + `flake8` + `flake8-pyproject` to
  [`ruff`](https://docs.astral.sh/ruff/)** for both linting and
  formatting. Workflow files renamed (`formatting.yml` -> `ruff-format.yml`,
  `linting.yml` -> `ruff-lint.yml`); CI job names updated to
  `Ruff Format` and `Ruff Lint`. Branch protection required-status-check
  list updated correspondingly. ([#162], [#163])
- **Additional ruff rule families enabled**: `B` (bugbear), `I` (isort),
  `SIM` (simplify), `TC` (type-checking), `UP` (pyupgrade) on top of the
  baseline `E`, `F`, `W`. ([#172], [#173])
- **`_resolve()` methods refactored** across the entire library to use the
  central `resolve()` / `omit_none()` helpers from `_core.py`. The diff is
  internal — public API and JSON output are byte-identical — but the
  per-class boilerplate is dramatically reduced. ([#176]-[#185])
- **Shared `RenderableMixin`** factored out of the five abstract base
  classes (`Block`, `Element`, `CompositionObject`, `RichTextElement`,
  `RichTextObject`) which previously each defined their own copy of
  `__repr__`. ([#188], [#189])
- **`_MessagePayloadMixin`** factored out of `BaseMessage` and
  `WebhookMessage` to dedupe the `to_dict` / `json` / `__repr__` /
  `__getitem__` / `keys` payload helpers. ([#186], [#187])
- **Rich-text style emission** deduplicated via a private `_style_dict()`
  helper; the same 8-line block previously appeared in 5 classes. ([#182], [#183])
- Renamed `text_basic_file_block` test (typo, never collected by pytest)
  to `test_basic_file_block`. ([#156], [#157])

### Fixed

19 P0 correctness bugs found in the audit before 2.0 development began,
each in its own focused PR. The most impactful:

- **`Confirm.__init__` was broken** — `super(*args, **kwargs)` (missing
  parens) raised `TypeError` on every invocation. ([#126], [#127])
- **Eight `_resolve()` methods forgot to recurse into nested objects**,
  causing `json.dumps` to raise `TypeError` for any caller exercising the
  affected fields: `Image.slack_file` ([#130], [#131]),
  `URLInput.placeholder` ([#132], [#133]), `TimePicker.confirm` ([#134],
  [#137]), `DatePicker` (confirm + missing `initial_date`) ([#135],
  [#138]), `DateTimePicker` (confirm + missing `initial_datetime`)
  ([#136], [#139]), `ConversationSelectMenu.filter` ([#140], [#141]),
  `RichTextInput.dispatch_action_config` and `placeholder` ([#142], [#143]).
- **`ConversationMultiSelectMenu` typo'd JSON key** `"intial_conversations"`
  (Slack silently ignored it). ([#144], [#145])
- **`NumberInput` dropped `min_value=0` / `max_value=0`** via truthy
  checks, plus a typo'd error message that referenced `min_value` twice.
  ([#146], [#147])
- **`StaticSelectMenu` raised `UnboundLocalError`** when neither `options`
  nor `option_groups` was provided. ([#150], [#151])
- **`FileBlock` required an explicit `block_id`** instead of synthesising
  one. ([#152], [#153])
- **`FileInput` and `SlackFile` were missing from the top-level
  package exports**. ([#154], [#155])
- **`validate_int` max-value error message said "less than the minimum"**
  (copy-paste bug from the min-value branch). ([#120], [#121])
- **`validate_string_nonnull` truthy `min_length` / `max_length` checks**
  silently dropped explicit `0` values. ([#122], [#123])
- **`validate_string` and `validate_string_nonnull` had inconsistent
  positional argument order**. ([#124], [#125])
- **`DispatchActionConfiguration.__init__` did not call `super().__init__`**,
  so `self.type` was unset. ([#128], [#129])
- **`option_groups` flattening used quadratic `sum([list], [])`** instead
  of `itertools.chain.from_iterable`. ([#148], [#149])
- **mypy was failing on master** because `DatePicker.initial_date` was
  inferred as `str` (from the `if` branch) and conflicted with the `None`
  in the `else` branch. ([#158], [#160])
- **black was failing on master** in `test_elements.py` after a
  multi-line `Option(...)` invocation. ([#159], [#161])

### Removed

- Removed `black`, `flake8`, `flake8-pyproject` dev dependencies (replaced
  by `ruff`). ([#162], [#163])
- Removed Python 3.8 and 3.9 from the supported versions and the CI
  matrix. ([#168], [#169])
- Removed Slack-API-URL `# noqa: E501` comments inside docstrings (ruff
  correctly does not honour them since they are within string literals,
  not real code comments). ([#162], [#163])

## [1.2.5] — 2026-05-10

Last release of the `1.x` line. Patch release; no functional changes.

## Earlier releases

For 1.x and 0.x release history, see the
[Git tag history](https://github.com/nicklambourne/slackblocks/tags).

[#120]: https://github.com/nicklambourne/slackblocks/pull/121
[#121]: https://github.com/nicklambourne/slackblocks/pull/121
[#122]: https://github.com/nicklambourne/slackblocks/pull/123
[#123]: https://github.com/nicklambourne/slackblocks/pull/123
[#124]: https://github.com/nicklambourne/slackblocks/pull/125
[#125]: https://github.com/nicklambourne/slackblocks/pull/125
[#126]: https://github.com/nicklambourne/slackblocks/pull/127
[#127]: https://github.com/nicklambourne/slackblocks/pull/127
[#128]: https://github.com/nicklambourne/slackblocks/pull/129
[#129]: https://github.com/nicklambourne/slackblocks/pull/129
[#130]: https://github.com/nicklambourne/slackblocks/pull/131
[#131]: https://github.com/nicklambourne/slackblocks/pull/131
[#132]: https://github.com/nicklambourne/slackblocks/pull/133
[#133]: https://github.com/nicklambourne/slackblocks/pull/133
[#134]: https://github.com/nicklambourne/slackblocks/pull/137
[#135]: https://github.com/nicklambourne/slackblocks/pull/138
[#136]: https://github.com/nicklambourne/slackblocks/pull/139
[#137]: https://github.com/nicklambourne/slackblocks/pull/137
[#138]: https://github.com/nicklambourne/slackblocks/pull/138
[#139]: https://github.com/nicklambourne/slackblocks/pull/139
[#140]: https://github.com/nicklambourne/slackblocks/pull/141
[#141]: https://github.com/nicklambourne/slackblocks/pull/141
[#142]: https://github.com/nicklambourne/slackblocks/pull/143
[#143]: https://github.com/nicklambourne/slackblocks/pull/143
[#144]: https://github.com/nicklambourne/slackblocks/pull/145
[#145]: https://github.com/nicklambourne/slackblocks/pull/145
[#146]: https://github.com/nicklambourne/slackblocks/pull/147
[#147]: https://github.com/nicklambourne/slackblocks/pull/147
[#148]: https://github.com/nicklambourne/slackblocks/pull/149
[#149]: https://github.com/nicklambourne/slackblocks/pull/149
[#150]: https://github.com/nicklambourne/slackblocks/pull/151
[#151]: https://github.com/nicklambourne/slackblocks/pull/151
[#152]: https://github.com/nicklambourne/slackblocks/pull/153
[#153]: https://github.com/nicklambourne/slackblocks/pull/153
[#154]: https://github.com/nicklambourne/slackblocks/pull/155
[#155]: https://github.com/nicklambourne/slackblocks/pull/155
[#156]: https://github.com/nicklambourne/slackblocks/pull/157
[#157]: https://github.com/nicklambourne/slackblocks/pull/157
[#158]: https://github.com/nicklambourne/slackblocks/pull/160
[#159]: https://github.com/nicklambourne/slackblocks/pull/161
[#160]: https://github.com/nicklambourne/slackblocks/pull/160
[#161]: https://github.com/nicklambourne/slackblocks/pull/161
[#162]: https://github.com/nicklambourne/slackblocks/pull/163
[#163]: https://github.com/nicklambourne/slackblocks/pull/163
[#164]: https://github.com/nicklambourne/slackblocks/pull/165
[#165]: https://github.com/nicklambourne/slackblocks/pull/165
[#166]: https://github.com/nicklambourne/slackblocks/pull/167
[#167]: https://github.com/nicklambourne/slackblocks/pull/167
[#168]: https://github.com/nicklambourne/slackblocks/pull/169
[#169]: https://github.com/nicklambourne/slackblocks/pull/169
[#170]: https://github.com/nicklambourne/slackblocks/pull/171
[#171]: https://github.com/nicklambourne/slackblocks/pull/171
[#172]: https://github.com/nicklambourne/slackblocks/pull/173
[#173]: https://github.com/nicklambourne/slackblocks/pull/173
[#174]: https://github.com/nicklambourne/slackblocks/pull/175
[#175]: https://github.com/nicklambourne/slackblocks/pull/175
[#176]: https://github.com/nicklambourne/slackblocks/pull/177
[#177]: https://github.com/nicklambourne/slackblocks/pull/177
[#178]: https://github.com/nicklambourne/slackblocks/pull/179
[#179]: https://github.com/nicklambourne/slackblocks/pull/179
[#180]: https://github.com/nicklambourne/slackblocks/pull/181
[#181]: https://github.com/nicklambourne/slackblocks/pull/181
[#182]: https://github.com/nicklambourne/slackblocks/pull/183
[#183]: https://github.com/nicklambourne/slackblocks/pull/183
[#184]: https://github.com/nicklambourne/slackblocks/pull/185
[#185]: https://github.com/nicklambourne/slackblocks/pull/185
[#186]: https://github.com/nicklambourne/slackblocks/pull/187
[#187]: https://github.com/nicklambourne/slackblocks/pull/187
[#188]: https://github.com/nicklambourne/slackblocks/pull/189
[#189]: https://github.com/nicklambourne/slackblocks/pull/189
[#190]: https://github.com/nicklambourne/slackblocks/pull/191
[#191]: https://github.com/nicklambourne/slackblocks/pull/191
[#192]: https://github.com/nicklambourne/slackblocks/pull/193
[#193]: https://github.com/nicklambourne/slackblocks/pull/193
[#194]: https://github.com/nicklambourne/slackblocks/pull/195
[#195]: https://github.com/nicklambourne/slackblocks/pull/195
[#196]: https://github.com/nicklambourne/slackblocks/pull/197
[#197]: https://github.com/nicklambourne/slackblocks/pull/197
[#198]: https://github.com/nicklambourne/slackblocks/pull/199
[#199]: https://github.com/nicklambourne/slackblocks/pull/199
[#200]: https://github.com/nicklambourne/slackblocks/pull/201
[#201]: https://github.com/nicklambourne/slackblocks/pull/201
[#202]: https://github.com/nicklambourne/slackblocks/pull/203
[#203]: https://github.com/nicklambourne/slackblocks/pull/203
[#204]: https://github.com/nicklambourne/slackblocks/pull/205
[#205]: https://github.com/nicklambourne/slackblocks/pull/205
[#206]: https://github.com/nicklambourne/slackblocks/pull/207
[#207]: https://github.com/nicklambourne/slackblocks/pull/207
[#208]: https://github.com/nicklambourne/slackblocks/pull/209
[#209]: https://github.com/nicklambourne/slackblocks/pull/209

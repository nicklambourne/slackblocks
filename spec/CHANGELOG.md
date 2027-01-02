# Spec changelog

## 1.16.0 — Unreleased

- Add rich-text citations and five typed sources.

## 1.15.0 — Unreleased

- Support underline, highlight, client highlight and unlink on rich text and links.

## 1.14.0 — Unreleased

- Add task icons and optional title hiding.

## 1.13.0 — Unreleased

- Control search in single static menus.

## 1.12.0 — Unreleased

- Support optional disabled controls and plain-text reasons on 26 element types. A reason requires an explicitly disabled control and allows up to 150 characters.

## 1.11.0 — Unreleased

- Limit App Home to six data visualization blocks, including charts in layouts. A seventh chart now fails validation. Messages retain their separate two-chart limit.

## 1.10.0 — Slackblocks 4.0.2 (2026-12-13)

- Add color, inline file and canvas message unfurl elements to all ten implementations. Keep file blocks distinct by native role, preserve timestamp strings and false flags, and reject empty supplied strings and preformatted placement. Count inline file display text toward plain and data table limits, excluding IDs and URLs.


## 1.9.0 — Slackblocks 4.0.2 (2026-12-13)

- Add native rich-text dates in all ten implementations; preserve integer seconds, optional fields and false flags, reject empty supplied strings and preformatted placement. See `evidence/rich-text-date-20261212.json`.


## 1.8.0 — Slackblocks 4.0.2 (2026-12-13)

- Add optional native emoji styling and underline support in shared style helpers across all ten languages. Preserve old constructors, positional arguments and Haskell field records; retain explicit false and reject unsupported emoji flags. Existing link code support is unchanged. See `evidence/rich-text-styles-20261212.json`.


## 1.7.0 — Slackblocks 4.0.2 (2026-12-13)

- Add `auth_provider` blocks and a distinct stable fallback role, with documented field bounds and URL/interaction rules.

- Add optional nonempty `RichTextChannel.tab_id`, with no undocumented maximum length. Slack checks tab availability and access.

- Serialize native null slots in table `column_settings` as empty default-setting objects (`{}`), preserving column positions, nullable native readers and explicit wrapping/alignment values. Slack rejects literal null slots during message delivery. Supported checked parsers accept legacy nulls and emit canonical objects; native equality may differ after decoding, while wire round trips remain stable. Runtime floors remain unchanged.
  This supersedes the historical 1.6.0 literal-null exception below; see `evidence/table-sparse-defaults-20261204.json`.

- Extend MarkdownBlock to modal/Home surfaces and TableBlock to modals; live schema checks and current official surface metadata agree. Add AlertBlock to Home after actual `views.publish` acceptance for direct and nested layout alerts in the isolated test app. Slack's modal-only alert prose conflicts with its Home metadata and receiving endpoint. Keep the confirmed/documented 200-character bound.
- Apply Markdown's documented cumulative 12,000 Unicode-code-point limit to views. The Home receiving endpoint currently accepts 12,002 characters; retain the stricter documented payload rule, separately from message-only table/chart totals. Do not infer rendering, old-client behavior, or modal publication from schema success. See `evidence/view-surfaces-20261203.json`.

## Earlier changes through 1.6.0

- Preserve sparse `column_settings` null placeholders in all ten native APIs and checked parsers. Nulls count toward the 20-entry maximum. This explicitly requested documented wire support is an exception to the stricter-validator policy: Slack’s reference permits null, but the 2026-11-14 structural validator rejects it. Record the discrepancy and default-object fallback in the guide and evidence. Require non-empty numeric display labels, as confirmed by an isolated accepted/rejected control pair.

- Spec 1.6.0 adds `RawNumber` to native plain-table cells and enforces the documented 10,000-code-point table and message totals in all ten languages. Count displayed cell text, including rich-text links, rather than numeric sorting values, URLs or metadata. Ragged rows and partial leading-column settings remain valid. The structural Slack validator accepts over-limit content; retain the stricter published contract and document this discrepancy in `evidence/table-contract.json`. Package versions and runtime floors are unchanged.

- Clarify card action placement in shared/native documentation: Slack keeps a danger button in the right-hand group with two actions and moves it to the far left with three. Preserve the caller's serialized order, existing three-button limit and spec 1.5.0. Native recipe outputs and the local preview are checked separately; real Slack desktop rendering was verified on 2026-11-07 (see `evidence/card-actions-alignment.json`). No wire or validation change.

- Add layout blocks, untagged rows/items, dedicated width/alignment/grid vocabularies and closed child/fallback roles in all ten implementations (spec 1.5.0). Enforce documented dimensions, receiving-surface gating, two-level layout/container nesting and wide-content/chart allocation. Retain omitted optional fields and explicit false/empty values. Native examples, boundary tests, typed API/SDK consumers and compiler controls accompany the new shared fixtures.
- Retain the confirmed top-level 50-message/100-view block counting policy for layouts. Slack documents nested accounting without a formula, while the live message endpoint accepts 50 layouts with children. Do not impose an unconfirmed nested or fallback block budget. Existing field, chart and text limits remain unchanged. See `evidence/layout-block.json` for the discrepancy and sanitized receiving/schema evidence.

- Add native button prompt fields in all nine implementations (spec 1.4.0): optional `agent_prompt` up to 4000 Unicode code points and optional `agent_prompt_display` requiring a supplied prompt. No undocumented display limit or nonempty requirement is imposed. Official Slack documentation now explicitly requires `block_actions` acknowledgement regardless of AI availability; see `evidence/button-agent-prompt.json`. Live validation, message writes, rendering and 14 acknowledged browser clicks passed on 2026-10-24 in the stress workspace, including all nine native outputs. AI-entitled Slackbot behavior remains unverified. The live validator accepts display without prompt, but the library retains the stricter documented dependency; empty prompt fields survive in messages but are omitted from action callbacks.

- Add the probe-confirmed nonnegative external-query threshold, nonempty supplied static options/groups, date-shape and 24-hour-time rules in all nine implementations. Retain `2028-02-30` and empty image alt text as structurally accepted controls; Python retains its existing stricter calendar parser. See `evidence/SB-013-validation-boundary.json` and the validation-boundary guide (SB-013).

- Declare plain-text input bounds must be satisfiable when both are supplied: `min_length <= max_length`. Reject inverted bounds as `out-of-range`, with native positive controls for equality, zero and omission in every implementation (SB-013). This is an explicit library consistency rule derived from the documented minimum/maximum meanings, not a newly observed Slack write-path guarantee.

- Register and enforce the two-chart message limit across composed message and attachment blocks in all nine native implementations (SB-006). Official Slack reference reconfirmed 2026-10-21; historical eight-language live receipts are retained without claiming new live acceptance.

- Reject explicit `focus_on_load` on external multi-selects while retaining the compatibility parameter (SB-003). Slack's external-data multi-select field table omits it; recorded 2026-10-13 write-path probes reject both true and false. Checked the official reference again on 2026-10-21; no new live traffic. All nine native APIs reject explicit booleans and preserve omission and supported selector focus.

- Correct number-input bounds to string wire values, retain native numeric convenience arguments, and reject nonfinite/inverted bounds (SB-001, spec 1.3.0). Bound getters now return strings; reflection/signature consumers must migrate. Package version unchanged.

- Preserve number-input initial strings while documenting a provisional trailing-zero workaround supported by six paired modal controls; broader receiving-path behavior remains unverified (`evidence/SB-017-decimal-format.json`, SB-017).

- Record the observed Plan/root Task and nested-ID write-path discrepancies in `evidence/SB-016-plan-context.json`. Document a narrow native composition recipe; no new unverified validation rule or conformance exclusion (SB-016).

- Clarify that `submit_disabled`, including explicit false, is configuration-modal-only; ordinary modal examples omit it (SB-015).

## 1.2.0 - 2026-09-28

- Add `vocabulary.json`, the shared registry of Slack icon names and per-surface
  block types. Java generates its validation tables from it, and the Python,
  TypeScript, and Go suites fail if their tables differ. The contents match the
  tables all five implementations already enforced.
- Add shared invalid cases for empty section fields and duplicate chart-series
  category labels. These close conformance gaps in the existing 1.1.0 contract.
- Register limits that Slack documents and that the implementations enforced
  without a `limits.json` leaf, each with invalid cases:
  - `table.rows.max_items` (100; its existing invalid case now has a leaf) and
    `table.columns.max_items` (20 cells per row);
  - `icon_button.value.max_length` (2000) and
    `icon_button.accessibility_label.max_length` (75);
  - `workflow_button.text.max_length` (75) and
    `workflow_button.accessibility_label.max_length` (75);
  - `placeholder.max_length` (150) on each input element that has one:
    `plain_text_input`, `email_input`, `url_input`, `number_input`,
    `date_picker`, `time_picker`, and `rich_text_input`, each with its own
    leaf and invalid case, as Slack documents each separately;
  - `dispatch_action_configuration.trigger_actions_on` (one or both triggers,
    1 to 2 items). The list is required whenever a configuration is present,
    as Slack's `blocks.validate` enforces although the docs mark it optional.

  Minimums that Slack documents only as "required", such as non-empty titles
  and element lists, stay as implementation checks rather than registered
  limits, as in 1.0.1.
- Correct `video.alt_text` from 1-200 characters to a 2000-character maximum
  with no minimum, to match Slack's validator. The video block documentation
  states no length for `alt_text`
  (<https://docs.slack.dev/reference/block-kit/blocks/video-block>), and
  `blocks.validate` accepts 2000 characters and an empty string and rejects
  2001 characters ("max_length expected 2000"). The
  `video-alt-text-empty` invalid case is removed and `video-alt-text-too-long`
  now exceeds 2000 characters.
- Align the contract with Slack's own validator. Every leaf in `limits.json`,
  every required field, every surface placement, and every shared fixture was
  probed against `blocks.validate` (1,251 probes, 2026-09-26). Where the docs
  and the validator disagree, the stricter applies; where the docs are silent,
  the validator's value does.
  - Fix four valid fixtures Slack rejected: a standalone task card with
    `pending` status, a Slack file ID shorter than `^F[A-Z0-9]{8,}$`, a rich
    text input whose `initial_value` was a text element rather than a
    `rich_text` block, and a rich text list with `border: 3`.
  - Register limits Slack enforces: rich text list `indent` 0-8, `offset` 0 or
    more, and list, quote, and preformatted `border` 0-1; image block `title`
    2000; image element `image_url` 3000 and `alt_text` 2000; video
    `thumbnail_url` and `video_url` 3000, `title_url` and `provider_icon_url`
    2000; view `external_id` 255; plain-text input `min_length` 0-3000 and
    `max_length` 1 or more; rich text input `min_lines` and `max_lines` 1-100;
    multi-select `max_selected_items` 1 or more; data table
    `row_header_column_index` 0 or more; table `column_settings` at most 20;
    container `child_blocks` at least 1; plan `tasks` at most 50 with unique
    `task_id`s; and conversation filter `include` non-empty and limited to
    `im`, `mpim`, `private`, and `public`.
  - Apply the documented message-wide totals: 12,000 characters of markdown
    block text and 20,000 characters of data table cell text.
  - Require fields Slack rejects when missing: `SlackIcon.name`, `plan.tasks`,
    `task_card.status`, `number_input.is_decimal_allowed`, `attachment.blocks`,
    `workflow_button.action_id`, and the defaulted `icon_button.icon` and
    `file.source`. A standalone task card cannot be `pending`; plan tasks can.
  - Change the rich text input's `initial_value` to a `rich_text` block, and add
    `slack_file` to the image block with exactly one of it or `image_url`.
  - Allow `input` blocks in messages and `data_visualization` in App Home, as
    both the docs and the validator do.
  - Remove the table rule that `column_settings` must have one entry per column;
    the docs allow fewer, and the validator accepts any number up to 20.
- Relax rules that neither Slack's docs nor its validator impose, found by the
  same `blocks.validate` sweep: `action_id` is optional on the 22 elements whose
  docs mark it optional (rich text inputs and workflow buttons keep it
  required, as documented); `url_source.url` has no length limits;
  `markdown.text` may be empty; views may have no blocks; and table rows may
  have different numbers of cells. New valid fixtures pin each of these:
  `elements/button_without_action_id`, `blocks/table_ragged_rows`,
  `blocks/markdown_empty`, and `views/modal_without_blocks`.

## 1.1.0 - 2026-08-28

- Enforce Slack surface compatibility for message, modal, and App Home block collections.
- Enforce the 50-block message limit, 100-attachment message limit, and non-empty message channel.
- Require submit text when a modal contains an input block.

## 1.0.1 - 2026-08-14

- Correct `option.value.max_length` from 75 to 150 to match the current Slack
  documentation ("Maximum length for this field is 150 characters",
  <https://docs.slack.dev/reference/block-kit/composition-objects/option-object>).
- Verify the overflow-menu options minimum against the live documentation:
  Slack documents only "an array of up to five option objects" with no
  minimum, so `overflow.options.min_items` stays 1.
- Register scalar limits already enforced by both implementations:
  `checkboxes.options` (1-10), `radio_buttons.options` (1-10),
  `option.url.max_length` (3000), and `url_source.url` (1-3000), each with a
  new invalid case.
- Add structural invalid cases for the table block: row count over the
  100-row limit, ragged rows, and a column-settings/column-count mismatch.
- Add at-limit valid fixtures (`since` 1.0.1): header text at exactly 150
  characters, header text of exactly 150 astral-plane emoji code points,
  button text at exactly 75 characters, and an option value at exactly 150
  characters; plus an emoji-based over-limit invalid case pinning that
  character limits count Unicode code points.
- Pin an explicit `block_id` in the `blocks/table_block` fixture so both
  implementations construct it identically.
- Enforce `coverage.json` against the packages' public exports: both
  conformance harnesses now fail when a public JSON-producing symbol lacks a
  registered capability.

## 1.0.0 - 2026-08-12

- Promote the existing Python golden fixtures into the shared valid corpus and expand it to 96 Slack-validated cases.
- Define the cross-language validation categories and seed invalid cases.
- Publish a shared scalar limits registry.
- Require fixture coverage for every supported JSON capability and invalid-case coverage for every scalar limit.

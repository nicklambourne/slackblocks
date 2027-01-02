# slackblocks conformance specification

Version 1.16.0 defines the language-neutral contract for slackblocks implementations.

For the end-to-end maintenance workflow, follow
[Adding New Block Kit Features](../docs/docs/contributing/maintaining-block-kit.mdx),
including official Slack evidence, native implementations, regeneration,
conformance, documentation, and release readiness.

For a new language implementing this contract, follow
[Adding a language implementation](../docs/docs/contributing/adding-a-language.mdx) for native
API design, independent conformance, helper parity, packaging and integration.

## Valid fixtures

`fixtures/valid/` contains canonical Slack Block Kit JSON. Every entry in `manifest.json` must be constructed through an implementation's public API and compared as parsed JSON. Every harness enforces this generatively: each maps every manifest fixture ID to a construction through its public API and fails for unregistered IDs and for constructions whose rendered JSON differs from the fixture. Object key order and whitespace are not significant; array order and values are significant.

## Invalid cases

`fixtures/invalid/manifest.json` names invalid constructions and their required error category. Each language owns the code that attempts the construction. Implementations may use language-native error types and messages.

Payload-level cases also enforce the official 50-block message limit, the
100-attachment message limit, block compatibility for message, modal, and App
Home surfaces, the requirement for submit text when a modal contains an
input block, and the message-wide totals of 12,000 characters of markdown block
text and 20,000 characters of data table cell text.

The normative categories are `length-exceeded`, `out-of-range`, `mutually-exclusive`, `type-mismatch`, `missing-required`, and `invalid-usage`.

## Coverage

`coverage.json` lists every JSON-producing capability in the shared public API and the valid fixtures that exercise it. Every referenced fixture must be registered in `manifest.json` and link to the official Slack documentation used to validate its shape. The registry is enforced against the packages' exports: each harness enumerates its language's public JSON-producing symbols and fails unless every one maps to a registered capability or appears in an explicit, commented exclusions list (errors, enums, abstract bases, and utility helpers). Adding a shared capability therefore requires adding it to this registry and giving it a fixture.

## Skip lists

Each implementation keeps a `conformance/skiplist.txt`. In any released state every skip list must be empty, and every harness hard-asserts emptiness. Entries are permitted only as a temporary escape hatch while a spec change and its implementation updates land across multiple pull requests, and must be removed before release.

## Model

`model.json` describes every value type the generated implementations expose: its Slack wire type, fields and their kinds, required fields, validation rules, descriptions, and Slack documentation links, with limits referenced by their dotted path in `limits.json`. Java, C#, Ruby, Rust, PHP, Elixir, and Haskell generate their value types from it, and Go generates the documentation on its builder methods; `java/generator/generate_models.py --check-go` fails if the Go builder registry and the model disagree. Each generator's output is checked in and regenerated in CI, so a model change lands in every generated implementation in the same pull request.

## Limits

`vocabulary.json` is the normative registry for Slack vocabularies that validation checks by name: the Slack-provided icon names accepted by icon objects, and the block types each surface (`message`, `modal`, `home`) accepts. Java, C#, Ruby, Rust, PHP, Elixir, and Haskell generate their tables from this file. Python, TypeScript, and Go keep native tables and each has a test that fails when its tables differ from this file, so a vocabulary change lands in every implementation at once.

`limits.json` is the normative registry for stable scalar constraints. Changes to limits and fixtures must land atomically with implementation updates (or a temporary skip-list entry during a multi-PR transition).

Every scalar leaf in `limits.json` must have a corresponding invalid case whose `constraint` is the leaf's dotted path, so every implementation demonstrably rejects values beyond each limit. Structural rules that are not scalar limits may have additional invalid cases. Implementations take their limit values from this file, by direct import or as checked-in generated constants that CI regenerates and diffs (see ADR 0002); the shared invalid-case corpus is what pins cross-language agreement.

Character limits count Unicode code points in every implementation; the corpus includes astral-plane fixtures that pin this.

### Number-input bound wire correction (1.3.0)

`NumberInputElement.min_value` and `max_value` are optional finite numeric
strings; native numeric convenience arguments must be converted before wire
serialization. Compare supplied bounds numerically and reject a minimum greater
than the maximum. Preserve omission, including when the other bound is zero.
The shared string-bound fixture complements the omitted-bound fixture; native
regressions cover numeric construction, invalid/nonfinite values, inversion,
and existing supported parsing APIs.

Evidence checked 2026-10-13: <https://docs.slack.dev/reference/block-kit/block-elements/number-input-element/>
marks both bounds String. The stress run's eight ordinary S10 requests rejected
numeric JSON bounds. Fresh `views.open` accepted conventional string bounds `0` and `100` from all
eight native implementations; no live calls are part of deterministic conformance.
The `decimal_string` coercion metadata describes native convenience inputs,
not an extra Slack field.

Number bound strings use slackblocks' explicit ASCII decimal grammar: `[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?`. Leading/trailing whitespace, hexadecimal, underscores, NaN and Infinity are rejected. This is the library's decimal-input policy, not a claim that Slack's structural `blocks.validate` endpoint rejects those spellings. Coefficients and exponent ranks are compared exactly without allocating zeros proportional to the exponent; original strings are preserved. Thus `0.1000` equals `1e-1`, and `1e309` is a finite decimal string even though it cannot be represented by a binary double. Slack delivery acceptance of unusual magnitudes remains an external gate.

A fresh `views.open` control on 2026-10-13 rejected min-value strings `1e2`, `1e309`, `+10`, `.5`, `0x10`, `1_0`, ` 10 ` and `1.` as invalid numbers while `blocks.validate` accepted the same fields. Therefore shared decimal-grammar conformance is explicitly not a successful-delivery claim for these spellings. Conventional decimal bounds `0` and `100` passed all eight native modal probes. String preservation and numeric convenience source compatibility remain deliberate; no unverified universal magnitude/format limit is imposed.

### Message chart count (SB-006)

The [official data visualization reference](https://docs.slack.dev/reference/block-kit/blocks/data-visualization-block/) states a maximum of two data visualization blocks per message (checked 2026-10-13, reconfirmed 2026-10-21). Enforce `message.data_visualizations.max_items` across the message and attachment blocks after helper expansion, while leaving application metadata opaque. This is a message context rule, not a standalone chart or view rule. Prior live `chat.postMessage` rejected three charts even though `blocks.validate` accepted them; the stricter confirmed delivery rule governs this contract.

### Control search in single static menus (1.13.0)

StaticSelectElement accepts an optional Boolean `show_search_input`. Omission delegates to Slack. Preserve explicit false and true on reads and updates. No date-dependent default is serialized. See [Slack's announcement](https://docs.slack.dev/changelog/2026/12/16/static-select-search-input/).

### Add task icons and optional title hiding (1.14.0)

Standalone and nested [task cards](https://docs.slack.dev/reference/block-kit/blocks/task-card-block/) may include a Slack icon and Boolean hide_title. The title remains required. Preserve both the icon and URL source discriminators when omitting the outer tag in plans.

### Support underline, highlight, client highlight and unlink on rich text and links (1.15.0)

For inline text and links the style keys are bold, italic, strike, code, underline, highlight, client_highlight and unlink. Each accepts a Boolean. Omit unset keys. An explicit false remains present. Mention and emoji restrictions are unchanged.

### Add rich-text citations and five typed sources (1.16.0)

A [citation](https://docs.slack.dev/reference/block-kit/block-elements/citation-element/) is inline in a section or quote, including sections inside lists. Require url, text and details. The details discriminator is citation_type. Require file_id for file, app_name and app_icon_url for external, display_name for web, channel and exact string message_ts for message, and memory_id for memory. Preserve optional numeric index and explicit false flags. Count only display text in table budgets pending confirmation of Slack's counting rule.

### Disabled controls (1.12.0)

On each element with a modeled `disabled` field, omission preserves Slack's enabled default. Preserve explicit false. The optional `disabled_reason` must be a plain-text object of 1–150 Unicode code points and requires `disabled: true`. Report a missing flag as `missing-required` and a false flag with a reason as `invalid-usage`. Never infer the flag. This applies to both feedback choices as a pair. It does not change the separate modal submit setting or an element's placement rules.

### Home chart count (1.11.0)

The [Slack chart reference](https://docs.slack.dev/reference/block-kit/blocks/data-visualization-block/) allows six charts on App Home. Check `home.data_visualizations.max_items` after helper expansion across top-level blocks and layout items, including layouts in containers. Use only modeled block positions. Keep the separate top-level 100-block limit and existing placement rules. Charts remain invalid in modals and as direct container children. See [delivery evidence](evidence/home-chart-limit-20261216.json).

### Button prompts (1.4.0)

`ButtonElement.agent_prompt` is an optional string of at most 4000 Unicode code
points. `agent_prompt_display` is an optional string that requires a supplied
prompt. The dependency uses presence, so an empty display still requires a
prompt. The documented field table sets no nonempty requirement or separate
display length limit; empty strings remain structurally accepted. Native null
optionals omit fields under each implementation's existing convention.

Omitting the display leaves Slack to use the button text; serializers must not
synthesize a display value. Existing button action-ID optionality, URL support,
parents and surfaces remain unchanged. These are payload construction rules,
not a claim about Slackbot availability or live acceptance of boundary values.

The official button reference states that any app may set a prompt, Slackbot
handles it when AI is available to the clicking user, and the app receives
`block_actions` in either case. Applications must acknowledge that interaction
within three seconds. A custom display replaces the collapsed prompt text;
the complete prompt remains expandable. See [official-source evidence](evidence/button-agent-prompt.json).


### Rich-text emoji styling (1.8.0)

Emoji accepts optional boolean bold, italic, strike, highlight, client_highlight,
underline and unlink flags. Explicit false is retained; unsupported flags and
non-booleans are rejected. Existing link code styling remains supported, including
false. Reject styled emoji in preformatted text, including all-false styles.
Keep the existing local behavior for unstyled emoji for compatibility.
Native public constructors and runtime floors remain compatible.
See `evidence/rich-text-styles-20261212.json` for official references and schema probes.


### Rich-text dates (1.9.0)

`RichTextDate` has required integer-second `timestamp` and nonempty `format`, optional nonempty `timezone`, `url` and `fallback`, and eight boolean style flags including `code` and `underline`. Templates and timezone strings are passed to Slack unchanged. Zero and negative timestamps are valid. Dates belong in sections, quotes or list sections, not preformatted text. See `evidence/rich-text-date-20261212.json`.


### Rich-text references (1.10.0)

`RichTextColor`, `RichTextFile` and `RichTextCanvasMessageUnfurl` are section elements also allowed in quotes and list sections. Count file display text toward table and data table content limits, excluding file identifiers and URLs. All strings are nonempty; canvas timestamps remain strings without precision loss. Each accepts the seven emoji style flags, excluding `code`. The inline `file` and existing `FileBlock` wire discriminator are resolved by native type or receiving role, never by field presence. Color spelling is preserved without imposing an undocumented format restriction. See `evidence/rich-text-references-20261212.json` and the executable reference guide. For message timestamp and App Home delivery constraints, see `evidence/rich-text-live-20261212.json`.

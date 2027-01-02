/**
 * Inline and layout factories for Slack rich-text blocks.
 *
 * Build inline elements first, combine them in a section, list, quote, or code
 * block, then pass those layout objects to `richTextBlock`.
 *
 * @module rich-text
 */
import type { RichTextChannelMention, RichTextEmoji as SlackRichTextEmoji } from "@slack/types";
import { createInline, create } from "../internal.js";
import type { FactorySettings, JsonObject, SlackWire } from "../types.js";

/** Inline formatting supported by rich-text text, links, and users. */
export interface RichTextStyle {
  /** Render the inline content in bold. */
  bold?: boolean;
  /** Render the inline content in italics. */
  italic?: boolean;
  /** Render the inline content with a strikethrough. */
  strike?: boolean;
  /** Render the inline content as code. */
  code?: boolean;
}

/** Formatting for text and links, including inline code and underline. */
export type RichTextContentStyle = RichTextStyle & RichTextElementStyle;

/**
 * Creates a styled rich-text text run.
 *
 * @param text - Text content.
 * @param style - Optional inline formatting.
 * @param settings - Per-call validation settings.
 * @returns A validated Slack rich-text `text` element.
 */
export function richText(
  text: string,
  style?: RichTextContentStyle,
  settings: FactorySettings = {},
) {
  return create("text", { text, style }, settings);
}

/** Formatting supported by a rich-text channel mention. */
export interface RichTextChannelStyle extends Pick<RichTextStyle, "bold" | "italic" | "strike"> {
  /** Highlight the channel mention. */
  highlight?: boolean;
  /** Slack client rendering hint. */
  clientHighlight?: boolean;
  /** Render the mention without a channel link. */
  unlink?: boolean;
}

/** SDK-compatible channel payload, including Slack's channel-tab extension. */
export type RichTextChannelWire = SlackWire<Omit<RichTextChannelMention, "style"> & {
  /** Returned channel view_id, or code for the built-in Code tab. */
  tab_id?: string;
  /** Wire-format channel styling. */
  style?: Omit<RichTextChannelStyle, "clientHighlight"> & { client_highlight?: boolean };
}>;

/**
 * Creates a rich-text channel mention.
 *
 * @param channelId - Slack channel identifier.
 * @param style - Optional inline formatting.
 * @param settings - Per-call validation settings.
 * @param tabId - Returned channel view_id, or code for the built-in Code tab.
 * @returns A validated Slack rich-text `channel` element.
 */
export function richTextChannel(
  channelId: string,
  style?: RichTextChannelStyle,
  settings: FactorySettings = {},
  tabId?: string,
): RichTextChannelWire {
  return create("channel", { channelId, style, tabId }, settings) as RichTextChannelWire;
}

/** Formatting accepted by emoji, colors, files and canvas-message unfurls. */
export interface RichTextElementStyle extends RichTextChannelStyle {
  /** Underline the inline content. */
  underline?: boolean;
}

/** Emoji wire payload including Slack's newly documented styling. */
export type RichTextEmojiWire = SlackWire<Omit<SlackRichTextEmoji, "style"> & {
  style?: Omit<RichTextElementStyle, "clientHighlight"> & { client_highlight?: boolean };
}>;

/**
 * Creates a rich-text emoji.
 *
 * @param name - Emoji name without surrounding colons.
 * @param settings - Per-call validation settings.
 * @param skinTone - Optional Slack skin-tone index (1-6).
 * @param style - Optional emoji formatting; explicit false is preserved.
 * @returns A validated Slack rich-text `emoji` element.
 */
export function richTextEmoji(
  name: string,
  settings: FactorySettings = {},
  skinTone?: number,
  style?: RichTextElementStyle,
): RichTextEmojiWire {
  return create("emoji", { name, skinTone, style }, settings) as RichTextEmojiWire;
}

/**
 * Creates a rich-text link.
 *
 * @param input - Destination URL, optional label, safety flag, and formatting.
 * @param settings - Per-call validation settings.
 * @returns A validated Slack rich-text `link` element.
 */
export function richTextLink(
  input: {
    /** Destination URL. */
    url: string;
    /** Optional visible label. Slack displays the URL when omitted. */
    text?: string;
    /** Mark a URL as unsafe when mirroring a Slack-provided payload. */
    unsafe?: boolean;
    /** Optional inline formatting. */
    style?: RichTextContentStyle;
  },
  settings: FactorySettings = {},
) {
  return create("link", input, settings);
}

/**
 * Creates a rich-text user mention.
 *
 * @param userId - Slack user identifier.
 * @param style - Optional inline formatting.
 * @param settings - Per-call validation settings.
 * @returns A validated Slack rich-text `user` element.
 */
export function richTextUser(
  userId: string,
  style?: RichTextStyle,
  settings: FactorySettings = {},
) {
  return create("user", { userId, style }, settings);
}

/**
 * Creates a rich-text user-group mention.
 *
 * @param usergroupId - Slack user-group identifier.
 * @param style - Optional inline formatting.
 * @param settings - Per-call validation settings.
 * @returns A validated Slack rich-text `usergroup` element.
 */
export function richTextUserGroup(
  usergroupId: string,
  style?: RichTextStyle,
  settings: FactorySettings = {},
) {
  return create("usergroup", { usergroupId, style }, settings);
}

/**
 * Creates a paragraph-like rich-text section.
 *
 * @param elements - Inline rich-text elements in display order.
 * @param settings - Per-call validation settings.
 * @returns A validated Slack `rich_text_section` object.
 */
export function richTextSection(
  elements: JsonObject[],
  settings: FactorySettings = {},
) {
  return create("rich_text_section", { elements }, settings);
}

/**
 * Creates an ordered or bulleted rich-text list.
 *
 * @param input - List items, marker style, and optional list layout.
 * @param settings - Per-call validation settings.
 * @returns A validated Slack `rich_text_list` object.
 * @throws MissingRequiredError when `style` is not provided.
 */
export function richTextList(
  input: {
    /** Rich-text section objects used as list items. */
    elements: JsonObject[];
    /** List marker style. */
    style: "bullet" | "ordered";
    /** Nesting depth. */
    indent?: number;
    /** Number of items to skip before numbering an ordered list. Use 2 to start at 3. */
    offset?: number;
    /** Integer border switch. Use 0 to hide the border or 1 to show it. */
    border?: number;
  },
  settings: FactorySettings = {},
) {
  return create("rich_text_list", input, settings);
}

/**
 * Creates a preformatted rich-text code block.
 *
 * @param elements - Inline rich-text elements displayed as code.
 * @param options - Integer border switch. Use 0 to hide the border or 1 to show it.
 * @param settings - Per-call validation settings.
 * @returns A validated Slack `rich_text_preformatted` object.
 */
export function richTextCodeBlock(
  elements: JsonObject[],
  options: {
    /** Integer border switch. Use 0 to hide the border or 1 to show it. */
    border?: number;
  } = {},
  settings: FactorySettings = {},
) {
  return create("rich_text_preformatted", { elements, ...options }, settings);
}

/**
 * Creates a rich-text block quote.
 *
 * @param elements - Inline rich-text elements displayed in the quote.
 * @param options - Integer border switch. Use 0 to hide the border or 1 to show it.
 * @param settings - Per-call validation settings.
 * @returns A validated Slack `rich_text_quote` object.
 */
export function richTextQuote(
  elements: JsonObject[],
  options: {
    /** Integer border switch. Use 0 to hide the border or 1 to show it. */
    border?: number;
  } = {},
  settings: FactorySettings = {},
) {
  return create("rich_text_quote", { elements, ...options }, settings);
}

/** Date formatting extends the new inline style flags with code. */
export interface RichTextDateStyle extends RichTextElementStyle {
  /** Render the date as inline code. */
  code?: boolean;
}
/** Inputs for Slack-rendered rich-text dates. */
export interface RichTextDateInput {
  /** Unix timestamp in whole seconds, including zero and negative values. */
  timestamp: number;
  /** Nonempty Slack token template, preserved verbatim. */
  format: string;
  /** Nonempty timezone passed to Slack without local conversion. */
  timezone?: string;
  /** Nonempty optional link target. */
  url?: string;
  /** Nonempty optional fallback text. */
  fallback?: string;
  /** Date style; explicit false is preserved. */
  style?: RichTextDateStyle;
}
/** Wire payload for a rich-text date, including snake_case style keys. */
export type RichTextDateWire = SlackWire<Omit<RichTextDateInput, "style"> & {
  /** Slack date discriminator. */
  type: "date";
  /** Wire-format date style. */
  style?: Omit<RichTextDateStyle, "clientHighlight"> & { client_highlight?: boolean };
}>;
/**
 * Creates a date that Slack renders from a timestamp and template.
 * @param input - Required timestamp and format plus optional display fields.
 * @param settings - Per-call validation settings.
 * @returns A validated rich-text date payload.
 */
export function richTextDate(input: RichTextDateInput, settings: FactorySettings = {}): RichTextDateWire {
  return create("date", { ...input }, settings) as RichTextDateWire;
}

/** A color swatch inside a rich-text section, quote or list item. Supply a hexadecimal color string; the original spelling is preserved. */
export interface RichTextColorInput {
  /** Sets the nonempty color value unchanged. Slack documents hexadecimal values without specifying a required length or prefix. */
  value: string;
  /** Optional inline style, preserving false flags. */
  style?: RichTextElementStyle;
}
/** Wire payload for color, including snake_case keys. */
export type RichTextColorWire = SlackWire<Omit<RichTextColorInput, "style"> & {
  /** Slack wire discriminator. */
  type: "color";
  /** Wire-format inline styling. */
  style?: Omit<RichTextElementStyle, "clientHighlight"> & {client_highlight?: boolean};
}>;
/**
 * A color swatch inside a rich-text section, quote or list item. Supply a hexadecimal color string; the original spelling is preserved.
 * @param input - Required identity fields and optional display/style values.
 * @param settings - Per-call validation settings.
 * @returns A validated native inline element payload.
 */
export function richTextColor(input: RichTextColorInput, settings: FactorySettings = {}): RichTextColorWire {
  return createInline("color", {...input}, settings) as RichTextColorWire;
}

/** An inline Slack file reference inside a rich-text section, quote or list item. This is distinct from the existing remote file block. */
export interface RichTextFileInput {
  /** Sets the nonempty Slack file identifier without changing its spelling. */
  fileId: string;
  /** Sets optional nonempty display text. */
  text?: string;
  /** Sets an optional nonempty file URL. */
  url?: string;
  /** Sets the optional skill invocation flag, preserving explicit false. */
  isSkillInvocation?: boolean;
  /** Optional inline style, preserving false flags. */
  style?: RichTextElementStyle;
}
/** Wire payload for file, including snake_case keys. */
export type RichTextFileWire = SlackWire<Pick<RichTextFileInput, "text" | "url"> & {
  /** Slack wire discriminator. */
  type: "file";
  /** Slack file identifier. */
  file_id: string;
  /** Whether this file reference invokes a skill. */
  is_skill_invocation?: boolean;
  /** Wire-format inline styling. */
  style?: Omit<RichTextElementStyle, "clientHighlight"> & {client_highlight?: boolean};
}>;
/**
 * An inline Slack file reference inside a rich-text section, quote or list item. This is distinct from the existing remote file block.
 * @param input - Required identity fields and optional display/style values.
 * @param settings - Per-call validation settings.
 * @returns A validated native inline element payload.
 */
export function richTextFile(input: RichTextFileInput, settings: FactorySettings = {}): RichTextFileWire {
  return createInline("file", {...input}, settings) as RichTextFileWire;
}

/** A canvas message reference inside a rich-text section, quote or list item. The timestamp remains a string, preserving every fractional digit. */
export interface RichTextCanvasMessageUnfurlInput {
  /** Sets the nonempty root message timestamp verbatim as a string, never as a floating-point number. */
  rootMessageTs: string;
  /** Sets the nonempty root message channel identifier. */
  rootMessageChannel: string;
  /** Optional inline style, preserving false flags. */
  style?: RichTextElementStyle;
}
/** Wire payload for canvas_message_unfurl, including snake_case keys. */
export type RichTextCanvasMessageUnfurlWire = SlackWire<{
  /** Slack wire discriminator. */
  type: "canvas_message_unfurl";
  /** Unmodified root message timestamp, including fractional digits. */
  root_message_ts: string;
  /** Channel containing the root message. */
  root_message_channel: string;
  /** Wire-format inline styling. */
  style?: Omit<RichTextElementStyle, "clientHighlight"> & {client_highlight?: boolean};
}>;
/**
 * A canvas message reference inside a rich-text section, quote or list item. The timestamp remains a string, preserving every fractional digit.
 * @param input - Required identity fields and optional display/style values.
 * @param settings - Per-call validation settings.
 * @returns A validated native inline element payload.
 */
export function richTextCanvasMessageUnfurl(input: RichTextCanvasMessageUnfurlInput, settings: FactorySettings = {}): RichTextCanvasMessageUnfurlWire {
  return createInline("canvas_message_unfurl", {...input}, settings) as RichTextCanvasMessageUnfurlWire;
}

/** Source-specific metadata for inline citations. */
export type CitationDetailsInput =
  | { citationType: "file"; fileId: string; descriptor?: string; }
  | { citationType: "external"; appName: string; appIconUrl: string; }
  | { citationType: "web"; displayName: string; title?: string; snippet?: string; }
  | { citationType: "message"; channel: string; messageTs: string; }
  | { citationType: "memory"; memoryId: string; };

/** Source-specific metadata for inline citations. */
export type CitationDetailsWire =
  | { citation_type: "file"; file_id: string; descriptor?: string; }
  | { citation_type: "external"; app_name: string; app_icon_url: string; }
  | { citation_type: "web"; display_name: string; title?: string; snippet?: string; }
  | { citation_type: "message"; channel: string; message_ts: string; }
  | { citation_type: "memory"; memory_id: string; };

/** An inline citation. Omitting index leaves numbering unspecified. */
export interface RichTextCitationInput {
  /** Link to the source. */
  url: string;
  /** Visible label. */
  text: string;
  /** One typed source. */
  details: CitationDetailsInput;
  /** Optional finite number. */
  index?: number;
  /** Whether this was generated by a language model. */
  fromLlm?: boolean;
  /** Whether the source is a Slack URL. */
  isSlackUrl?: boolean;
}

/** Wire payload for a citation. */
export type RichTextCitationWire = SlackWire<{
  type: "citation";
  url: string;
  text: string;
  details: CitationDetailsWire;
  index?: number;
  from_llm?: boolean;
  is_slack_url?: boolean;
}>;

/**
 * Cite a file, app, website, message or memory in a rich-text section or quote.
 * Message timestamps are exact strings and optional flags preserve false.
 * @param input - Source URL, label, details and optional index or flags.
 * @param settings - Per-call validation settings.
 * @returns A checked inline citation with snake_case wire keys.
 */
export function richTextCitation(input: RichTextCitationInput, settings: FactorySettings = {}): RichTextCitationWire {
  return createInline("citation", { ...input }, settings) as RichTextCitationWire;
}

import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { expect, it } from "vitest";
import { RichTextCitation, assertValid, richTextCitation } from "../src/index.js";

it("executes the literal rich text citations guide and compares its JSON", () => {
  const source = readFileSync(new URL("../../docs/docs/usage/rich-text-citations.mdx", import.meta.url), "utf8");
  const code = source.match(/```typescript\n([\s\S]*?)\n```/)?.[1];
  const expected = source.match(/```json\n([\s\S]*?)\n```/)?.[1];
  assert.ok(code && expected, "missing the TypeScript control example or its expected JSON");
  const output: string[] = [];
  new Function("RichTextCitation", "console", code.replace(/^import .*;$/m, ""))(RichTextCitation, {
    log: (value: string) => output.push(value),
  });
  expect(output.map(value => JSON.parse(value))).toEqual([JSON.parse(expected)]);
});

it("checks every required field against its own source discriminator", () => {
  const base = {type: "citation", url: "https://example.com", text: "Source"};
  for (const details of [
    {citation_type: "file", file_id: "F123"},
    {citation_type: "web", display_name: "Docs"},
    {citation_type: "external", app_name: "Docs", app_icon_url: "https://example.com/icon"},
    {citation_type: "message", channel: "C123", message_ts: "1700000000.000010"},
    {citation_type: "memory", memory_id: "M123"},
  ]) {
    const valid = {...base, details};
    expect(() => assertValid(valid)).not.toThrow();
    for (const key of Object.keys(details)) {
      const partial = Object.fromEntries(Object.entries(details).filter(([k]) => k !== key));
      expect(() => assertValid({...base, details: partial})).toThrow();
    }
    for (const bad of [{...details, type: "file"}, {...details, citation_type: "unknown"}]) {
      expect(() => assertValid({...base, details: bad})).toThrow();
    }
  }
});

it("checks optional flags, index, and allowed parents", () => {
  const citation = richTextCitation({url: "https://example.com", text: "Source",
    details: {citationType: "web", displayName: "Docs"}});
  for (const index of [true, "1", NaN, Infinity]) {
    expect(() => assertValid({...citation, index})).toThrow();
  }
  for (const key of ["is_slack_url", "from_llm"]) {
    expect(() => assertValid({...citation, [key]: 0})).toThrow();
  }
  expect(() => assertValid({type: "section", text: {type: "plain_text", text: "Source"}, accessory: citation})).toThrow();
  expect(() => assertValid({type: "home", blocks: [citation]})).toThrow();
  for (const type of ["rich_text_list", "rich_text_preformatted", "rich_text"]) {
    expect(() => assertValid({type, style: "bullet", elements: [citation]})).toThrow();
  }
  for (const type of ["rich_text_section", "rich_text_quote"]) {
    expect(() => assertValid({type, elements: [citation]})).not.toThrow();
  }
});

it("rejects fields from a different citation source but preserves extension fields", () => {
  const details = {citation_type: "web", display_name: "Docs", title: "Reference", future_field: "value"};
  const citation = {type: "citation", url: "https://example.com", text: "Source", details, index: 0.5};
  expect(() => assertValid(citation)).not.toThrow();
  for (const extra of [{type: null}, {file_id: "F123"}, {descriptor: "File"}]) {
    expect(() => assertValid({...citation, details: {...details, ...extra}})).toThrow();
  }
});

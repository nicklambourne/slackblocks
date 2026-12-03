import { readFileSync } from "node:fs";
import { expect, it } from "vitest";
import { RichTextChannel, TypeMismatchError, LengthError, assertValid } from "../src/index.js";
import { richTextChannel } from "../src/legacy/rich-text.js";
it("preserves tab links through fluent and legacy APIs with SDK-compatible types", () => {
  const channel = RichTextChannel().id("C0261C65XNY").tabId("code").build();
  expect(channel).toEqual(richTextChannel("C0261C65XNY", undefined, {}, "code"));
  expect(RichTextChannel().id("C0261C65XNY").build()).not.toHaveProperty("tab_id");
  expect(RichTextChannel().id("C0261C65XNY").tabId("x".repeat(3001)).build().tab_id).toHaveLength(3001);
});
it("rejects empty and untyped tab IDs", () => {
  expect(() => RichTextChannel().id("C0261C65XNY").tabId("").build()).toThrow(LengthError);
  for (const tab_id of [null, false, 7, [], {}]) {
    expect(() => assertValid({ type: "channel", channel_id: "C0261C65XNY", tab_id })).toThrow(TypeMismatchError);
  }
});

it("executes the documented native channel-tab example", () => {
  const source = readFileSync(new URL("../../docs/docs/usage/channel-tabs.mdx", import.meta.url), "utf8");
  const snippet = source.match(/```typescript\n([\s\S]*?)```/)?.[1];
  expect(snippet).toBeDefined();
  const outputs: string[] = [];
  new Function("RichTextChannel", "console", snippet!.replace(/^import .*;$/m, ""))(RichTextChannel, { log: (value: string) => outputs.push(value) });
  expect(outputs.map(value => JSON.parse(value))).toEqual([{ type: "channel", channel_id: "C0261C65XNY", tab_id: "code" }]);
});


it("preserves channel-specific styles and typed tab IDs", () => {
  const channel = RichTextChannel().id("C_TEST").tabId("code")
    .style({ bold: true, highlight: false, clientHighlight: false, unlink: false }).build();
  const sdk: import("@slack/types").RichTextChannelMention = channel;
  const tabId: string | undefined = channel.tab_id;
  expect(sdk).toEqual(richTextChannel("C_TEST", { bold: true, highlight: false, clientHighlight: false, unlink: false }, {}, "code"));
  expect(tabId).toBe("code");
  expect(channel.style).toEqual({ bold: true, highlight: false, client_highlight: false, unlink: false });
  if (false) {
    // @ts-expect-error channel mentions do not support inline code formatting.
    RichTextChannel().id("C_TEST").style({ code: true });
  }
});

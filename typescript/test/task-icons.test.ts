import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { expect, it } from "vitest";
import { TaskCardBlock, TypeMismatchError, assertValid, slackIcon, urlSource } from "../src/index.js";

it("executes the literal task icons guide and compares its JSON", () => {
  const source = readFileSync(new URL("../../docs/docs/usage/task-icons.mdx", import.meta.url), "utf8");
  const code = source.match(/```typescript\n([\s\S]*?)\n```/)?.[1];
  const expected = source.match(/```json\n([\s\S]*?)\n```/)?.[1];
  assert.ok(code && expected, "missing the TypeScript control example or its expected JSON");
  const output: string[] = [];
  new Function("TaskCardBlock", "slackIcon", "urlSource", "console", code.replace(/^import .*;$/m, ""))(TaskCardBlock, slackIcon, urlSource, {
    log: (value: string) => output.push(value),
  });
  expect(output.map(value => JSON.parse(value))).toEqual([JSON.parse(expected)]);
});

it("checks named icons and URL sources on standalone and nested tasks", () => {
  const task = { task_id: "read", title: "Read", status: "complete", hide_title: false };
  for (const fields of [
    { icon: { type: "icon", name: "not-a-slack-icon" } },
    { icon: { type: "icon", name: 1 } },
    { sources: { type: "url", url: "https://example.com", text: "Docs" } },
    { sources: [{ type: "url", url: false, text: "Docs" }] },
    { sources: [{ type: "image", alt_text: "Docs", image_url: "https://example.com" }] },
  ]) {
    const value = { ...task, ...fields };
    expect(() => assertValid({ type: "task_card", ...value })).toThrow(TypeMismatchError);
    expect(() => assertValid({ type: "plan", title: "Plan", tasks: [value] })).toThrow(TypeMismatchError);
  }
});

import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { expect, it } from "vitest";
import { TaskCardBlock, slackIcon, urlSource } from "../src/index.js";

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

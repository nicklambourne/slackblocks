import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { expect, it } from "vitest";
import { Button, button, assertValid, TypeMismatchError } from "../src/index.js";

it("executes the literal disabled control guide and compares its JSON", () => {
  const source = readFileSync(new URL("../../docs/docs/usage/disabled-controls.mdx", import.meta.url), "utf8");
  const code = source.match(/```typescript\n([\s\S]*?)\n```/)?.[1];
  const expected = source.match(/```json\n([\s\S]*?)\n```/)?.[1];
  assert.ok(code && expected, "missing the TypeScript control example or its expected JSON");
  const output: string[] = [];
  new Function("Button", "console", code.replace(/^import .*;$/m, ""))(Button, {
    log: (value: string) => output.push(value),
  });
  expect(output.map(value => JSON.parse(value))).toEqual([JSON.parse(expected)]);
});

it("rejects malformed control wire fields and preserves explicit false", () => {
  const base = button({ text: "Approve", disabled: false });
  expect(base.disabled).toBe(false);
  expect(button({ text: "Approve" })).not.toHaveProperty("disabled");
  expect(() => assertValid({ ...base, disabled: 1 })).toThrow(TypeMismatchError);
  for (const reason of ["Pending", { type: "mrkdwn", text: "Pending" }]) {
    expect(() => assertValid({ ...base, disabled: true, disabled_reason: reason })).toThrow(TypeMismatchError);
  }
});

it("checks the text options on a disabled reason", () => {
  const base = button({ text: "Approve", disabled: true });
  const reason = { type: "plain_text", text: "Waiting" };
  for (const emoji of [true, false]) {
    expect(() => assertValid({ ...base, disabled_reason: { ...reason, emoji } })).not.toThrow();
  }
  for (const invalid of [{ emoji: "false" }, { verbatim: false }]) {
    expect(() => assertValid({ ...base, disabled_reason: { ...reason, ...invalid } })).toThrow(TypeMismatchError);
  }
});

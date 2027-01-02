import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { expect, it } from "vitest";
import { assertValid, TypeMismatchError, staticSelect, StaticSelect, option, optionGroup, MissingRequiredError } from "../src/index.js";

it("executes the literal static search guide and compares its JSON", () => {
  const source = readFileSync(new URL("../../docs/docs/usage/static-search.mdx", import.meta.url), "utf8");
  const code = source.match(/```typescript\n([\s\S]*?)\n```/)?.[1];
  const expected = source.match(/```json\n([\s\S]*?)\n```/)?.[1];
  assert.ok(code && expected, "missing the TypeScript control example or its expected JSON");
  const output: string[] = [];
  new Function("StaticSelect", "option", "console", code.replace(/^import .*;$/m, ""))(StaticSelect, option, {
    log: (value: string) => output.push(value),
  });
  expect(output.map(value => JSON.parse(value))).toEqual([JSON.parse(expected)]);
});

it("round-trips all search and disabled states without forcing defaults", () => {
  const choice = option({ text: "A", value: "a" });
  for (const search of [undefined, true, false]) {
    for (const state of [{}, { disabled: false }, { disabled: true }, { disabled: true, disabledReason: "Pending" }]) {
      const value = staticSelect({ options: [choice], initialOption: choice, ...state,
        ...(search === undefined ? {} : {showSearchInput: search}) });
      if (search === undefined) expect(value).not.toHaveProperty("show_search_input");
      else expect(value).toHaveProperty("show_search_input", search);
      expect(() => assertValid(JSON.parse(JSON.stringify(value)))).not.toThrow();
      expect(() => assertValid({ ...value, show_search_input: 1 })).toThrow(TypeMismatchError);
    }
  }
});

it("keeps the selected option in a searchable group", () => {
  const choice = option({ text: "A", value: "a" });
  const group = optionGroup({ label: "First", options: [choice] });
  const input = { optionGroups: [group], showSearchInput: true };
  expect(staticSelect({ ...input, initialOption: choice }).initial_option).toEqual(choice);
  expect(() => staticSelect({ ...input, initialOption: group })).toThrow(MissingRequiredError);
});

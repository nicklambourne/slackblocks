import { expect, it } from "vitest";
import type { JsonObject } from "../src/types.js";
import { assertValid, TypeMismatchError } from "../src/index.js";

const text = {type: "text", text: "item"};
const list = {type: "rich_text_list", elements: [{type: "rich_text_section", elements: [text]}], style: "ordered"};

it("requires whole numbers for list settings and rich text borders", () => {
  const cases: [JsonObject, string][] = [
    [list, "indent"], [list, "offset"], [list, "border"],
    [{type: "rich_text_quote", elements: [text]}, "border"],
    [{type: "rich_text_preformatted", elements: [text]}, "border"],
  ];
  for (const [object, field] of cases) {
    for (const value of [0, 1]) expect(() => assertValid({...object, [field]: value})).not.toThrow();
    for (const value of [0.5, true, "1", null]) {
      expect(() => assertValid({...object, [field]: value})).toThrow(TypeMismatchError);
    }
  }
  expect(() => assertValid({...list, style: "numbered"})).toThrow(TypeMismatchError);
});

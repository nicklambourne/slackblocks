import {expect, it} from "vitest";
import {ColumnSettings, RawText, TableBlock, TypeMismatchError, tableBlock} from "../src/index.js";
it("retains skipped positions through the fluent API and array overload", () => {
  const settings = ColumnSettings().align("right");
  for (const table of [TableBlock().rows([RawText().text("A")]).columnSettings(null, settings, null), TableBlock().rows([RawText().text("A")]).columnSettings([null, settings, null])]) {
    expect(table.build().column_settings).toEqual([{}, {align: "right"}, {}]);
  }
});
it.each([false, 1, "right", {align: ["right"]}, {align: "invalid"}, {is_wrapped: 1}])("rejects invalid non-null settings: %j", setting => {
  expect(() => tableBlock({rows: [[{type: "raw_text", text: "A"}]], columnSettings: [null, setting as never]})).toThrow(TypeMismatchError);
});

it("normalizes native null slots without changing explicit false or the source list", () => {
  const settings = [null, {align: "right", isWrapped: false}, null, {}, null];
  const table = tableBlock({rows: [[{type: "raw_text", text: "A"}]], columnSettings: settings});
  expect(table.column_settings).toEqual([{}, {align: "right", is_wrapped: false}, {}, {}, {}]);
  expect(settings).toEqual([null, {align: "right", isWrapped: false}, null, {}, null]);
  expect(tableBlock({rows: [[{type: "raw_text", text: "A"}]]})).not.toHaveProperty("column_settings");
  expect(() => tableBlock({rows: [[{type: "raw_text", text: "A"}]], columnSettings: Array(21).fill(null)})).toThrow();
});

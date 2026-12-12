import { expect, it } from "vitest";
import {
  assertValid, FileBlock, LengthError, MissingRequiredError, RichTextBlock,
  RichTextCanvasMessageUnfurl, RichTextColor, RichTextFile, RichTextSection,
  TableBlock, TypeMismatchError,
} from "../src/index.js";

it("counts displayed file text in code points, ignoring its metadata", () => {
  function table(count: number) {
    const file = RichTextFile().fileId("F12345678").text("😀".repeat(count)).url("https://example.com").build();
    const cell = RichTextBlock().elements(RichTextSection().elements(file)).build();
    return TableBlock().rows([cell]).build();
  }
  expect(() => table(10_000)).not.toThrow();
  expect(() => table(10_001)).toThrow(LengthError);
});

it("disambiguates file by parent and preserves legacy file blocks", () => {
  const inline = RichTextFile().fileId("F12345678").isSkillInvocation(false).build();
  expect(inline).toEqual({ type: "file", file_id: "F12345678", is_skill_invocation: false });
  assertValid(RichTextSection().elements([inline]).build());

  const remote = FileBlock().externalId("legacy").build();
  expect(remote).toEqual({ type: "file", source: "remote", external_id: "legacy" });
  expect(() => assertValid({ type: "rich_text_section", elements: [remote] })).toThrow(MissingRequiredError);
  expect(() => assertValid(inline)).toThrow(MissingRequiredError);
  const invalid = { ...inline, is_skill_invocation: "false" };
  expect(() => assertValid({ type: "rich_text_section", elements: [invalid] })).toThrow(TypeMismatchError);
});

it("preserves the exact canvas timestamp and exposes only wire keys", () => {
  const ts = "1.12345678901234567890";
  const canvas = RichTextCanvasMessageUnfurl().rootMessageTs(ts).rootMessageChannel("C12345678").build();
  const channel: string = canvas.root_message_channel;
  expect(channel).toBe("C12345678");
  expect(canvas.root_message_ts).toBe(ts);
  // @ts-expect-error Only snake_case wire properties are guaranteed on built objects.
  const camelCase: string = canvas.rootMessageTs;
  expect(camelCase).toBeUndefined();
});

it("rejects unsupported false flags and misplaced inline references", () => {
  const elements = [
    RichTextColor().value("#abc").build(),
    RichTextFile().fileId("F12345678").build(),
    RichTextCanvasMessageUnfurl().rootMessageTs("1.1").rootMessageChannel("C12345678").build(),
  ];
  for (const element of elements) {
    const styled = { ...element, style: { code: false } };
    expect(() => assertValid({ type: "rich_text_section", elements: [styled] })).toThrow(TypeMismatchError);
    for (const type of ["rich_text_preformatted", "rich_text", "rich_text_list"]) {
      expect(() => assertValid({ type, style: "bullet", elements: [element] })).toThrow(TypeMismatchError);
    }
  }
});

import { readFileSync } from "node:fs";
import { expect, it } from "vitest";
import { RichTextSection, RichTextColor, RichTextFile, RichTextCanvasMessageUnfurl, RichTextDate, RichTextEmoji, richTextEmoji, richTextLink, assertValid, TypeMismatchError } from "../src/index.js";
it("rejects styled emoji in preformatted text but preserves legacy unstyled values", () => {
  const code = { type: "rich_text_preformatted", elements: [richTextEmoji("wave")] };
  expect(() => assertValid(code)).not.toThrow();
  const styled = RichTextEmoji().name("wave").style({ underline: false }).build();
  for (const type of ["rich_text_preformatted", "rich_text", "rich_text_list"]) {
    expect(() => assertValid({ type, style: "bullet", elements: [styled] })).toThrow(TypeMismatchError);
  }
});

it("retains legacy arguments and carries styled emoji through both native APIs", () => {
  expect(richTextEmoji("wave", {}, 2)).toEqual({type:"emoji",name:"wave",skin_tone:2});
  const value=RichTextEmoji().name("wave").skinTone(2).style({underline:true,clientHighlight:false,unlink:false}).build();
  expect(value).toEqual(richTextEmoji("wave", {}, 2, {underline:true,clientHighlight:false,unlink:false}));
  const underline: boolean | undefined = value.style?.underline;
  const sdk: import("@slack/types").RichTextEmoji = value;
  expect(underline).toBe(true);
  expect(sdk.style).toBeDefined();
  expect(richTextLink({url:"https://example.com",style:{code:false}}).style).toEqual({code:false});
});
it("rejects unknown flags and wrong scalar types, including false unsupported flags", () => {
  for(const style of [{code:false},{unknown:false},{underline:"true"},false,[]])
    expect(()=>assertValid({type:"emoji",name:"wave",style})).toThrow(TypeMismatchError);
});
// Negative type contract; never executed.
function unsupportedStyle() {
  // @ts-expect-error Emoji has no code flag.
  richTextEmoji("wave", {}, undefined, {code:false});
}
void unsupportedStyle;

it("executes the literal style guide and compares its JSON", () => {
  const source=readFileSync(new URL("../../docs/docs/usage/rich-text-styles.mdx",import.meta.url),"utf8");
  const code=source.match(/\x60\x60\x60typescript\n([\s\S]*?)\n\x60\x60\x60/)![1]!;
  const expected=JSON.parse(source.match(/\x60\x60\x60json\n([\s\S]*?)\n\x60\x60\x60/)![1]!);
  const output:string[]=[];
  new Function("RichTextEmoji","console",code.replace(/^import .*;$/m,""))(RichTextEmoji,{log:(value:string)=>output.push(value)});
  expect(output.map(value=>JSON.parse(value))).toEqual([expected]);
});

it("executes the literal date guide and compares its JSON", () => {
  const source=readFileSync(new URL("../../docs/docs/usage/rich-text-dates.mdx",import.meta.url),"utf8");
  const code=source.match(/\x60\x60\x60typescript\n([\s\S]*?)\n\x60\x60\x60/)![1]!;
  const expected=JSON.parse(source.match(/\x60\x60\x60json\n([\s\S]*?)\n\x60\x60\x60/)![1]!);
  const output:string[]=[];
  new Function("RichTextDate","console",code.replace(/^import .*;$/m,""))(RichTextDate,{log:(value:string)=>output.push(value)});
  expect(output.map(value=>JSON.parse(value))).toEqual([expected]);
});

it("executes the literal reference guide and compares its JSON", () => {
  const source=readFileSync(new URL("../../docs/docs/usage/rich-text-references.mdx",import.meta.url),"utf8");
  const code=source.match(/\x60\x60\x60typescript\n([\s\S]*?)\n\x60\x60\x60/)![1]!;
  const expected=JSON.parse(source.match(/\x60\x60\x60json\n([\s\S]*?)\n\x60\x60\x60/)![1]!);
  const output:string[]=[];
  new Function("RichTextSection","RichTextColor","RichTextFile","RichTextCanvasMessageUnfurl","console",code.replace(/^import .*;$/m,""))(RichTextSection,RichTextColor,RichTextFile,RichTextCanvasMessageUnfurl,{log:(value:string)=>output.push(value)});
  expect(output.map(value=>JSON.parse(value))).toEqual([expected]);
});

it("accepts link underlining and keeps the mention restriction", () => {
  expect(() => assertValid({type:"link",url:"https://example.com",style:{underline:false}})).not.toThrow();
  expect(() => assertValid({type:"user",user_id:"U123",style:{underline:false}})).toThrow(TypeMismatchError);
});

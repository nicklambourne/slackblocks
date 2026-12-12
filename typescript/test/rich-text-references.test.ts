import {it,expect} from "vitest";
import {RichTextColor,RichTextFile,RichTextCanvasMessageUnfurl,RichTextSection,FileBlock,assertValid,TypeMismatchError,MissingRequiredError} from "../src/index.js";
it("disambiguates file by parent and preserves legacy file blocks",()=>{
 const inline=RichTextFile().fileId("F12345678").isSkillInvocation(false).build();
 expect(inline).toEqual({type:"file",file_id:"F12345678",is_skill_invocation:false});
 assertValid(RichTextSection().elements([inline]).build());
 expect(FileBlock().externalId("legacy").build()).toEqual({type:"file",source:"remote",external_id:"legacy"});
 expect(()=>assertValid({type:"rich_text_section",elements:[{type:"file",external_id:"legacy",source:"remote"}]})).toThrow(MissingRequiredError);
 expect(()=>assertValid({type:"file",file_id:"F12345678"})).toThrow(MissingRequiredError);
 expect(()=>assertValid({type:"rich_text_section",elements:[{type:"file",file_id:"F12345678",is_skill_invocation:"false"}]})).toThrow(TypeMismatchError);
});
it("preserves canvas precision and rejects unsupported false styles",()=>{
 const ts="1.12345678901234567890";
 const canvas=RichTextCanvasMessageUnfurl().rootMessageTs(ts).rootMessageChannel("C12345678").build();
 expect(canvas.root_message_ts).toBe(ts);
 for(const element of [RichTextColor().value("#abc").build(),RichTextFile().fileId("F12345678").build(),canvas]){
  expect(()=>assertValid({type:"rich_text_section",elements:[{...element,style:{code:false}}]})).toThrow(TypeMismatchError);
  expect(()=>assertValid({type:"rich_text_preformatted",elements:[element]})).toThrow(TypeMismatchError);
 }
});

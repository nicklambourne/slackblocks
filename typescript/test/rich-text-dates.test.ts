import {expect,it} from "vitest";
import {RichTextDate,richTextDate,assertValid,TypeMismatchError} from "../src/index.js";
it("rejects noninteger timestamps and invalid styles at checked ingress",()=>{
 for(const timestamp of [true,false,1.5,"0",null,Infinity,NaN]) expect(()=>assertValid({type:"date",timestamp,format:"{date_short}"})).toThrow();
 for(const style of [{unknown:false},{code:"false"},[]]) expect(()=>assertValid({type:"date",timestamp:0,format:"x",style})).toThrow(TypeMismatchError);
});
it("rejects unsafe seconds and dates without an inline parent", () => {
  for (const timestamp of [Number.MAX_SAFE_INTEGER + 1, Number.MIN_SAFE_INTEGER - 1]) {
    expect(() => richTextDate({ timestamp, format: "{date_short}" })).toThrow(TypeMismatchError);
  }
  const date = richTextDate({ timestamp: 0, format: "{date_short}" });
  for (const type of ["rich_text", "rich_text_list", "rich_text_preformatted"]) {
    expect(() => assertValid({ type, style: "bullet", elements: [date] })).toThrow(TypeMismatchError);
  }
});
it("keeps templates, timezone hints, zero, negative seconds and false intact",()=>{
 for(const timestamp of [0,-1,Number.MAX_SAFE_INTEGER]) {
  const date=RichTextDate().timestamp(timestamp).format("literal {date_long}").timezone("Future/Zone").style({code:false,underline:false}).build();
  expect(date).toEqual(richTextDate({timestamp,format:"literal {date_long}",timezone:"Future/Zone",style:{code:false,underline:false}}));
 }
});
function invalidTimestampType(){
 // @ts-expect-error Dates require numeric seconds.
 richTextDate({timestamp:"0",format:"x"});
}
void invalidTimestampType;

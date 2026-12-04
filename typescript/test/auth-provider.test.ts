import { readFileSync } from "node:fs";
import { expect, it } from "vitest";
import { AuthProviderBlock, DividerBlock, assertValid, TypeMismatchError, MissingRequiredError } from "../src/index.js";
import { authProviderBlock, richTextBlock } from "../src/legacy/index.js";
it("preserves false and native fallback builders", () => {
 const provider = AuthProviderBlock().value("github").name("GitHub").isConnected(false).fallback(DividerBlock()).build();
 expect(provider.is_connected).toBe(false);
 expect(provider.fallback).toEqual([{type:"divider"}]);
 expect(provider).not.toHaveProperty("connected_identity");
});
it("rejects missing or untyped connection states and invalid fallback roles", () => {
 const base = {type:"auth_provider",value:"github",name:{type:"plain_text",text:"GitHub"}};
 expect(() => assertValid(base)).toThrow(MissingRequiredError);
 for (const is_connected of [null,"false",0,[],{}]) expect(() => assertValid({...base,is_connected})).toThrow(TypeMismatchError);
 for (const type of ["auth_provider","alert","markdown","actions","rich_text"]) expect(() => assertValid({...base,is_connected:false,fallback:[{type}]})).toThrow(TypeMismatchError);
});
it("executes the auth-provider documentation example", () => {
 const source = readFileSync(new URL("../../docs/docs/usage/auth-provider.mdx",import.meta.url),"utf8");
 const snippet = source.match(/```typescript\n([\s\S]*?)```/)?.[1];
 expect(snippet).toBeDefined();
 const outputs: string[]=[];
 new Function("AuthProviderBlock","console",snippet!.replace(/^import .*;$/m,""))(AuthProviderBlock,{log:(s:string)=>outputs.push(s)});
 expect(JSON.parse(outputs[0]!)).toMatchObject({type:"auth_provider",value:"github",is_connected:false});
});

// Native fallback roles differ from layout fallbacks; this must fail tsc.
function rejectedAuthFallback() {
 // @ts-expect-error rich text is not an auth-provider fallback
 authProviderBlock({value:"github",name:"GitHub",isConnected:false,fallback:[richTextBlock({elements:[]})]});
}
void rejectedAuthFallback;

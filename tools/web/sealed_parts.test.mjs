// Run with node --test tools/web/sealed_parts.test.mjs. No network, inbox, or live keys.
import test from "node:test";
import assert from "node:assert/strict";
import {createHash,webcrypto} from "node:crypto";
import {readFileSync} from "node:fs";
import vm from "node:vm";

const script = new vm.Script(readFileSync(new URL("./sealed_parts.js",import.meta.url),"utf8"));
const host="https://static.example.test";
const sha=data=>createHash("sha256").update(data).digest("hex");

async function fixtures() {
  const state={allowed:true,quota:1e9,cache:new Map(),requests:[],opens:0};
  const raw=webcrypto.getRandomValues(new Uint8Array(32));
  const key=await webcrypto.subtle.importKey("raw",raw,"AES-GCM",false,["encrypt"]);
  const plain=Buffer.from("a small packet");
  const spec={key:sha(plain),size:plain.length};
  const iv=webcrypto.getRandomValues(new Uint8Array(12));
  const encrypted=await webcrypto.subtle.encrypt({
    name:"AES-GCM",iv,additionalData:new TextEncoder().encode("sealed-v1:"+spec.key)
  },key,plain);
  const packet=Buffer.concat([iv,Buffer.from(encrypted)]);
  const url=host+"/f/"+sha(packet)+".bin";
  const files={[spec.key]:sha(packet)};
  const grant={secret:Buffer.from(raw).toString("base64"),files,version:1};
  const store={
    async keys(){return Array.from(state.cache.keys(),url=>({url}));},
    async match(url){return state.cache.get(url)?.clone();},
    async put(url,r){if(state.diskFull)throw Error("Quota");state.cache.set(url,r);},
    async delete(url){state.cache.delete(url);}
  };
  const browser={isSecureContext:true,crypto:webcrypto};
  script.runInNewContext({
    window:browser, crypto:webcrypto, setTimeout,clearTimeout,TextEncoder,Uint8Array,
    Response,AbortController,atob,
    navigator:{storage:{estimate:async()=>({quota:state.quota,usage:0})}},
    caches:{open:async()=>{state.opens++;return store;}},
    async fetch(path,opts) {
      state.requests.push({path,opts});
      if(path==="/resource-map")return state.allowed?Response.json(grant):new Response(null,{status:404});
      if(state.down)throw Error("offline");
      return new Response(state.broken?Buffer.alloc(packet.length):packet);
    }
  });
  const open=()=>browser.openSealedParts({pck:{parts:[spec]}},host,r=>r.arrayBuffer());
  return {browser,state,open,plain,packet,spec,url,grant};
}

test("authorize on every load and retain only authenticated ciphertext",async()=>{
  const {state,open,plain,packet,spec,url}=await fixtures();
  const first=await open();
  assert.deepEqual(Buffer.from((await first.take(spec)).bytes),plain);
  assert.deepEqual(Buffer.from(await state.cache.get(url).clone().arrayBuffer()),packet);
  assert.deepEqual(state.requests.map(x=>x.path),["/resource-map",url]);
  const [auth,object]=state.requests;
  assert.equal(auth.opts.cache,"no-store");
  assert.equal(auth.opts.credentials,"same-origin");
  assert.equal(object.opts.credentials,"omit");
  assert.equal(object.opts.redirect,"error");
  assert.equal(object.opts.referrerPolicy,"no-referrer");
  first.close();
  assert.equal(await first.take(spec),null);
  state.allowed=false;
  await assert.rejects(open);
  assert.equal(state.opens,1);
  state.allowed=true;
  state.down=true;
  const warm=await open();
  const result=await warm.take(spec);
  assert.equal(result.local,true);
  assert.deepEqual(Buffer.from(result.bytes),plain);
  assert.equal(state.requests.filter(x=>x.path===url).length,1);
  warm.close();
});

test("a damaged cache entry is replaced, damaged edge bytes are rejected",async()=>{
  const {state,open,plain,spec,url}=await fixtures();
  const client=await open();
  state.cache.set(url,new Response(Buffer.alloc(spec.size+28)));
  assert.deepEqual(Buffer.from((await client.take(spec)).bytes),plain);
  state.cache.clear();
  state.broken=true;
  assert.equal(await client.take(spec),null);
  assert.equal(state.cache.size,0);
  client.close();
});

test("a disconnected edge returns control to the authenticated source",async()=>{
  const {state,open,spec,url}=await fixtures();
  const client=await open();
  state.down=true;
  for(let i=0;i<6;i++)assert.equal(await client.take(spec),null);
  assert.equal(state.requests.filter(x=>x.path===url).length,3);
  assert.equal(state.cache.size,0);
  client.close();
});

test("low quota or failures writing cache do not prevent play",async()=>{
  for (const variant of [{diskFull:true},{quota:1000}]) {
    const {state,open,plain,spec}=await fixtures();
    Object.assign(state,variant);
    const client=await open();
    assert.deepEqual(Buffer.from((await client.take(spec)).bytes),plain);
    assert.equal(state.cache.size,0);
    client.close();
  }
});

test("a stale or malformed grant cannot direct downloads to another URL",async()=>{
  const {state,open,grant,spec}=await fixtures();
  grant.files[spec.key]="https://invalid.invalid/data";
  assert.equal(await open(),null);
  assert.equal(state.requests.length,1);
});

test("without a secure context do not request a key",async()=>{
  const {state,open,browser}=await fixtures();
  browser.isSecureContext=false;
  assert.equal(await open(),null);
  assert.equal(state.requests.length,0);
});

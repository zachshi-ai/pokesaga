'use strict';
// Optional transport for guarded builds. The edge only sees opaque objects.
// The credentialed grant never reaches the edge or persistent storage.
window.openSealedParts = async function (bundle, origin, readPart) {
  if (!origin || !window.isSecureContext || !window.crypto?.subtle ||
      typeof AbortController !== "function") return null;

  const specs=Object.values(bundle).flatMap(b=>b.parts);
  const encoder=new TextEncoder();
  const prefix=origin+"/f/";
  const cacheName="sealed-parts-v1";
  const aborters=new Set();
  let closed=false, faults=0, writable=false, store=null, accessKey=null;
  const within=async (promise,ms)=>{
    let timer;
    try {
      return await Promise.race([promise,new Promise((_,reject)=>{
        timer=setTimeout(()=>reject(Error("Storage stalled")),ms);
      })]);
    } finally {clearTimeout(timer);}
  };

  async function read(url, isGrant, spec) {
    if (closed) throw Error("Closed");
    const ctrl=new AbortController();
    aborters.add(ctrl);
    const stop=setTimeout(()=>ctrl.abort(),isGrant?6500:15000);
    try {
      const r=await fetch(url,{
        mode:isGrant?"same-origin":"cors",credentials:isGrant?"same-origin":"omit",
        redirect:"error",referrerPolicy:"no-referrer",signal:ctrl.signal,
        cache:isGrant?"no-store":"default"
      });
      if(r.status!==200) throw Error("Unavailable");
      const size=Number(r.headers.get("content-length"));
      if(isGrant) {
        if(size>65536 || !r.headers.get("content-type")?.includes("application/json"))
          throw Error("Invalid response");
        return await r.json();
      }
      if(size && size!==spec.size+28)throw Error("Unexpected length");
      clearTimeout(stop);
      return await readPart(r,spec,28,ctrl);
    } finally {clearTimeout(stop);aborters.delete(ctrl);}
  }

  const grant=await read("/resource-map",true);
  if(grant.version!==1 || typeof grant.secret!=="string" ||
      !grant.files || Object.keys(grant.files).length!==specs.length ||
      specs.some(s=>!/^[a-f0-9]{64}$/.test(grant.files[s.key])))return null;
  const raw=Uint8Array.from(atob(grant.secret),ch=>ch.charCodeAt(0));
  delete grant.secret;
  try {
    if(raw.byteLength!==32)return null;
    accessKey=await crypto.subtle.importKey("raw",raw,"AES-GCM",false,["decrypt"]);
  } finally {raw.fill(0);}

  // Only sealed data goes into this cache. Quota pressure must never
  // prevent loading or compete with the save database.
  try {
    store=await within(caches.open(cacheName),1100);
    const urls=new Set(specs.map(s=>prefix+grant.files[s.key]+".bin"));
    const entries=await within(store.keys(),1200);
    let available=0;
    for(const req of entries) {
      if (urls.has(req.url)) available++;
      else if (req.url.startsWith(prefix)) store.delete(req).catch(()=>{});
    }
    const estimate=await within(navigator.storage.estimate(),900);
    const missing=(specs.length-available)*(6*1024*1024+2048);
    writable=estimate.quota-estimate.usage>missing+128*1024*1024;
  } catch { /* Read-only, disabled or unavailable storage is fine. */ }

  async function open(spec,body) {
    if(closed || !body || body.byteLength!==spec.size+28)throw Error("Invalid packet");
    return crypto.subtle.decrypt({
      name:"AES-GCM",iv:new Uint8Array(body,0,12),
      additionalData:encoder.encode("sealed-v1:"+spec.key),tagLength:128
    },accessKey,new Uint8Array(body,12));
  }
  async function take(spec) {
    if(closed)return null;
    const url=prefix+grant.files[spec.key]+".bin";
    if(store) {
      try {
        const r=await within(store.match(url),2300);
        if(r) return {local:true,bytes:await open(spec,await within(r.arrayBuffer(),2400))};
      } catch {
        try {await within(store.delete(url),650);} catch {store=null;}
      }
    }
    if(closed || faults>=3)return null;
    let body,bytes;
    try {
      body=await read(url,false,spec);
      bytes=await open(spec,body);
      faults=0;
    } catch {
      faults++;
      return null; // Direct, cookie-checked fallback for this part only.
    }
    if(store && writable && !closed) {
      try {await within(store.put(url,new Response(body)),2700);}
      catch {writable=false;}
    }
    return {local:false,bytes};
  }
  function close() {
    closed=true;accessKey=null;store=null;
    for (const ctrl of aborters)ctrl.abort();
  }
  return {take,close};
};

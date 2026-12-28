'use strict';
window.Stage = (() => {
  const id = name => document.getElementById(name);
  const {bundle, single} = window.StudyData;
  const parts = [];
  let failure = false;
  let mounted = false;
  let resolved = 0, reused = 0, sealed = null;
  const receiving = new Map();
  let lastPaint=0;
  let timeout, toast;
  let pickerCallback;
  const cache = new Map();
  const jobs = [];
  const arrays = {};
  const canvas = id("game");
  const storage = id("storage");
  const total = Object.values(bundle).flatMap(b => b.parts).reduce((a,b) => a+b.size,0);
  const mb = bytes => (bytes / 1000000).toFixed(1);
  const delay = ms => new Promise(resolve => setTimeout(resolve,ms));

  function activate() {
    if (!document.querySelector("dialog[open]")) canvas.focus({preventScroll:true});
  }
  function tell(text) {
    clearTimeout(toast);
    id("notice").hidden = false;
    id("notice").textContent = text;
    toast = setTimeout(() => id("notice").hidden = true,6000);
  }
  function fail(err) {
    if (failure) return;
    failure = true;
    clearTimeout(timeout);
    console.error(err);
    id("loading").hidden = false;
    id("loadTitle").textContent = "暂时无法出发";
    id("tip").textContent = err.userMessage || "未能载入游戏。请关闭占用较大的页面后重新加载。";
    id("retry").hidden = false;
    id("progress").hidden = true;
  }
  const problem = text => Object.assign(new Error(text),{userMessage:text});
  function timer() {
    clearTimeout(timeout);
    timeout = setTimeout(() => {
      if (failure || mounted) return;
      id("tip").textContent = "这次读取的时间有些长。可以继续等，或重新加载。";
      id("retry").hidden = false;
    },60000);
  }
  function report(size=0) {
    if (failure) return;
    resolved += size;
    lastPaint=performance.now();
    timer();
    id("retry").hidden = true;
    const display = Math.min(total,resolved+Array.from(receiving.values()).reduce((a,b)=>a+b,0));
    const bar=id("progress");
    bar.value = Math.round(display/total*97);
    bar.textContent = bar.value+"%";
    id("tip").textContent = resolved < total
      ? (single ? "正在展开" : reused===display && reused ? "本机读取" : "正在加载") +
        "   " + mb(display) + " / " + mb(total) + " MB"
      : "正在打开标题画面…";
  }
  // Keep making progress on a slow connection. Only abort a stalled stream.
  async function readPart(response,spec,overhead,ctrl) {
    const limit=spec.size+overhead;
    let idle;
    function watch(ms) {
      clearTimeout(idle);
      idle=setTimeout(()=>ctrl.abort(),ms);
    }
    try {
      if (!response.body?.getReader) {
        watch(90000);
        return await response.arrayBuffer();
      }
      const reader=response.body.getReader();
      const bytes=new Uint8Array(limit);
      let offset=0;
      for (;;) {
        watch(35000);
        const {done,value}=await reader.read();
        if (done) break;
        if (offset+value.length>limit) {
          ctrl.abort();
          throw Error("Oversized packet");
        }
        bytes.set(value,offset);
        offset+=value.length;
        receiving.set(spec.key,Math.max(receiving.get(spec.key)||0,offset-overhead));
        if (performance.now()-lastPaint>=220)report();
      }
      if (offset!==limit)throw Error("Incomplete packet");
      return bytes.buffer;
    } finally {clearTimeout(idle);}
  }
  function synced(err) {
    if (!err) return;
    storage.textContent = "请导出存档";
    storage.classList.add("warn");
    tell("浏览器保存失败。请回到标题页导出存档，避免丢失进度。");
  }

  function usableSize() {
    const shell=id("console"), css=getComputedStyle(shell);
    const px=key=>parseFloat(css[key])||0;
    return {
      w:shell.clientWidth-px("paddingLeft")-px("paddingRight"),
      h:shell.clientHeight-px("paddingTop")-px("paddingBottom")
    };
  }
  function setupDisplay() {
    const shell=id("console"), button=id("expand");
    const icon=button.querySelector("path"), widen=icon.getAttribute("d");
    let native=!!(document.fullscreenEnabled && shell.requestFullscreen);
    function fitTools() {
      const {w,h}=usableSize();
      const expanded=shell.classList.contains("expanded");
      // Use 44 px plus two 4 px gutters. Never shrink the picture on a
      // tablet that already has unused space below the game.
      const side=Math.min(w-52,h*1.5);
      const below=Math.min(w,(h-44)*1.5);
      shell.classList.toggle("side-rail",h>=150 && w>h && (
        expanded ? side>below : h<=570 && w>=h*1.5+52
      ));
    }
    window.addEventListener("resize",fitTools);
    function render(expanded) {
      const full=document.fullscreenElement===shell;
      shell.classList.toggle("expanded",expanded);
      fitTools();
      const text=expanded?(full?"退出全屏":"收起"):(native?"全屏":"展开");
      button.setAttribute("aria-label",text);
      button.title=text;
      button.querySelector("span").textContent=text;
      icon.setAttribute("d",expanded?"M9 4v5H4m11-5v5h5m0 6h-5v5M4 15h5v5":widen);
      shell.dispatchEvent(new Event("layoutchange"));
    }
    document.addEventListener("fullscreenchange",()=>{
      render(document.fullscreenElement===shell);
      activate();
    });
    button.onclick=async()=>{
      if (document.fullscreenElement===shell) {
        try { await document.exitFullscreen(); }
        catch (_) { tell("请使用浏览器的退出全屏操作。"); }
      } else if (shell.classList.contains("expanded")) {
        render(false);
      } else if (native) {
        try { await shell.requestFullscreen({navigationUI:"hide"}); }
        catch (_) {
          // Keep browser chrome intact. Use only the space inside the page.
          native=false;
          render(true);
          tell("已在页面内展开。再次点收起图标可还原。");
        }
      } else render(true);
      activate();
    };
    render(false);
  }

  function setupTools() {
    canvas.addEventListener("contextmenu",e=>e.preventDefault());
    id("retry").onclick = () => location.reload();
    id("help").onclick = () => id("guide").showModal();
    id("guide").onclose = activate;
    setupDisplay();
    canvas.addEventListener("webglcontextlost",()=>tell("画面暂时中断，正在等待显卡恢复。"));
    document.addEventListener("keydown",e=>{
      if (document.activeElement === canvas && ["ArrowLeft","ArrowRight","ArrowUp","ArrowDown"," "].includes(e.key)) e.preventDefault();
    },true);
    // All file access stays local. A real input remains accessible on browsers
    // that disallow opening a file picker after a deferred canvas event.
    id("picker").onclose = () => {
      if (pickerCallback) finish("cancel","");
      activate();
    };
    id("file").onchange = async e => {
      const file = e.target.files[0];
      const active = pickerCallback;
      if (!file || !active) return;
      if (file.size > active.limit) return finish("large","");
      try {
        const content = await file.text();
        if (active === pickerCallback) finish("ok",content);
      } catch (_) { if (active === pickerCallback) finish("error",""); }
    };
  }
  function finish(state,text) {
    const active = pickerCallback;
    pickerCallback = null;
    if (id("picker").open) id("picker").close();
    if (active) active.fn(state,text);
    activate();
  }
  function setupDeck(send) {
    const deck=id("deck"),cross=id("cross");
    const held = new Map();
    const buttons = Array.from(deck.querySelectorAll("button"));
    let docked=false;
    const switchKey=(finger,button)=>{
      const old=held.get(finger);
      if (old===button) return;
      if (old) {
        held.delete(finger);
        if (![...held.values()].includes(old)) {
          old.classList.remove("held");
          send(old.dataset.key,false);
        }
      }
      if (button) {
        const already=button.classList.contains("held");
        button.classList.add("held");
        held.set(finger,button);
        if (!already) send(button.dataset.key,true);
      }
    };
    const release=()=>{ for(const finger of Array.from(held.keys())) switchKey(finger,null); };
    const resize=()=>{
      release();
      const {w,h}=usableSize();
      const height=innerHeight;
      const padHeight=3*Math.min(innerWidth*.15,height*.085,74)+height*.076+44;
      const enough=matchMedia("(orientation:portrait) and (min-height:520px) and (max-width:920px)").matches
        && h>=w*2/3+padHeight+(id("console").classList.contains("expanded")?60:69);
      id("console").classList.toggle("has-deck",enough);
      if (docked!==enough) {
        docked=enough;
        send("docked",docked);
      }
    };
    const directionAt=e=>{
      const r=cross.getBoundingClientRect();
      const x=(e.clientX-r.left)/r.width-.5;
      const y=(e.clientY-r.top)/r.height-.5;
      const d=Math.hypot(x,y);
      if(d<.09 || d>.69)return null;
      const dir=Math.abs(x)>Math.abs(y)?(x<0?"left":"right"):(y<0?"up":"down");
      return buttons.find(b=>b.dataset.key===dir);
    };
    const dirs=new Set();
    deck.addEventListener("contextmenu",e=>e.preventDefault());
    deck.addEventListener("pointerdown",e=>{
      if (!docked || e.button!==0) return;
      const onDpad=cross.contains(e.target);
      if (onDpad) dirs.add(e.pointerId);
      const button=onDpad?directionAt(e):e.target.closest("button");
      if (!button&&!onDpad) return;
      e.preventDefault();
      deck.setPointerCapture(e.pointerId);
      activate();
      switchKey(e.pointerId,button);
    });
    deck.addEventListener("pointermove",e=>{
      if(docked && dirs.has(e.pointerId) && deck.hasPointerCapture(e.pointerId))
        switchKey(e.pointerId,directionAt(e));
    });
    for(const type of ["pointerup","pointercancel","lostpointercapture"]) {
      deck.addEventListener(type,e=>{
        dirs.delete(e.pointerId);
        switchKey(e.pointerId,null);
      });
    }
    for (const button of buttons) {
      button.addEventListener("click",e=>{
        if (e.detail!==0 || !docked) return;
        switchKey("focus",button);switchKey("focus",null);activate();
      });
    }
    window.addEventListener("resize",resize);
    window.addEventListener("blur",release);
    document.addEventListener("visibilitychange",release);
    id("console").addEventListener("layoutchange",resize);
    resize();
  }
  window.PokeSagaFiles = {
    mirror(flip){id("deck").classList.toggle("mirrored",flip);},
    ready(persistent,send,flip) {
      if (mounted) return;
      mounted = true;
      if (typeof send==="function") {
        window.PokeSagaFiles.mirror(flip);
        requestAnimationFrame(()=>setupDeck(send));
      }
      clearTimeout(timeout);
      id("progress").value=100;
      storage.textContent = persistent ? "存档在此浏览器" : "临时游玩";
      if (!persistent) {
        storage.classList.add("warn");
        tell("浏览器没有开启本地存储。离开前请从标题页导出存档。");
      }
      requestAnimationFrame(()=>requestAnimationFrame(()=>{
        if (failure) return;
        id("loading").hidden = true;
        activate();
      }));
    },
    pick(fn,limit) {
      pickerCallback = {fn,limit};
      id("file").value = "";
      id("picker").showModal();
      id("file").focus();
    }
  };
  function worklet(name,text) {
    if (!cache.has(name)) cache.set(name,URL.createObjectURL(new Blob([text],{type:"text/javascript"})));
    return cache.get(name);
  }
  async function asset(file) {
    if (file !== "index.wasm") throw new Error("Unexpected dependency " + file);
    return new Response(arrays.wasm,{headers:{"Content-Type":"application/wasm"}});
  }
  async function inflate(ext,n,packed) {
    const spec = bundle[ext].parts[n];
    if (packed.byteLength!==spec.size) throw new Error("Incomplete packet");
    if (window.crypto && crypto.subtle) {
      const hash = new Uint8Array(await crypto.subtle.digest("SHA-256",packed));
      if (Array.from(hash,b=>b.toString(16).padStart(2,"0")).join("")!==spec.key) throw new Error("Unexpected packet");
    }
    const stream = new Response(packed).body.pipeThrough(new DecompressionStream("gzip"));
    const reader = stream.getReader();
    const target = new Uint8Array(arrays[ext],spec.offset,spec.length);
    let offset = 0;
    for (;;) {
      const {done,value} = await reader.read();
      if (done) break;
      target.set(value,offset);
      offset+=value.byteLength;
    }
    if (offset!==target.length) throw new Error("Truncated block");
    receiving.delete(spec.key);
    report(spec.size);
  }
  async function remote() {
    while (parts.length && !failure) {
      const {ext,n} = parts.shift();
      const spec = bundle[ext].parts[n];
      if (sealed) {
        try {
          const packet = await sealed.take(spec);
          if (packet) {
            if (packet.local) reused+=spec.size;
            await inflate(ext,n,packet.bytes);
            continue;
          }
        } catch { /* Use the authenticated source on this part only. */ }
      }
      const key = spec.key;
      for (let attempt=0;attempt<3;attempt++) {
        const abort = new AbortController();
        const guard = setTimeout(()=>abort.abort(),90000);
        try {
          const response = await fetch("bits/"+key+".bin",{
            cache:"no-store",credentials:"same-origin",mode:"same-origin",
            redirect:"error",signal:abort.signal
          });
          if (!response.ok) throw new Error("Missing block");
          clearTimeout(guard);
          await inflate(ext,n,await readPart(response,spec,0,abort));
          break;
        } catch (err) {
          if (attempt===2) throw problem("有一部分资源未能读完。请检查网络连接，再重新加载。");
          await delay(400*(attempt+1));
        } finally { clearTimeout(guard); }
      }
    }
  }
  function inline(ext,n,here) {
    const node=here.previousElementSibling;
    try {
      if (failure) return;
      const data=node.textContent;
      let bytes;
      if (Uint8Array.fromBase64) bytes=Uint8Array.fromBase64(data);
      else {
        const decoded=atob(data);
        bytes=new Uint8Array(decoded.length);
        for (let i=0;i<decoded.length;i++) bytes[i]=decoded.charCodeAt(i);
      }
      jobs.push(inflate(ext,n,bytes).catch(fail));
    } catch (err) { fail(err); }
    finally { node.remove();here.remove(); }
  }
  async function start() {
    if (failure) return;
    try {
      if (single) await Promise.all(jobs);
      else {
        if (window.StudyData.assetOrigin && window.openSealedParts) {
          try { sealed = await window.openSealedParts(bundle,window.StudyData.assetOrigin,readPart); }
          catch { /* Direct access still checks the user's session on every part. */ }
        }
        const lanes=sealed && (navigator.maxTouchPoints>0 || navigator.deviceMemory<=4) ? 3 : 4;
        try { await Promise.all(Array.from({length:lanes}, remote)); }
        finally { if (sealed) sealed.close(); sealed=null; }
      }
      if (failure) return;
      if (resolved!==total) throw problem("游戏资源不完整，请重新下载。");
      const engine = new Engine({
        canvas, canvasResizePolicy:0, focusCanvas:true, executable:"index",
        experimentalVK:true, args:["--main-pack","index.pck"], unloadAfterInit:true,
        onExit:()=>fail(problem("游戏已退出。请重新载入继续。"))
      });
      await engine.init("index");
      arrays.wasm=null;
      await engine.preloadFile(arrays.pck,"index.pck");
      arrays.pck=null;
      id("progress").value=99;
      await delay(45);
      await engine.start();
    } catch (err) { fail(err); }
  }
  try {
    setupTools();
    if (!single && location.protocol==="file:") throw problem("请打开单文件版 HTML，或通过网页服务器访问本页。");
    if (!window.DecompressionStream || Engine.getMissingFeatures({threads:false}).length) {
      throw problem("请使用支持 WebGL 2 和 WebAssembly 的新版浏览器，并开启硬件加速。");
    }
    for (const [ext,info] of Object.entries(bundle)) {
      arrays[ext]=new ArrayBuffer(info.length);
      info.parts.forEach((_,n)=>parts.push({ext,n}));
    }
    report();
    window.addEventListener("unhandledrejection",e=>{if(!mounted)fail(e.reason || new Error("Launch failed"));});
  } catch (err) { fail(err); }
  return {inline,start,asset,worklet,synced};
})();

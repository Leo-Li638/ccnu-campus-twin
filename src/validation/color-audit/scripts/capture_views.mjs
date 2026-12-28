import fs from 'node:fs/promises';
import { spawn } from 'node:child_process';
import path from 'node:path';
const [url, waitStr, outDir, viewsArg, prefix='audit'] = process.argv.slice(2);
const waitMs=Number(waitStr||8000); const views=viewsArg.split(',');
const EDGE='C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe';
const port=9700+Math.floor(Math.random()*200);
const profile=path.join(process.env.TEMP||'.','edge-views-'+Date.now());
await fs.mkdir(outDir,{recursive:true});
const child=spawn(EDGE,['--headless=new','--disable-gpu','--hide-scrollbars','--remote-debugging-port='+port,'--user-data-dir='+profile,'--window-size=1280,900','about:blank'],{stdio:'ignore'});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function getWs(){for(let i=0;i<80;i++){try{const l=await (await fetch('http://127.0.0.1:'+port+'/json/list')).json();const p=l.find(t=>t.type==='page');if(p&&p.webSocketDebuggerUrl)return p.webSocketDebuggerUrl;}catch{}await sleep(250);}throw new Error('no devtools');}
const ws=new WebSocket(await getWs()); await new Promise((res,rej)=>{ws.onopen=res;ws.onerror=rej;});
let id=0; const pending=new Map();
ws.onmessage=ev=>{const m=JSON.parse(ev.data); if(m.id&&pending.has(m.id)){const {res,rej}=pending.get(m.id);pending.delete(m.id);m.error?rej(new Error(JSON.stringify(m.error))):res(m.result);}};
const send=(method,params={})=>new Promise((res,rej)=>{const i=++id;pending.set(i,{res,rej});ws.send(JSON.stringify({id:i,method,params}));});
await send('Page.enable'); await send('Runtime.enable');
await send('Emulation.setDeviceMetricsOverride',{width:1280,height:900,deviceScaleFactor:1,mobile:false});
await send('Emulation.setUserAgentOverride',{userAgent:'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'});
await send('Page.navigate',{url}); await sleep(waitMs);
const info=await send('Runtime.evaluate',{expression:'JSON.stringify(window.__audit.info())',awaitPromise:true,returnByValue:true});
await fs.writeFile(path.join(outDir,prefix+'_info.json'),String(info.result?.value??''));
for(const v of views){
  const r=await send('Runtime.evaluate',{expression:`(async()=>{await window.__audit.setView(${JSON.stringify(v)}); await new Promise(r=>setTimeout(r,700)); window.__audit.render(); return window.__audit.info().view;})()`,awaitPromise:true,returnByValue:true});
  if(r.exceptionDetails) console.error('JSERR',v,JSON.stringify(r.exceptionDetails).slice(0,600));
  await sleep(250);
  const shot=await send('Page.captureScreenshot',{format:'png'}); const fp=path.join(outDir,`${prefix}_${v}.png`); await fs.writeFile(fp,Buffer.from(shot.data,'base64')); console.log('shot',fp,r.result?.value);
}
ws.close(); child.kill(); try{await fs.rm(profile,{recursive:true,force:true});}catch{} process.exit(0);
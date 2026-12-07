#!/usr/bin/env python3
"""Idempotent text patches for The Groove Mixer index.html. usage: apply_patches.py index.html
Each patch: (name, old, new). If old is present -> replace; if new already present -> skip; else fail."""
import sys

# ---- 1. crossfader starts centered
P = [
    ("crossfader starts centered (value)",
     "xf=(616-532)/190,syncOn=false",
     "xf=.5,syncOn=false"),
    ("crossfader handle starts centered (position)",
     "#xfh{left:594px;top:539px;transform:rotate(90deg)}",
     "#xfh{left:605px;top:539px;transform:rotate(90deg)}"),
]

SLICER_JS = r'''// ---- BEAT SLICER: 8 pads = 8 slices ng kasalukuyang phrase (1/4, 1/2 o 1 beat bawat slice).
// Habang hawak ang pad, ine-loop ang slice; pagbitaw, babalik ang kanta sa tamang posisyon na parang hindi ito nahinto.
const slGhost=(d,s,at)=>{let p=s.g0+Math.max(0,at-s.tg)*s.sp;const L=s.prev;if(L&&L.e>L.s&&p>=L.e)p=L.s+((p-L.s)%(L.e-L.s));return Math.max(0,Math.min(p,d.buf.duration-.05))};
function slDomain(d,sb,g){const bt=60/d.bpm,len=sb*bt,n=len*8;return{bt,len,ds:d.phase+Math.floor((g-d.phase)/n)*n}}
function slDown(i,k){
  const d=D[i],h=HT[i];if(!need(d))return;
  if(!d.bpm){toast('Walang BPM ang kantang ito');return}
  const now=ctx.currentTime;
  if(!d.sl)d.sl={g0:pos(d),tg:now,sp:spd(d),prev:d.loop,was:d.play,k:-1};
  const s=d.sl,g=slGhost(d,s,now+LEAD),dm=slDomain(d,h.sb,g);
  let st=dm.ds+k*dm.len;if(st<0)st+=dm.len*8;
  st=Math.min(st,d.buf.duration-dm.len-.02);if(st<0)st=0;
  s.k=k;d.loop={s:st,e:st+dm.len};d.off=st;d.lslip=null;
  play(d);
}
function slUp(i,k){
  const d=D[i],s=d.sl;if(!s||s.k!==k)return;
  d.sl=null;d.loop=s.prev||null;
  if(!s.was){pause(d);d.off=s.g0;return}
  if(!d.play)return;
  d.off=slGhost(d,s,ctx.currentTime+LEAD);play(d);
}
// sa wave sa itaas: 8 may-numerong slice ng phrase, naka-highlight ang kasalukuyan (kasama ang bar.beat, puting guhit at pulang tatsulok sa simula/dulo)
function slWave(ps){
  for(let i=0;i<2;i++){
    const d=D[i],h=HT[i];if(h.mode!=='slicer'||!d.buf||!d.bpm)continue;
    const R=d.rate||1,gp=d.sl&&ctx?slGhost(d,d.sl,ctx.currentTime):ps[i],dm=slDomain(d,h.sb,gp);
    const f=(gp-dm.ds)/dm.len,k=Math.max(0,Math.min(7,Math.floor(f))),sw=dm.len*100/R,xs=PH+(dm.ds-ps[i])*100/R,xe=xs+sw*8;
    if(xe<0||xs>W)continue;
    const y0=i?MID:0,bh=10,by=i?MID:MID-bh,hh=MID;
    g.fillStyle='rgba(20,120,120,.22)';g.fillRect(xs,y0,sw*8,hh);
    g.fillStyle='rgba(40,70,230,.45)';g.fillRect(xs+k*sw,y0,sw,hh);
    g.fillStyle='rgba(255,255,255,.3)';for(let j=1;j<8;j++)g.fillRect(Math.round(xs+j*sw),y0,1,hh);
    g.font='bold '+Math.max(6,Math.min(10,Math.floor(sw*.7)))+'px Arial';g.textAlign='center';g.textBaseline='middle';
    for(let j=0;j<8;j++){
      const x=xs+j*sw;if(x+sw<0||x>W)continue;
      g.fillStyle=d.sl&&d.sl.k===j?'#5d7bff':j===k?'#2b46c8':'#3ee8f0';g.fillRect(x+.5,by,sw-1,bh);
      if(sw>=7){g.fillStyle=j===k?'#d6ddff':'#06303a';g.fillText(String(j+1),x+sw/2,by+bh/2+.5)}
    }
    g.fillStyle='#fff';g.fillRect(Math.round(xs)-1,y0,2,hh);g.fillRect(Math.round(xe)-1,y0,2,hh);
    g.fillStyle='#e8233a';
    [xs,xe].forEach(x=>{g.beginPath();if(i){g.moveTo(x-6,H);g.lineTo(x+6,H);g.lineTo(x,H-8)}else{g.moveTo(x-6,0);g.lineTo(x+6,0);g.lineTo(x,8)}g.fill()});
    const b=(dm.ds+k*dm.len-d.phase)/dm.bt,bar=Math.floor(b/4)+1,bb=((Math.floor(b)%4)+4)%4+1;
    g.font='bold 11px Arial';g.textAlign='left';g.textBaseline='alphabetic';g.fillStyle='#7fb0ff';
    const lx=Math.max(2,Math.min(xs+k*sw+8,W-62)),ly=i?MID+H-MID-2:11,tx=bar+'.'+bb+'Bars';g.lineWidth=3;g.strokeStyle='#000';g.strokeText(tx,lx,ly);g.fillText(tx,lx,ly);
  }
}
function renderHotSlicer(i){
  const d=D[i],n=dp[i].in,c=ac[i],cd=acD[i],h=HT[i];n.innerHTML='';
  hdr(n,23,'BEAT SLICER','hot',c,{drop:()=>{h.menu=h.menu?0:1;renderHot(i)}});
  h.pads=[];
  [0,1,2,3,4,5,6,7].forEach(k=>{
    const hc=hotCol[k];
    const p=A(n,'left:'+(17+(k%4)*201)+'px;top:'+(108+Math.floor(k/4)*215)+'px;width:190px;height:195px;cursor:pointer;touch-action:none;overflow:hidden;background:'+hc+'22;border:3px solid '+hc+';border-radius:4px');
    A(p,'left:26px;top:14px;font-size:64px;font-weight:700;color:'+hc,String(k+1));
    A(p,'left:26px;bottom:18px;font-size:30px;color:#ddd','SLICE');
    p._st=0;h.pads[k]=p;
    p.onpointerdown=e=>{e.preventDefault();try{p.setPointerCapture(e.pointerId)}catch(x){}slDown(i,k)};
    p.onpointerup=p.onpointercancel=p.onlostpointercapture=()=>slUp(i,k);
  });
  [[.25,'1/4 BEAT'],[.5,'1/2 BEAT'],[1,'1 BEAT']].forEach(([v,t],j)=>{
    const on=h.sb===v,b=A(n,flex('left:'+(17+j*270)+'px;top:545px;width:254px;height:120px;font-size:38px;cursor:pointer;border-radius:4px;background:'+(on?cd:'#060606')+';color:'+(on?c:'#777')+';border:3px solid '+(on?c:'#2a2a2a')),t);
    b.onclick=()=>{h.sb=v;renderHot(i)};
  });
}
setInterval(()=>{
  [0,1].forEach(i=>{
    const h=HT[i],d=D[i];
    if(h.mode!=='slicer'||!h.pads||!h.pads[0]||!h.pads[0].isConnected||!d.buf||!d.bpm||!ctx)return;
    const gp=d.sl?slGhost(d,d.sl,ctx.currentTime):pos(d),dm=slDomain(d,h.sb,gp),k=Math.max(0,Math.min(7,Math.floor((gp-dm.ds)/dm.len)));
    h.pads.forEach((p,j)=>{
      const st=d.sl&&d.sl.k===j?2:j===k?1:0;
      if(p._st!==st){p._st=st;p.style.background=hotCol[j]+(st===2?'cc':st===1?'66':'22')}
    });
  });
},90);
'''

# ---- BEAT SLICER pad mode in the Hot panel (Hot Track Set / Hot Cues / Beat Slicer)
P += [
    ("slicer state per deck",
     "const HT=[0,1].map(()=>({mode:'set',menu:0}));",
     "const HT=[0,1].map(()=>({mode:'set',menu:0,sb:1}));"),
    ("slicer mode in renderHot",
     "if(h.mode==='cues')renderHotCues(i);else renderHotSet(i);",
     "if(h.mode==='cues')renderHotCues(i);else if(h.mode==='slicer')renderHotSlicer(i);else renderHotSet(i);"),
    ("slicer entry in the mode menu",
     "[['set','Hot Track Set'],['cues','Hot Cues']]",
     "[['set','Hot Track Set'],['cues','Hot Cues'],['slicer','Beat Slicer']]"),
    ("slicer overlay on the top waveform",
     "  secDraw(1);\n  g.fillStyle='#ff3b3b';g.fillRect(PH,0,2,H);\n}",
     "  secDraw(1);\n  slWave(ps);\n  g.fillStyle='#ff3b3b';g.fillRect(PH,0,2,H);\n}"),
    ("slicer code",
     "const SECC={Intro:",
     SLICER_JS + "const SECC={Intro:"),
]

# ---- Beat Slicer v2: glide + multi-touch + in-phase trigger
P += [
    ('slicer multi-touch glide + beat phase',
     "function slDown(i,k){\n  const d=D[i],h=HT[i];if(!need(d))return;\n  if(!d.bpm){toast('Walang BPM ang kantang ito');return}\n  const now=ctx.currentTime;\n  if(!d.sl)d.sl={g0:pos(d),tg:now,sp:spd(d),prev:d.loop,was:d.play,k:-1};\n  const s=d.sl,g=slGhost(d,s,now+LEAD),dm=slDomain(d,h.sb,g);\n  let st=dm.ds+k*dm.len;if(st<0)st+=dm.len*8;\n  st=Math.min(st,d.buf.duration-dm.len-.02);if(st<0)st=0;\n  s.k=k;d.loop={s:st,e:st+dm.len};d.off=st;d.lslip=null;\n  play(d);\n}\nfunction slUp(i,k){\n  const d=D[i],s=d.sl;if(!s||s.k!==k)return;\n  d.sl=null;d.loop=s.prev||null;\n  if(!s.was){pause(d);d.off=s.g0;return}\n  if(!d.play)return;\n  d.off=slGhost(d,s,ctx.currentTime+LEAD);play(d);\n}\n",
     "function slTrig(i,k){\n  const d=D[i],h=HT[i],s=d.sl,g=slGhost(d,s,ctx.currentTime+LEAD),dm=slDomain(d,h.sb,g);\n  let st=dm.ds+k*dm.len;if(st<0)st+=dm.len*8;\n  st=Math.min(st,d.buf.duration-dm.len-.02);if(st<0)st=0;\n  const ph=((g-dm.ds)%dm.len+dm.len)%dm.len;\n  s.k=k;d.loop={s:st,e:st+dm.len};d.off=Math.min(st+ph,st+dm.len-.001);d.lslip=null;\n  play(d);\n}\nfunction slDown(i,k){\n  const d=D[i];if(!need(d))return;\n  if(!d.bpm){toast('Walang BPM ang kantang ito');return}\n  if(!d.sl)d.sl={g0:pos(d),tg:ctx.currentTime,sp:spd(d),prev:d.loop,was:d.play,k:-1,held:[]};\n  const s=d.sl;s.held=s.held.filter(x=>x!==k);s.held.push(k);\n  slTrig(i,k);\n}\nfunction slUp(i,k){\n  const d=D[i],s=d.sl;if(!s)return;\n  s.held=s.held.filter(x=>x!==k);\n  if(s.held.length){if(s.k===k)slTrig(i,s.held[s.held.length-1]);return}\n  d.sl=null;d.loop=s.prev||null;\n  if(!s.was){pause(d);d.off=s.g0;return}\n  if(!d.play)return;\n  d.off=slGhost(d,s,ctx.currentTime+LEAD);play(d);\n}\n(()=>{const padAt=(e)=>{const el=document.elementFromPoint(e.clientX,e.clientY);for(let i=0;i<2;i++){const h=HT[i];if(h.mode==='slicer'&&h.pads)for(let k=0;k<h.pads.length;k++)if(h.pads[k].isConnected&&h.pads[k].contains(el))return[i,k]}return null};\ndocument.addEventListener('pointermove',e=>{for(let i=0;i<2;i++){const h=HT[i];if(!h.ptr||h.ptr[e.pointerId]==null)continue;const a=padAt(e);if(!a||a[0]!==i)continue;const cur=h.ptr[e.pointerId];if(a[1]!==cur){h.ptr[e.pointerId]=a[1];slDown(i,a[1]);slUp(i,cur)}}},true);\n['pointerup','pointercancel'].forEach(t=>document.addEventListener(t,e=>{for(let i=0;i<2;i++){const h=HT[i];if(!h.ptr||h.ptr[e.pointerId]==null)continue;const k=h.ptr[e.pointerId];delete h.ptr[e.pointerId];slUp(i,k)}},true));})();\n"),
    ('slicer pad handlers',
     'p.onpointerdown=e=>{e.preventDefault();try{p.setPointerCapture(e.pointerId)}catch(x){}slDown(i,k)};\n    p.onpointerup=p.onpointercancel=p.onlostpointercapture=()=>slUp(i,k);',
     'p.onpointerdown=e=>{e.preventDefault();try{p.releasePointerCapture(e.pointerId)}catch(x){}(h.ptr=h.ptr||{})[e.pointerId]=k;slDown(i,k)};'),
]

# ---- AI runtime test row in Information page
P += [
    ("ai test function",
     "const PG={\n main:[",
     '// ---- AI runtime test (stem prep): checks that ONNX Runtime (WASM) starts in this WebView\nasync function aiTest(set){\n  const T0=performance.now(),ld=f=>new Promise((res,rej)=>{if(document.querySelector(\'script[data-ai="\'+f+\'"]\'))return res();const e=document.createElement(\'script\');e.src=f;e.dataset.ai=f;e.onload=res;e.onerror=()=>rej(new Error(\'hindi ma-load: \'+f));document.head.appendChild(e)});\n  const b64=t=>Uint8Array.from(atob(t),c=>c.charCodeAt(0));\n  try{\n    set(\'Naglo-load...\');\n    await ld(\'ort.min.js\');await ld(\'ort-data.js\');\n    if(!window.ort)throw new Error(\'walang ort\');\n    if(!window.ORT_WASM_B64)throw new Error(\'walang wasm data\');\n    ort.env.wasm.wasmBinary=b64(window.ORT_WASM_B64);ort.env.wasm.numThreads=1;ort.env.wasm.proxy=false;\n    set(\'Sinisimulan ang AI...\');\n    const ses=await ort.InferenceSession.create(b64(\'CAhCAhANOjUKDgoBWAoBWBIBWSIDQWRkEgFnWg8KAVgSCgoICAESBAoCCARiDwoBWRIKCggIARIECgIIBA==\'),{executionProviders:[\'wasm\']});\n    const o=await ses.run({X:new ort.Tensor(\'float32\',new Float32Array([1,2,3,4]),[1,4])});\n    const y=Array.from(o.Y.data).join(\',\'),ms=Math.round(performance.now()-T0);\n    const r=\'OK \'+y+\' (\'+ms+\'ms, \'+(navigator.hardwareConcurrency||\'?\')+\' cpu, \'+(navigator.deviceMemory||\'?\')+\'GB)\';\n    set(r);toast(r);\n  }catch(e){const r=\'ERR \'+(e&&e.message||e);set(r);toast(r)}\n}\n' + "const PG={\n main:["),
    ("ai test row",
     "  row(p,'Created by',null,'DJBERMAS');",
     "  {const a=row(p,'Test AI (stem)',()=>{a.lastChild.textContent='...';aiTest(t=>{a.lastChild.textContent=t})},'Pindutin')}\n  row(p,'Created by',null,'DJBERMAS');"),
]

path = sys.argv[1]
s = open(path, encoding='utf-8').read()
bad = 0
for name, old, new in P:
    if name=='slicer code' and 'function slDown' in s:
        print('already applied:', name); continue
    if old in s and new not in s:
        if s.count(old) != 1:
            print('FAIL (not unique):', name); bad += 1; continue
        s = s.replace(old, new); print('applied:', name)
    elif new in s:
        print('already applied:', name)
    else:
        print('FAIL (not found):', name); bad += 1
if bad:
    sys.exit(1)
open(path, 'w', encoding='utf-8').write(s)

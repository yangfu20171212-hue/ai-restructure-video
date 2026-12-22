const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const eo=x=>{x=clamp(x);return 1-Math.pow(1-x,3);};
const eio=x=>{x=clamp(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;};
const back=x=>{x=clamp(x);const c1=1.70158,c3=c1+1;return 1+c3*Math.pow(x-1,3)+c1*Math.pow(x-1,2);};
const prog=(t,at,dur=0.5)=>clamp((t-at)/dur);
function rise(t,at,dur=0.5,dy=18,dx=0,sc=0){
  const p=prog(t,at,dur), e=eo(p);
  return `opacity:${clamp(p*1.7)};transform:translate(${(1-e)*dx}px,${(1-e)*dy}px) scale(${1-(1-e)*sc});`;
}
function pop(t,at,dur=0.4,dy=10,from=0.86){
  const p=prog(t,at,dur), e=back(p);
  return `opacity:${clamp(p*2.2)};transform:translateY(${(1-e)*dy}px) scale(${from+(1-from)*e});`;
}
function cnt(t,at,dur,from,to,dec=0){
  const p=eo(prog(t,at,dur));
  const v=from+(to-from)*p;
  return dec? v.toFixed(dec) : Math.round(v).toString();
}
function fmtCap(html){
  return html.replace(/\{\s*(\w?)\s*:\s*([^}]+)\}/g,(m,c,txt)=>`<span class="${c||'y'}">${txt}</span>`);
}
function capTokens(raw){
  const out=[]; let m; const re=/\{\s*(\w?)\s*:\s*([^}]*)\}|<br\s*\/?>|([^<{]+)/g;
  while((m=re.exec(raw))){
    if(m[0].startsWith('<br')){ out.push({br:true}); }
    else if(m[1]!==undefined){
      const cls=m[1]||'y';
      for(const ch of Array.from(m[2])) out.push({ch,cls});
    } else if(m[3]!==undefined){
      for(const ch of Array.from(m[3])) out.push({ch,cls:''});
    }
  }
  return out;
}
const _GLOW={t:'101,231,215',m:'141,238,197',a:'255,181,88',y:'255,223,140',r:'255,150,119'};
const CAP_DIM=0.36;
function capLit(c,t){
  if(!c._tok) c._tok=capTokens(c.html);
  const tok=c._tok;
  let n=0; for(const k of tok) if(!k.br) n++;
  const a0=c.a+0.03, a1=Math.max(a0+0.2, c.b-0.10);
  const p=clamp((t-a0)/(a1-a0));
  const pos=p*(n+1.15);
  const ct=(c.ct&&c.ct.length===n)?c.ct:null;
  let idx=0, out='';
  for(const k of tok){
    if(k.br){ out+='<br>'; continue; }
    const lit=ct? clamp((t-ct[idx])/0.09) : clamp((pos-idx)/1.25); idx++;
    const op=(CAP_DIM+(1-CAP_DIM)*lit).toFixed(3);
    if(k.cls){
      const g=clamp((lit-0.35)/0.65);
      const sh=g>0 ? `;text-shadow:0 3px 16px rgba(0,0,0,.95),0 1px 3px rgba(0,0,0,.95),0 0 ${(16*g).toFixed(1)}px rgba(${_GLOW[k.cls]||_GLOW.y},${(0.5*g).toFixed(2)})` : '';
      out+=`<span class="${k.cls}" style="opacity:${op}${sh}">${k.ch}</span>`;
    } else {
      out+=`<span style="opacity:${op}">${k.ch}</span>`;
    }
  }
  return out;
}
function capHTML(t){
  for(let i=0;i<CAPS.length;i++){
    const c=CAPS[i];
    if(t>=c.a && t<c.b){
      const fin=clamp((t-c.a)/0.11), fout=clamp((c.b-t)/0.09);
      const op=Math.min(fin,fout);
      return `<div class="cap" style="opacity:${op};transform:translateY(${(1-eo(fin))*8}px)"><div class="cap-inner">${capLit(c,t)}</div></div>`;
    }
  }
  return '';
}
function header(opts={}){
  const sim = opts.sim!==false;
  return `<div class="header">
    <div class="brand">
      <div class="logo">AI</div>
      <div><div class="brand-name">AI重构医美</div><div class="brand-sub">用 AI 重做一家医美机构</div></div>
    </div>
    <div class="hdr-right">
      <div class="ep din">001<small> / 100</small></div>
      ${sim?'<div class="sim-pill"><span class="sim-dot"></span>模拟演示 · 非真实系统</div>':'<div class="brand-sub" style="margin-top:10px;letter-spacing:2px">AI 经营笔记</div>'}
    </div>
  </div><div class="hdr-line"></div>`;
}
function stageBar(mod,ai){
  const mm=mod?`<div class="stage-mod"><b>${mod.split('|')[0]}</b>${mod.includes('|')?`<em>${mod.split('|').slice(1).join('|')}</em>`:''}</div>`:'';
  const aa=ai?`<div class="stage-ai"><span class="spark">✦</span>${ai}</div>`:'';
  return `<div class="stage-bar"><div class="dots"><i></i><i></i><i></i></div><div class="stage-title">AI 经营工作台</div>${mm}${aa}<div class="stage-tag">SIMULATION · 模拟数据</div></div>`;
}
function tracker(steps,active){
  return `<div class="track"><div class="track-h">ANALYSIS FLOW · 分析进程</div>`+
    steps.map((s,i)=>{
      const st=i<active?'done':(i===active?'active':'');
      const ic=i<active?'✓':(i===active?'●':'○');
      return `<div class="track-row ${st}"><span class="idx din">0${i+1}</span><span class="nm">${s}</span><span class="track-ic">${ic}</span></div>`;
    }).join('')+`</div>`;
}
function demoShell(t,o){
  const mod=o.module??(typeof EP_MODULE!=='undefined'?EP_MODULE:'');
  const ai=o.ai??(typeof EP_AI!=='undefined'?EP_AI:'');
  return `<div class="bg-demo"></div><div class="bg-vignette"></div>
    ${header({sim:true})}
    <div class="hl"><div class="hl-overline">${o.overline}</div><h1>${o.h1}</h1></div>
    <div class="stage">${stageBar(mod,ai)}<div class="stage-body">${o.body||''}</div></div>
    ${tracker(o.steps||[],o.active??-1)}
    <div class="pip-shadow"></div><div class="pip-fallback"></div>
    <div class="grad-bot-demo"></div>
    ${capHTML(t)}<div class="grain"></div>`;
}
function fullShell(t,o){
  return `<div class="grad-top"></div><div class="grad-bot"></div>
    ${header({sim:false})}
    ${o.overlay||''}
    ${capHTML(t)}<div class="grain"></div>`;
}
function vis(t,at,dIn,outAt,dOut,dy=18,dx=0){
  const pi=prog(t,at,dIn), po=1-prog(t,outAt,dOut);
  const o=Math.min(eo(pi),po);
  return `opacity:${clamp(o)};transform:translate(${(1-eo(pi))*dx}px,${(1-eo(pi))*dy}px);`;
}

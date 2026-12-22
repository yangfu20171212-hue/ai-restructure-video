// ---------- full-screen real person scenes ----------
function scene_s0(t){
  // V2.4 开场 5 秒钩子：主题问题浮层（与封面主标题同句） + 身份条前置（原 13.42s 才出现）
  const chip=(txt,cls,at)=>{
    const bd=(cls==='amber')?'rgba(242,169,59,.5)':'rgba(101,220,203,.45)';
    const cl=(cls==='amber')?'#FFBE64':'#82EBDB';
    const st=vis(t,at,0.42,3.98,0.2,18,0);
    return `<div style="${st}flex:1;height:100px;border-radius:22px;background:rgba(7,22,27,.74);border:1px solid ${bd};display:flex;align-items:center;justify-content:center;font-size:38px;font-weight:800;letter-spacing:1px;color:${cl};box-shadow:0 16px 40px rgba(0,0,0,.4);backdrop-filter:blur(5px)">${txt}</div>`;
  };
  const tagO=clamp(prog(t,0.15,0.5));
  const tag=`<div style="position:absolute;left:58px;top:1304px;z-index:60;opacity:${tagO};transform:translateX(${(1-eo(prog(t,0.15,0.55)))*-18}px)">
    <div style="display:flex;align-items:center;gap:20px">
      <div style="width:5px;height:104px;border-radius:3px;background:linear-gradient(180deg,#7BE7D7,#2C8C82);box-shadow:0 0 20px rgba(101,220,203,.5)"></div>
      <div>
        <div style="font-size:56px;font-weight:900;letter-spacing:4px;color:#F6FBFA;line-height:1.1;text-shadow:0 3px 12px rgba(0,0,0,.8)">李刚</div>
        <div style="font-size:25px;color:#CFE2E1;letter-spacing:1.5px;margin-top:8px;font-weight:500;text-shadow:0 2px 8px rgba(0,0,0,.85)">漾肤轻医美 创始人 <span style="color:#65DCCB;margin:0 8px">/</span> 14 年医美行业</div>
      </div>
    </div>
  </div>`;
  const ov=`<div style="position:absolute;left:58px;top:198px;width:964px;z-index:55">
    <div style="display:flex;gap:20px">${chip('店里都缺货了','amber',0.35)}${chip('还要少进货？','teal',0.55)}</div>
    <div style="${vis(t,0.85,0.45,3.98,0.2,10)}margin-top:14px;text-align:center;font-size:26px;letter-spacing:2px;color:#D9E8E7;text-shadow:0 2px 10px rgba(0,0,0,.9)">先看一组<span style="color:#6FE3D3">模拟数据</span>，再判断该不该少进货</div>
  </div>${tag}`;
  return fullShell(t,{overlay:ov});
}
function scene_s2(t){
  const o=Math.min(eo(prog(t,13.42,0.5)), 1-prog(t,18.15,0.35));
  const e=eo(prog(t,13.42,0.55));
  const tag=`<div style="position:absolute;left:58px;top:1304px;z-index:60;opacity:${clamp(o)};transform:translateX(${(1-e)*-18}px)">
    <div style="display:flex;align-items:center;gap:20px">
      <div style="width:5px;height:104px;border-radius:3px;background:linear-gradient(180deg,#7BE7D7,#2C8C82);box-shadow:0 0 20px rgba(101,220,203,.5)"></div>
      <div>
        <div style="font-size:56px;font-weight:900;letter-spacing:4px;color:#F6FBFA;line-height:1.1">李刚</div>
        <div style="font-size:25px;color:#CFE2E1;letter-spacing:1.5px;margin-top:8px;font-weight:500">漾肤轻医美 创始人 <span style="color:#65DCCB;margin:0 8px">/</span> 14 年医美行业</div>
      </div>
    </div>
  </div>`;
  return fullShell(t,{overlay:tag});
}
function scene_s5(t){ return fullShell(t,{}); }
function scene_s8(t){
  const card=(txt,cls,at)=>{
    const st=vis(t,at,0.45,83.25,0.35,20);
    return `<div style="${st}flex:1;height:104px;border-radius:20px;background:rgba(7,22,27,.72);border:1px solid ${cls==='amber'?'rgba(242,169,59,.45)':'rgba(101,220,203,.42)'};display:flex;align-items:center;justify-content:center;gap:14px;font-size:33px;font-weight:700;color:${cls==='amber'?'#FFBE64':'#82EBDB'};box-shadow:0 16px 40px rgba(0,0,0,.35);backdrop-filter:blur(4px)">${txt}</div>`;
  };
  const ov=`<div style="position:absolute;left:58px;top:204px;width:964px;z-index:55">
    <div style="display:flex;gap:22px">
      ${card('需求掉了一半？','amber',75.97)}
      ${card('库存没跟上？','teal',78.45)}
    </div>
    <div style="${vis(t,80.35,0.45,83.25,0.35,10)}margin-top:16px;text-align:center;font-size:25px;letter-spacing:2px;color:#D9E8E7;text-shadow:0 2px 10px rgba(0,0,0,.9)">光看出库表，<span style="color:#FFB558">下不了这个结论</span></div>
  </div>`;
  return fullShell(t,{overlay:ov});
}
function scene_s13(t){
  const chips=[['哪天没人要？','mint',136.15],['哪天没得卖？','amber',137.11],['哪天要提前到货？','yellow',138.07]];
  const colors={mint:['rgba(123,227,180,.45)','#8DEEC5'],amber:['rgba(242,169,59,.5)','#FFB558'],yellow:['rgba(244,210,122,.5)','#FFDF8C']};
  const chipsHtml=chips.map(([txt,c,at])=>{
    const st=vis(t,at,0.4,142.0,0.25,16);
    const [bd,cl]=colors[c];
    return `<div style="${st}flex:1;height:92px;border-radius:18px;background:rgba(6,20,24,.74);border:1px solid ${bd};display:flex;align-items:center;justify-content:center;font-size:28px;font-weight:700;color:${cl};letter-spacing:.5px;backdrop-filter:blur(4px)">${txt}</div>`;
  }).join('');
  const closeSt=vis(t,139.42,0.5,142.0,0.3,22);
  const close=`<div style="${closeSt}position:absolute;left:70px;top:1168px;width:940px;height:144px;border-radius:26px;background:linear-gradient(135deg,rgba(8,28,33,.9),rgba(8,24,29,.72));border:1px solid rgba(101,220,203,.32);box-shadow:0 26px 60px rgba(0,0,0,.55);display:flex;align-items:center;justify-content:center;gap:18px;backdrop-filter:blur(6px);z-index:58">
    <div style="font-size:62px;font-weight:900;letter-spacing:2px;color:#F5FAF9">用 <span style="color:#6FE3D3">AI</span> 重构<span style="color:#FFDF8C">管理流程</span></div>
  </div>`;
  return fullShell(t,{overlay:`<div style="position:absolute;left:58px;top:204px;width:964px;display:flex;gap:18px;z-index:55">${chipsHtml}</div>${close}`});
}
function scene_s1(t){
  const showAI=t>=6.85;
  const conf=prog(t,11.56,0.3);
  const WHO={'店长':{av:'店',grad:'linear-gradient(140deg,#F7BC62,#D9822E)',fg:'#2B1603'},'咨询师':{av:'咨',grad:'linear-gradient(140deg,#8FC3F0,#3F76B8)',fg:'#0B1E33'}};
  const msg=(at,who,txt,extra='')=>{
    const ppl=WHO[who];
    const st=pop(t,at,0.38,14,0.9);
    return `<div style="${st}display:flex;gap:12px;align-items:flex-start;margin-bottom:16px">
      <div style="width:44px;height:44px;border-radius:14px;background:${ppl.grad};color:${ppl.fg};font-size:21px;font-weight:900;display:flex;align-items:center;justify-content:center;flex:none;box-shadow:0 6px 14px rgba(0,0,0,.28)">${ppl.av}</div>
      <div style="max-width:332px">
        <div style="font-size:16px;color:#7E9FA4;margin:1px 0 6px 2px;letter-spacing:1px">${who}</div>
        <div style="padding:13px 17px;border-radius:4px 18px 18px 18px;background:#173A42;border:1px solid rgba(255,255,255,.07);font-size:25px;line-height:1.42;color:#E9F4F2;font-weight:500;${extra}">${txt}</div>
      </div>
    </div>`;
  };
  const left=`<div style="position:absolute;left:0;top:2px;width:440px;height:604px;border-radius:24px;background:rgba(6,22,27,.78);border:1px solid rgba(255,255,255,.08);overflow:hidden;box-shadow:0 20px 50px rgba(0,0,0,.3)">
    <div style="height:62px;display:flex;align-items:center;gap:12px;padding:0 22px;border-bottom:1px solid rgba(255,255,255,.07);background:rgba(255,255,255,.02)">
      <div style="width:34px;height:34px;border-radius:10px;background:rgba(242,169,59,.18);border:1px solid rgba(242,169,59,.4);color:#FFB558;display:flex;align-items:center;justify-content:center;font-size:17px;font-weight:900">群</div>
      <div style="font-size:23px;font-weight:700;color:#E8F3F1;white-space:nowrap">漾肤 · 门店群 <span style="color:#7A9CA1;font-weight:400;font-size:20px">（4）</span></div>
      <div style="margin-left:auto;font-size:18px;color:#6C8D92" class="din">09:14</div>
    </div>
    <div style="padding:24px 20px 10px">
      <div style="text-align:center;font-size:17px;color:#5F8086;margin-bottom:14px;letter-spacing:1px">${t>=4.55?'今天 09:12':'正在输入…'}</div>
      ${msg(4.55,'店长','姐，玻尿酸只剩 <b style="color:#FFB558">6 盒</b>了')}
      ${msg(5.32,'店长','这个货到底<span style="color:#FFB558">什么时候能到</span>？','border-color:rgba(242,169,59,.55);background:rgba(242,169,59,.12);font-weight:700;')}
      ${msg(6.12,'咨询师','周六还有 <b style="color:#FFD98A">18 支玻尿酸</b>')}
    </div>
    <div style="position:absolute;left:0;bottom:0;width:100%;height:58px;border-top:1px solid rgba(255,255,255,.06);display:flex;align-items:center;padding:0 22px;color:#5F8086;font-size:19px">对方正在输入…<span class="din" style="margin-left:6px;letter-spacing:2px">···</span></div>
  </div>`;
  const analyzing=t>=6.85 && t<8.58;
  const aiContent=analyzing?`
      <div style="height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:22px">
        <div style="width:84px;height:84px;border-radius:50%;border:1px solid rgba(101,220,203,.35);display:flex;align-items:center;justify-content:center;color:#65DCCB;font-size:36px;background:rgba(101,220,203,.07)">✦</div>
        <div style="font-size:24px;color:#B9D6D3;letter-spacing:1px">正在分析 9 月出库数据<span class="din" style="letter-spacing:3px;margin-left:4px">${'.'.repeat(1+Math.floor((t*2.6)%3))}</span></div>
        <div style="width:280px;height:5px;border-radius:3px;background:rgba(255,255,255,.08);overflow:hidden"><div style="height:100%;width:${Math.min(100,((t-6.85)/1.6)*100)}%;background:linear-gradient(90deg,#2E8F86,#65DCCB);border-radius:3px"></div></div>
        <div style="font-size:19px;color:#6C8D92">读取 28 天 · 56 条记录</div>
      </div>`:showAI?`
      <div style="display:flex;align-items:baseline;justify-content:space-between">
        <div style="font-size:22px;color:#8FA9AE;letter-spacing:1px">近 4 周出库量</div>
        <div style="font-size:18px;color:#5F8086">9 月 vs 8 月</div>
      </div>
      <div style="display:flex;align-items:flex-end;gap:10px;margin-top:2px;${pop(t,8.66,0.42,12,0.9)}">
        <div class="din" style="font-size:76px;line-height:1.05;color:#FFB558">−50<span style="font-size:46px">%</span></div>
        <div style="font-size:20px;color:#9CB6B9;padding-bottom:12px">用量下降</div>
      </div>
      <div style="height:1px;background:linear-gradient(90deg,rgba(255,255,255,.12),rgba(255,255,255,.02));margin:20px 0 18px"></div>
      <div style="font-size:22px;color:#8FA9AE;letter-spacing:1px">建议下月采购</div>
      <div style="display:flex;align-items:flex-end;gap:12px;margin-top:2px;${pop(t,10.04,0.45,14,0.88)}">
        <div class="din" style="font-size:104px;line-height:1;color:#65DCCB;text-shadow:0 0 34px rgba(101,220,203,.35)"><span class="tnum">${t>=10.08?cnt(t,10.08,0.55,56,28):'—'}</span><span style="font-size:40px;margin-left:6px">盒</span></div>
        <div style="padding-bottom:13px;font-size:20px;color:#8FA9AE">上月 56 盒<br><span style="color:#FFB558">下调 28 盒</span></div>
      </div>
      <div style="margin-top:16px;display:flex;align-items:flex-start;gap:9px;font-size:18px;color:#87A3A6;line-height:1.4;${rise(t,10.75,0.4,8)}"><span style="width:7px;height:7px;border-radius:50%;background:#F2A93B;margin-top:8px;flex:none"></span>仅基于出库表 · 未核对库存流水</div>
    `:`
      <div style="height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:20px;opacity:.8">
        <div style="width:78px;height:78px;border-radius:50%;border:1px solid rgba(101,220,203,.3);display:flex;align-items:center;justify-content:center;color:#65DCCB;font-size:34px;background:rgba(101,220,203,.06)">✦</div>
        <div style="font-size:23px;color:#8FA9AE;letter-spacing:1px">读取 9 月出库表<span class="din" style="letter-spacing:3px;margin-left:4px">${'.'.repeat(1+Math.floor((t*2.2)%3))}</span></div>
        <div style="width:260px;height:5px;border-radius:3px;background:rgba(255,255,255,.07);overflow:hidden"><div style="height:100%;width:${Math.min(100,((t-4.2)/2.6)*100)}%;background:linear-gradient(90deg,#2E8F86,#65DCCB);border-radius:3px"></div></div>
      </div>`;
  const right=`<div style="position:absolute;left:476px;top:2px;width:440px;height:604px;border-radius:24px;background:linear-gradient(160deg,rgba(18,52,60,.92),rgba(8,26,32,.9));border:1px solid rgba(101,220,203,${showAI?0.34:0.16});overflow:hidden;box-shadow:0 20px 50px rgba(0,0,0,.3), inset 0 1px 0 rgba(255,255,255,.05)">
    <div style="height:62px;display:flex;align-items:center;gap:12px;padding:0 22px;border-bottom:1px solid rgba(255,255,255,.07);background:rgba(101,220,203,.04)">
      <div style="width:34px;height:34px;border-radius:10px;background:linear-gradient(140deg,#7FE7D6,#2FA99B);color:#04211E;display:flex;align-items:center;justify-content:center;font-size:19px;font-weight:900">✦</div>
      <div style="font-size:24px;font-weight:700;color:#E8F3F1">AI 采购建议</div>
      <div style="margin-left:auto;font-size:16px;color:#65DCCB;border:1px solid rgba(101,220,203,.3);padding:3px 9px;border-radius:999px;letter-spacing:1px">自动生成</div>
    </div>
    <div style="padding:26px 26px 20px;height:calc(100% - 62px)">${aiContent}</div>
  </div>`;
  const modal = conf>0?`<div style="position:absolute;left:-36px;top:-74px;right:-36px;bottom:-24px;border-radius:30px;background:rgba(4,16,20,.8);backdrop-filter:blur(3px);z-index:30;opacity:${clamp(conf*1.3)};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:22px">
      <div style="display:flex;gap:16px;${pop(t,11.62,0.4,16,0.9)}">
        <span class="pill amber" style="font-size:23px;padding:8px 18px">店长：赶紧补货</span>
        <span class="pill teal" style="font-size:23px;padding:8px 18px">AI：只进 28 盒</span>
      </div>
      <div style="font-size:112px;font-weight:900;letter-spacing:4px;line-height:1.1;${pop(t,11.6,0.5,24,0.86)}">听<span style="color:#FFDF8C">谁的</span><span style="color:#F2A93B">？</span></div>
      <div style="font-size:24px;color:#9DB8BC;letter-spacing:4px;${rise(t,11.78,0.4,10)}">14 年经验 <span style="color:#5F8086;margin:0 10px">VS</span> 4 周数据</div>
    </div>`:'';
  const body=left+right+modal;
  const h1 = t<11.56 ? '店长在催货，<br><span class="t">AI</span> 却让我<span class="y">少进货</span>' : '听<span class="y">店长</span>的，<br>还是听 <span class="t">AI</span> 的？';
  return demoShell(t,{
    overline:'经营难题 001 · 耗材备货',
    h1,
    body,
    steps:['店长在催货','AI 给出建议','老板来判断'],
    active: t<6.9?0:(t<11.56?1:2)
  });
}
function scene_s3(t){
  // ---- Phase A: import files
  const fa=1-prog(t,21.35,0.32);
  const fileCard=(name,meta,at,extra='')=>{
    const st=pop(t,at,0.45,22,0.9);
    return `<div style="${st}width:360px;height:212px;border-radius:24px;background:linear-gradient(155deg,rgba(20,56,64,.95),rgba(10,30,36,.95));border:1px solid rgba(101,220,203,.26);padding:24px 26px;box-shadow:0 22px 50px rgba(0,0,0,.35);position:relative">
      <div style="display:flex;gap:18px;align-items:center">
        <div style="width:62px;height:74px;border-radius:8px;background:linear-gradient(150deg,#1E5C62,#123C43);border:1px solid rgba(101,220,203,.4);position:relative;flex:none">
          <div style="position:absolute;right:0;top:0;width:18px;height:18px;background:#65DCCB;clip-path:polygon(0 0,100% 100%,100% 0);opacity:.65"></div>
          <div style="position:absolute;left:12px;top:30px;width:36px;height:3px;background:rgba(160,240,228,.55);border-radius:2px"></div>
          <div style="position:absolute;left:12px;top:40px;width:26px;height:3px;background:rgba(160,240,228,.35);border-radius:2px"></div>
          <div style="position:absolute;left:12px;top:50px;width:32px;height:3px;background:rgba(160,240,228,.35);border-radius:2px"></div>
        </div>
        <div><div style="font-size:27px;font-weight:700;color:#F0F8F6;letter-spacing:.3px">${name}</div><div style="font-size:19px;color:#8FA9AE;margin-top:8px">${meta}</div></div>
      </div>
      <div style="position:absolute;left:26px;right:26px;bottom:22px;display:flex;align-items:center;gap:8px;font-size:19px;color:#7BE3B4"><span style="width:8px;height:8px;border-radius:50%;background:#7BE3B4;box-shadow:0 0 8px rgba(123,227,180,.7)"></span>${extra||'已读取 · 28 条记录'}</div>
    </div>`;
  };
  const phaseA=`<div style="position:absolute;inset:0;opacity:${clamp(fa)}">
    <div style="display:flex;justify-content:center;margin-top:22px;${rise(t,18.62,0.4,10)}"><span class="pill teal" style="font-size:21px">模拟数据 · 玻尿酸 1ml · 连续两个月</span></div>
    <div style="display:flex;justify-content:center;gap:44px;margin-top:52px">${fileCard('出库表_08月.xlsx','8 月 · 4 周 · 4 条周汇总',18.72)}${fileCard('出库表_09月.xlsx','9 月 · 4 周 · 4 条周汇总',19.02)}</div>
    <div style="margin-top:44px;text-align:center;${rise(t,20.55,0.5,12)}">
      <div style="display:inline-flex;align-items:center;gap:16px;padding:16px 28px;border-radius:18px;background:rgba(101,220,203,.07);border:1px solid rgba(101,220,203,.22);font-size:25px;color:#CFE5E2;letter-spacing:1px">
        <span class="teal" style="font-family:DIN">→</span> 摊开看：<span style="color:#F4FAF9;font-weight:700">日期 · 品种 · 出库量</span>
      </div>
    </div>
  </div>`;
  // ---- Phase B: bars
  const ch=prog(t,21.6,0.42);
  const p1=eo(prog(t,23.15,0.95)), p2=eo(prog(t,27.77,0.8));
  const base=478, maxH=336; // 56 boxes (plot coords)
  const bh1=maxH*p1, bh2=(maxH*28/56)*p2;
  const grid=[0,14,28,42,56].map(v=>{
    const y=base-(maxH*v/56);
    return `<div style="position:absolute;left:84px;right:14px;top:${y}px;height:1px;background:${v===0?'rgba(255,255,255,.22)':'rgba(255,255,255,.065)'}"></div>
            <div class="din" style="position:absolute;left:22px;width:50px;text-align:right;top:${y-11}px;font-size:18px;color:#6C8D92">${v}</div>`;
  }).join('');
  const ticks=(x)=>[0,1,2,3].map(i=>`<div style="position:absolute;left:${x+i*38}px;top:${base+40}px;width:38px;text-align:center;font-size:14px;color:#6C8D92">W${i+1}</div>`).join('');
  const chart=`<div style="position:absolute;inset:0;opacity:${clamp(ch)}">
    <div style="display:flex;align-items:center;gap:16px;height:52px">
      <div style="width:46px;height:46px;border-radius:13px;background:rgba(101,220,203,.12);border:1px solid rgba(101,220,203,.3);display:flex;align-items:center;justify-content:center;color:#65DCCB;font-size:23px;font-weight:700">玻</div>
      <div><div style="font-size:27px;font-weight:700;color:#F2F9F7">玻尿酸 <span style="font-size:21px;color:#93AFB2;font-weight:400">（1ml · 1 支装）</span></div></div>
      <div style="margin-left:auto;font-size:20px;color:#8FA9AE;border:1px solid rgba(255,255,255,.1);border-radius:999px;padding:6px 16px">统计周期：4 周 / 月</div>
    </div>
    <div style="position:absolute;left:0;top:70px;width:100%;height:540px">
      ${grid}
      <!-- left bar -->
      <div style="position:absolute;left:236px;bottom:${540-base}px;width:152px;height:${bh1}px;border-radius:14px 14px 4px 4px;background:linear-gradient(180deg,#7BE7D7 0%,#3BB3A6 55%,#1F7F77 100%);box-shadow:0 0 44px rgba(101,220,203,.28), inset 0 1px 0 rgba(255,255,255,.4);opacity:${p1>0?1:0}">
        ${[1,2,3].map(i=>`<div style="position:absolute;left:0;right:0;top:${i*25}%;height:1px;background:rgba(4,28,30,.28)"></div>`).join('')}
      </div>
      <div style="position:absolute;left:236px;top:${base-bh1-96}px;width:152px;text-align:center;opacity:${clamp(prog(t,23.25,0.3))}">
        <span class="din tnum" style="font-size:82px;color:#F4FBFA;line-height:1">${cnt(t,23.15,0.95,0,56)}</span><span style="font-size:28px;color:#A9C9C6;margin-left:5px">盒</span>
      </div>
      <div style="position:absolute;left:201px;top:${base+8}px;width:222px;text-align:center;white-space:nowrap;font-size:26px;font-weight:700;color:#EAF5F3;opacity:${clamp(prog(t,23.15,0.3))}">上个月 <span style="font-weight:400;color:#8FA9AE;font-size:21px">· 8 月</span></div>
      <!-- right bar -->
      <div style="position:absolute;left:568px;bottom:${540-base}px;width:152px;height:${Math.max(4,maxH*28/56*p2)}px;border-radius:14px 14px 4px 4px;background:linear-gradient(180deg,#8FD3DE 0%,#4E9FB2 55%,#2A6C80 100%);box-shadow:0 0 44px rgba(108,190,210,.22), inset 0 1px 0 rgba(255,255,255,.35);opacity:${p2>0?1:0}">
        ${[1,2,3].map(i=>`<div style="position:absolute;left:0;right:0;top:${i*25}%;height:1px;background:rgba(4,28,30,.2)"></div>`).join('')}
      </div>
      <!-- placeholder -->
      <div style="position:absolute;left:568px;bottom:${540-base}px;width:152px;height:${maxH*28/56}px;border-radius:14px 14px 4px 4px;border:2px dashed rgba(143,211,222,.35);opacity:${clamp(prog(t,25.77,0.3))*(1-prog(t,27.77,0.25))}"></div>
      <div style="position:absolute;left:568px;top:${base-bh2-96}px;width:152px;text-align:center;opacity:${clamp(prog(t,27.82,0.25))}">
        <span class="din tnum" style="font-size:82px;color:#F4FBFA;line-height:1">${cnt(t,27.77,0.8,0,28)}</span><span style="font-size:28px;color:#A9C9C6;margin-left:5px">盒</span>
      </div>
      <div style="position:absolute;left:533px;top:${base+8}px;width:222px;text-align:center;white-space:nowrap;font-size:26px;font-weight:700;color:#EAF5F3;opacity:${clamp(prog(t,25.77,0.3))}">这个月 <span style="font-weight:400;color:#8FA9AE;font-size:21px">· 9 月</span></div>
      ${ticks(236)}${ticks(568)}
      <!-- delta badge -->
      <div style="position:absolute;left:400px;top:196px;${pop(t,28.25,0.45,12,0.8)}">
        <div style="width:156px;height:86px;border-radius:20px;background:rgba(242,169,59,.14);border:1px solid rgba(242,169,59,.55);display:flex;align-items:center;justify-content:center;box-shadow:0 10px 30px rgba(0,0,0,.35)">
          <span class="din" style="font-size:50px;color:#FFB558">−50%</span>
        </div>
      </div>
    </div>
  </div>`;
  const h1 = t<22.3 ? '先摊开两个月的<br><span class="t">出库数据</span>' : '同一种耗材，<br>用量<span class="y">差了一半</span>';
  return demoShell(t,{overline:'第一步 · 看清用量',h1,body:phaseA+chart,steps:['导出出库表','读懂用量','提出疑问'],active:t<21.6?0:1});
}
function scene_s4(t){
  const prompt='这个月采购多少盒？按最近 4 周的用量，做下个月的采购计划。';
  const nchar=Math.floor(clamp((t-29.55)/2.5)*prompt.length);
  const typed=prompt.slice(0,nchar);
  const typingDone=t>=32.1;
  const promptCard=`<div style="position:absolute;left:0;top:4px;width:100%;height:124px;border-radius:22px;background:rgba(6,22,27,.82);border:1px solid rgba(101,220,203,.26);padding:18px 24px;box-shadow:0 16px 40px rgba(0,0,0,.28)">
    <div style="display:flex;align-items:center;gap:10px;font-size:18px;letter-spacing:2px;color:#7A9CA1"><span class="teal">›_</span> 输入经营问题 ${t>=32.1?`<span style="margin-left:auto;font-size:17px;letter-spacing:.5px;color:#F3B55B;border:1px solid rgba(242,169,59,.4);border-radius:999px;padding:3px 12px;${pop(t,32.27,0.35,6)}">上下文：出库表_09月.xlsx（唯一）</span>`:''}</div>
    <div style="margin-top:10px;font-size:28px;color:#EFF8F6;line-height:1.35;font-weight:500">${typed}${t<32.1?'<span style="display:inline-block;width:3px;height:30px;background:#65DCCB;vertical-align:-4px;margin-left:2px;opacity:'+(Math.floor(t*3)%2?0.2:1)+'"></span>':''}</div>
  </div>`;
  const steps=[['近 4 周出库','28 盒','35.25'],['周均用量','7 盒 / 周','35.85'],['推算下月','4 周 × 7','36.45']];
  const doneCount=steps.filter(s=>t>=parseFloat(s[2])).length;
  const analysisBody = t<35.05 ? `
      <div style="height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px">
        <div style="font-size:25px;color:#B9D6D3;letter-spacing:1px">读取 9 月出库表，理解用量趋势<span class="din" style="letter-spacing:3px;margin-left:4px">${'.'.repeat(1+Math.floor((t*2.6)%3))}</span></div>
        <div style="width:420px;height:6px;border-radius:3px;background:rgba(255,255,255,.08);overflow:hidden"><div style="height:100%;width:${clamp((t-32.3)/2.7)*100}%;background:linear-gradient(90deg,#2E8F86,#65DCCB);border-radius:3px"></div></div>
      </div>` : `<div style="display:flex;align-items:center;gap:12px;height:100%">
        ${steps.map((s,i)=>{const at=parseFloat(s[2]);return `<div style="${pop(t,at,0.4,14,0.88)}flex:1;height:158px;border-radius:18px;background:${i===2?'rgba(101,220,203,.12)':'rgba(255,255,255,.035)'};border:1px solid ${i===2?'rgba(101,220,203,.45)':'rgba(255,255,255,.08)'};padding:20px 18px;display:flex;flex-direction:column;justify-content:center">
          <div style="font-size:20px;color:#8FA9AE;letter-spacing:.5px">${s[0]}</div>
          <div class="din" style="font-size:${i===2?'46px':'52px'};color:${i===2?'#65DCCB':'#F2F8F7'};margin-top:8px;line-height:1.1">${s[1]}</div>
        </div>${i<2?`<div style="font-size:30px;color:#4F747A;flex:none">→</div>`:''}`;}).join('')}
      </div>`;
  const analysis=`<div style="position:absolute;left:0;top:150px;width:100%;height:222px;border-radius:22px;background:rgba(9,29,35,.62);border:1px solid rgba(255,255,255,.07);padding:18px 22px">
    <div style="display:flex;align-items:center;gap:10px;height:30px"><span style="width:8px;height:8px;border-radius:50%;background:${t<38?'#65DCCB':'#7BE3B4'};box-shadow:0 0 8px rgba(101,220,203,.8)"></span><span style="font-size:21px;letter-spacing:2px;color:#A9C6C4">AI 分析过程</span><span style="margin-left:auto;font-size:18px;color:#6C8D92">仅基于出库表 · 4 周周汇总</span></div>
    <div style="height:160px;margin-top:8px">${analysisBody}</div>
  </div>`;
  const res=prog(t,37.99,0.5);
  const result=`<div style="${rise(t,37.98,0.55,26,0,0.02)}position:absolute;left:0;top:394px;width:100%;height:204px;border-radius:24px;background:linear-gradient(135deg,rgba(101,220,203,.16),rgba(101,220,203,.04) 55%,rgba(8,28,34,.6));border:1px solid rgba(101,220,203,.42);padding:18px 26px;overflow:hidden">
    <div style="display:flex;align-items:center;gap:22px;height:104px">
      <div style="flex:none">
        <div style="font-size:21px;letter-spacing:2px;color:#9EC9C4">AI 建议采购 · 下月参考量</div>
        <div style="display:flex;align-items:flex-end;gap:10px;margin-top:2px"><span class="din" style="font-size:94px;line-height:1;color:#65DCCB;text-shadow:0 0 34px rgba(101,220,203,.35)">28</span><span style="font-size:32px;color:#BFE6E0;padding-bottom:12px">盒</span></div>
      </div>
      <div style="margin-left:auto;text-align:right;padding-right:6px">
        <div style="font-size:21px;color:#8FA9AE">对比上月 56 盒</div>
        <div class="din" style="font-size:40px;color:#FFB558;margin-top:4px">↓ 50%</div>
      </div>
    </div>
    <div style="display:flex;align-items:center;gap:10px;margin-top:2px;padding-top:12px;border-top:1px dashed rgba(255,255,255,.14)">
      <span style="font-size:19px;color:#8FA9AE;letter-spacing:1px;flex:none">它没看到的：</span>
      ${['缺货日','库存流水','改期预约'].map((x,i)=>{const at=39.62+i*0.28;return `<span style="${pop(t,at,0.35,8,0.9)}font-size:20px;color:#FFB558;border:1px solid rgba(242,169,59,.45);background:rgba(242,169,59,.08);border-radius:9px;padding:5px 12px">✕ ${x}</span>`;}).join('')}
    </div>
  </div>`;
  const h1 = t<32.25 ? '那这个月，<br>到底<span class="y">采购多少盒</span>？' : '只给出库表，<br><span class="t">AI</span> 会怎么算？';
  return demoShell(t,{overline:'第二步 · 让 AI 先算一遍',h1,body:promptCard+analysis+result,steps:['导出出库表','读懂用量','让 AI 试算'],active:t<35.05?2:2});
}
function scene_s6(t){
  // ============ Phase A: second table + join ============
  const fa=Math.min(clamp(prog(t,45.95,0.3)), 1-prog(t,52.35,0.32));
  const joinOn=t>=49.86;
  const rowsL=[['09-01','2'],['09-02','2'],['09-03','0'],['09-04','0'],['09-05','0'],['09-06','2']];
  const rowsR=[['09-01','6','0','2','4'],['09-02','4','0','2','2'],['09-03','2','0','2','0'],['09-04','0','0','0','0'],['09-05','0','0','0','0'],['09-06','0','3','2','1']];
  const rowL=rowsL.map((r,i)=>{const st=rise(t,46.5+i*0.06,0.35,8);return `<div style="${st}display:flex;height:44px;align-items:center;border-top:1px solid rgba(255,255,255,.05);font-size:21px">
    <div style="width:150px;padding-left:8px;color:${joinOn?'#7FE7D7':'#B9D3D1'};font-family:DIN;font-size:21px;${joinOn?'background:rgba(101,220,203,.10);height:100%;display:flex;align-items:center;':''}">${r[0]}</div>
    <div style="flex:1;text-align:center;font-family:DIN;font-size:23px;color:${r[1]==='0'?'#F2A93B':'#EAF5F3'}">${r[1]}</div>
  </div>`;}).join('');
  const rowR=rowsR.map((r,i)=>{const st=rise(t,48.15+i*0.07,0.35,8);return `<div style="${st}display:flex;height:44px;align-items:center;border-top:1px solid rgba(255,255,255,.05);font-family:DIN;font-size:21px">
    <div style="width:120px;padding-left:8px;color:${joinOn?'#7FE7D7':'#B9D3D1'};${joinOn?'background:rgba(101,220,203,.10);height:100%;display:flex;align-items:center;':''}">${r[0]}</div>
    <div style="width:62px;text-align:center;color:#C7DEDC">${r[1]}</div>
    <div style="width:62px;text-align:center;color:#7BE3B4">${r[2]}</div>
    <div style="width:62px;text-align:center;color:#C7DEDC">${r[3]}</div>
    <div style="width:68px;text-align:center;color:${r[4]==='0'?'#F2A93B':'#EAF5F3'}">${r[4]}</div>
  </div>`;}).join('');
  const phaseA=`<div style="position:absolute;inset:0;opacity:${clamp(fa)}">
    <div style="${pop(t,46.02,0.45,14,0.92)}height:74px;border-radius:20px;background:linear-gradient(135deg,rgba(101,220,203,.13),rgba(9,29,35,.7));border:1px solid rgba(101,220,203,.28);display:flex;align-items:center;gap:16px;padding:0 22px">
      <div style="width:44px;height:52px;border-radius:7px;background:linear-gradient(150deg,#1E5C62,#123C43);border:1px solid rgba(101,220,203,.4);position:relative;flex:none">
        <div style="position:absolute;left:9px;top:22px;width:24px;height:3px;background:rgba(160,240,228,.55);border-radius:2px"></div>
        <div style="position:absolute;left:9px;top:31px;width:17px;height:3px;background:rgba(160,240,228,.35);border-radius:2px"></div>
      </div>
      <div><div style="font-size:25px;font-weight:700;color:#F0F8F6">每日库存流水_09月.xlsx</div><div style="font-size:18px;color:#8FA9AE;margin-top:3px">28 行 · 日期 / 期初 / 入库 / 出库 / 结存</div></div>
      <div style="margin-left:auto;font-size:20px;color:#7BE3B4;display:flex;align-items:center;gap:8px"><span style="width:8px;height:8px;border-radius:50%;background:#7BE3B4"></span>已读取</div>
    </div>
    <div style="position:absolute;left:0;top:94px;width:424px;height:356px;border-radius:20px;background:rgba(6,22,27,.72);border:1px solid rgba(255,255,255,.08);overflow:hidden">
      <div style="height:50px;display:flex;align-items:center;padding:0 18px;gap:10px;background:rgba(255,255,255,.025);border-bottom:1px solid rgba(255,255,255,.06)"><span style="font-size:22px;font-weight:700;color:#EAF5F3">出库表</span><span style="font-size:18px;color:#7A9CA1">玻尿酸 · 9 月 · 月汇总</span></div>
      <div style="display:flex;height:38px;align-items:center;font-size:18px;color:#7A9CA1;background:rgba(255,255,255,.02)"><div style="width:150px;padding-left:8px">日期</div><div style="flex:1;text-align:center">出库量（盒）</div></div>
      ${rowL}
    </div>
    <div style="position:absolute;left:476px;top:94px;width:424px;height:356px;border-radius:20px;background:rgba(6,22,27,.72);border:1px solid rgba(255,255,255,.08);overflow:hidden">
      <div style="height:50px;display:flex;align-items:center;padding:0 18px;gap:10px;background:rgba(255,255,255,.025);border-bottom:1px solid rgba(255,255,255,.06)"><span style="font-size:22px;font-weight:700;color:#EAF5F3">库存流水</span><span style="font-size:18px;color:#7A9CA1">玻尿酸 · 9 月 · 每日</span></div>
      <div style="display:flex;height:38px;align-items:center;font-size:18px;color:#7A9CA1;background:rgba(255,255,255,.02)"><div style="width:120px;padding-left:8px">日期</div><div style="width:62px;text-align:center">期初</div><div style="width:62px;text-align:center;color:#7BE3B4">入库</div><div style="width:62px;text-align:center">出库</div><div style="width:68px;text-align:center">结存</div></div>
      ${rowR}
    </div>
    ${joinOn?`<div style="${pop(t,49.9,0.4,10,0.6)}position:absolute;left:442px;top:196px;width:64px;z-index:5;text-align:center">
      <div style="width:64px;height:64px;border-radius:50%;background:#0F3038;border:1px solid rgba(101,220,203,.6);box-shadow:0 0 26px rgba(101,220,203,.35);display:flex;align-items:center;justify-content:center;font-size:27px;color:#65DCCB">⇄</div>
      <div style="margin-top:8px;font-size:13px;letter-spacing:.5px;color:#7FE7D7;white-space:nowrap">按日期</div>
    </div>`:''}
    <div style="position:absolute;left:0;top:472px;width:100%;height:64px;border-radius:18px;background:rgba(101,220,203,.08);border:1px solid rgba(101,220,203,.28);display:flex;align-items:center;justify-content:center;gap:14px;${rise(t,50.15,0.45,10)}">
      <span style="color:#65DCCB;font-size:24px">✓</span><span style="font-size:24px;color:#DDF2EF;letter-spacing:1px">按日期匹配：<span class="din" style="font-size:28px;color:#65DCCB">${cnt(t,50.15,0.8,0,28)} / 28</span> 天 · 已关联每日库存状态</span>
    </div>
  </div>`;
  // ============ Phase B: 4 classification rules ============
  const fb=prog(t,52.5,0.42);
  const rule=(title,color,desc,cells,at,cols,note='')=>{
    const st=pop(t,at,0.45,20,0.94);
    return `<div style="${st}position:relative;border-radius:22px;background:rgba(8,26,32,.72);border:1px solid ${cols.bd};padding:22px 24px;height:224px;overflow:hidden">
      <div style="display:flex;align-items:center;gap:12px">
        <span style="width:12px;height:12px;border-radius:50%;background:${cols.dot};box-shadow:0 0 12px ${cols.dot}"></span>
        <span style="font-size:31px;font-weight:900;color:${cols.txt};letter-spacing:.5px">${title}</span>
        <span style="margin-left:auto;font-size:17px;color:${cols.txt};border:1px solid ${cols.bd};padding:3px 11px;border-radius:999px">${note||cols.tag}</span>
      </div>
      <div style="margin-top:10px;font-size:22px;color:#B8D2D0;line-height:1.4">${desc}</div>
      <div style="position:absolute;left:24px;right:24px;bottom:20px;display:flex;gap:8px">${cells.map((c,i)=>`<div style="flex:1;height:40px;border-radius:9px;background:${cols.cell};border:1px solid ${cols.bd};display:flex;align-items:center;justify-content:center;font-family:DIN;font-size:19px;color:${cols.txt}">${c}</div>`).join('')}</div>
    </div>`;
  };
  const mint={dot:'#7BE3B4',txt:'#8DEEC5',bd:'rgba(123,227,180,.35)',cell:'rgba(123,227,180,.10)',tag:'正常可售'};
  const amber={dot:'#F2A93B',txt:'#FFB558',bd:'rgba(242,169,59,.38)',cell:'rgba(242,169,59,.10)',tag:'当天断货'};
  const red={dot:'#F0704A',txt:'#FF9677',bd:'rgba(240,112,74,.4)',cell:'rgba(240,112,74,.10)',tag:'全天无货'};
  const gray={dot:'#8FA9AE',txt:'#C2D4D6',bd:'rgba(160,185,190,.32)',cell:'rgba(160,185,190,.06)',tag:'单独标注'};
  const phaseB=`<div style="position:absolute;inset:0;opacity:${clamp(fb)};transform:translateY(${(1-eo(fb))*18}px)">
    <div style="display:flex;align-items:center;gap:12px;height:44px">
      <span style="font-size:25px;font-weight:700;color:#EAF5F3;letter-spacing:1px">按日判定 · 4 种库存状态</span>
      <span style="font-size:18px;color:#8FA9AE">先分类，再计算</span>
      <span style="${pop(t,56.79,0.4,8,0.9)}margin-left:auto;font-size:19px;color:#FFDF8C;border:1px solid rgba(244,210,122,.45);background:rgba(244,210,122,.08);padding:5px 14px;border-radius:999px;letter-spacing:.5px">3 类分开算 · 1 类单独标注</span>
    </div>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:18px;margin-top:18px">
      ${rule('全天有货',mint,'当天结存始终 &gt; 0，可正常销售',['2','2','1','1'],52.63,mint)}
      ${rule('中途用完',amber,'当天有出库，但中途断货',['2','0','0','0'],53.91,amber)}
      ${rule('开门就没货',red,'期初库存 = 0，全天无货可卖',['0','0','0','0'],55.31,red)}
      ${rule('记录不全',gray,'缺日期 / 缺结存 → 单独标注',['?','?','?','?'],57.91,gray)}
    </div>
  </div>`;
  const h1 = t<52.5 ? '再补一张表：<br>每天的<span class="t">库存流水</span>' : '两张表按日期对上，<br>先分清 <span class="y">4 种状态</span>';
  const active = t<48.0?0:(t<52.5?1:2);
  return demoShell(t,{overline:'第三步 · 补上库存视角',h1,body:phaseA+phaseB,steps:['出库表（月）','库存流水（日）','逐日分类'],active});
}
function scene_s7(t){
  const sep=65.97; // switch to September
  const isSep=t>=sep;
  const stock=[3,4,5,10,11,12,17,18,19,24,25,26,27,28];
  const tile=(day,i)=>{
    let bg='rgba(255,255,255,.035)',bd='rgba(255,255,255,.08)',dc='#7E9BA0',vc='#7E9BA0',val='';
    if(!isSep){
      const p=clamp((t-(61.99+day*0.045))/0.3);
      bg=`rgba(123,227,180,${0.035+0.09*p})`; bd=`rgba(123,227,180,${0.08+0.34*p})`; dc=`rgba(${126+60*p},${155+80*p},${160+60*p},1)`; vc=`rgba(141,238,197,${p})`; val='2 盒';
    }else{
      if(stock.includes(day)){
        const idx=stock.indexOf(day);
        const p=clamp((t-(67.15+idx*0.065))/0.28);
        const pulse=(t>=68.93&&t<69.6)?0.12*Math.sin((t-68.93)*14):0;
        bg=`rgba(242,169,59,${0.035+0.12*p+pulse})`; bd=`rgba(242,169,59,${0.08+0.5*p})`; dc=`rgba(${126+100*p},${155+15*p},${160-70*p},1)`; vc=`rgba(255,181,88,${p})`; val='缺货';
      }else{
        const ins=Array.from({length:28},(_,k)=>k+1).filter(d=>!stock.includes(d));
        const idx=ins.indexOf(day);
        const p=clamp((t-(69.73+idx*0.055))/0.28);
        const glow=(t>=73.45&&t<74.45)?0.5+0.5*Math.sin((t-73.45)*8):0;
        bg=`rgba(123,227,180,${0.035+0.09*p+0.04*glow})`; bd=`rgba(123,227,180,${0.08+0.34*p+0.2*(t>=73.45?1:0)})`; dc=`rgba(${126+60*p},${155+80*p},${160+60*p},1)`; vc=`rgba(141,238,197,${p})`; val='2 盒';
      }
    }
    return `<div style="width:118px;height:84px;border-radius:14px;background:${bg};border:1px solid ${bd};padding:9px 11px;position:relative;transition:none">
      <div class="din" style="font-size:19px;color:${dc};opacity:.9">${String(day).padStart(2,'0')}</div>
      <div class="din" style="position:absolute;right:10px;bottom:8px;font-size:20px;color:${vc};letter-spacing:.5px">${val}</div>
    </div>`;
  };
  const tiles=Array.from({length:28},(_,i)=>tile(i+1,i)).join('');
  // KPI values
  let stockDays=0,stockoutDays=0,out=0,avg=0,avgSub='';
  if(!isSep){
    stockDays=cnt(t,61.99,0.7,0,28); stockoutDays='0'; out=t>=63.3?cnt(t,63.3,0.5,0,56):'—';
    avg=t>=64.35?cnt(t,64.35,0.6,0,2.0,1):'—'; avgSub='56 盒 ÷ 28 天';
  }else{
    stockDays=t>=69.75?cnt(t,69.75,0.7,0,14):'0'; stockoutDays=t>=67.18?cnt(t,67.18,0.8,0,14):'0';
    out=t>=71.97?cnt(t,71.97,0.6,0,28):'—'; avg=t>=74.49?cnt(t,74.49,0.65,0,2.0,1):'—'; avgSub=t>=74.55?'28 盒 ÷ 14 天 · 与上月相同':'28 盒 ÷ 14 天';
  }
  const kpi=(label,val,unit,sub,color,hl=false,st='')=>`<div style="${st}flex:1;height:118px;border-radius:18px;background:${hl?'rgba(244,210,122,.08)':'rgba(255,255,255,.03)'};border:1px solid ${hl?'rgba(244,210,122,.5)':'rgba(255,255,255,.08)'};padding:12px 16px;position:relative">
    <div style="font-size:18px;color:${hl?'#FFDF8C':'#8FA9AE'};letter-spacing:.5px;white-space:nowrap">${label}</div>
    <div style="display:flex;align-items:baseline;gap:6px;margin-top:6px"><span class="din tnum" style="font-size:42px;line-height:1;color:${color}">${val}</span><span style="font-size:19px;color:#A9C4C2">${unit}</span></div>
    <div style="font-size:15px;color:#6C8D92;margin-top:4px;white-space:nowrap">${sub}</div>
  </div>`;
  const hl4 = isSep && t>=74.49;
  const kpis=`<div style="position:absolute;left:0;top:446px;width:100%;display:flex;gap:14px;${rise(t,60.95,0.4,14)}">
    ${kpi('全天有货',stockDays,'天','结存始终 &gt; 0','#7BE3B4')}
    ${kpi('全天缺货',stockoutDays,'天','开门就没货','#FFB558')}
    ${kpi('当月出库',out,'盒','按出库表汇总','#F2F8F7')}
    ${kpi('有货日 · 日均用量',avg,'盒/天',avgSub,hl4?'#FFDF8C':'#65DCCB',hl4,pop(t,64.35,0.5,10,0.95))}
  </div>`;
  const badge=isSep?`<span style="${pop(t,74.55,0.4,8,0.9)}margin-left:10px;font-size:18px;color:#FFDF8C;border:1px solid rgba(244,210,122,.5);background:rgba(244,210,122,.08);border-radius:999px;padding:4px 12px">与上月相同 2.0</span>`:'';
  const head=`
    <div style="position:absolute;left:0;top:0;width:100%;height:54px;display:flex;align-items:center">
      <span class="din" style="font-size:46px;color:#F4FAF9;line-height:1">${isSep?'9 月':'8 月'}</span>
      <span style="font-size:23px;color:#A9C4C2;margin-left:12px;letter-spacing:1px">库存状态日历</span>
      <span style="font-size:19px;color:#6C8D92;margin-left:12px">${isSep?'9/1 – 9/28':'8/1 – 8/28'} · 玻尿酸 · 28 天</span>
      <span style="margin-left:auto;display:flex;gap:10px;align-items:center">
        <span class="pill mint" style="font-size:17px;padding:4px 11px">有货</span>
        <span class="pill amber" style="font-size:17px;padding:4px 11px">全天缺货</span>
      </span>
    </div>`;
  const body=`${head}
    <div style="position:absolute;left:15px;top:62px;display:grid;grid-template-columns:repeat(7,118px);gap:10px;${isSep?`opacity:1`:`opacity:${clamp(prog(t,60.9,0.4))}`}">${tiles}</div>
    ${kpis}`;
  const h1 = !isSep ? '上个月：<span class="m">28 天</span>，<br>天天有货' : '这个月：<span class="a">14 天</span>，<br>从早到晚没货';
  const active=2;
  return demoShell(t,{overline:'第四步 · 展开 28 天',h1,body,steps:['出库表（月）','库存流水（日）','逐日分类'],active});
}
function scene_s9(t){
  const planCard=(tag,name,num,cover,risk,verdict,at,accent)=>`<div style="${pop(t,at,0.48,22,0.94)}position:relative;width:440px;height:304px;border-radius:24px;background:linear-gradient(160deg,rgba(17,49,57,.92),rgba(8,26,32,.9));border:1px solid ${accent.bd};padding:22px 24px;box-shadow:0 20px 50px rgba(0,0,0,.3)">
    <div style="display:flex;align-items:center;gap:12px">
      <span style="font-size:18px;font-family:DIN;letter-spacing:1px;color:${accent.txt};border:1px solid ${accent.bd};padding:3px 10px;border-radius:8px">${tag}</span>
      <span style="font-size:27px;font-weight:700;color:#EEF7F5">${name}</span>
    </div>
    <div style="display:flex;align-items:flex-end;gap:8px;margin-top:10px">
      <span class="din tnum" style="font-size:88px;line-height:1;color:${accent.num}">${num}</span><span style="font-size:28px;color:#B9D3D0;padding-bottom:12px">盒</span>
      <span style="margin-left:auto;padding-bottom:14px;font-size:18px;color:#7F9EA3">${tag==='方案 A'?'按 4 周出库推算':'按 28 天正常用量'}</span>
    </div>
    <div style="height:1px;background:rgba(255,255,255,.09);margin:12px 0 12px"></div>
    <div style="font-size:21px;color:#B8D2D0;line-height:1.55">${cover}</div>
    <div style="font-size:21px;color:#FFB558;line-height:1.55;margin-top:2px">${risk}</div>
    <div style="position:absolute;right:22px;top:22px;font-size:18px;color:${accent.txt}">${verdict}</div>
  </div>`;
  const A={bd:'rgba(123,227,180,.28)',txt:'#8DEEC5',num:'#8DEEC5'};
  const B={bd:'rgba(244,210,122,.32)',txt:'#FFDF8C',num:'#F4FAF9'};
  const numA=cnt(t,83.85,0.7,0,28), numB=cnt(t,84.2,0.8,0,56);
  const top=`<div ${rise(t,83.72,0.4,10)} style="display:flex;align-items:center;gap:12px;height:34px;margin-bottom:12px">
      <span style="font-size:22px;font-weight:700;color:#CFE5E2;letter-spacing:1px">下个月的备货：两个选项，都有代价</span>
      <span style="margin-left:auto;font-size:18px;color:#7A9CA1">基于 9 月数据 · 模拟测算</span>
    </div>
    <div style="display:flex;gap:36px">
      ${planCard('方案 A','按出库量',numA,'覆盖：约 <b style="color:#EAF5F3">14 天</b>正常用量','缺口：<b>28 盒</b> · 仍有 5 人在等','风险：继续缺货',83.85,A)}
      ${planCard('方案 B','按正常用量',numB,'覆盖：<b style="color:#EAF5F3">28 天</b>正常用量','风险：需求若真降，<b>积压 28 盒</b>','风险：占压现金',84.2,B)}
    </div>`;
  // bottom: neglected variable
  const bp=prog(t,86.8,0.4);
  const miniTiles=Array.from({length:14},(_,i)=>`<span style="${pop(t,88.25+i*0.025,0.25,4,0.6)}display:inline-block;width:20px;height:26px;border-radius:5px;background:rgba(242,169,59,.22);border:1px solid rgba(242,169,59,.55)"></span>`).join('');
  const bottom=`<div style="position:absolute;left:0;top:364px;width:100%;height:248px;border-radius:24px;background:rgba(6,22,27,.7);border:1px solid rgba(242,169,59,.34);padding:20px 24px;opacity:${clamp(bp)};transform:translateY(${(1-eo(bp))*18}px)">
    <div style="display:flex;align-items:center;gap:12px">
      <span style="width:10px;height:10px;border-radius:50%;background:#F2A93B;box-shadow:0 0 12px rgba(242,169,59,.8)"></span>
      <span style="font-size:26px;font-weight:900;color:#F4FAF9">还有一个变量，没算进来</span>
      <span class="pill amber" style="margin-left:auto;font-size:20px">改期预约</span>
    </div>
    <div style="display:flex;align-items:center;gap:14px;margin-top:18px;${rise(t,88.15,0.4,10)}">
      <div style="display:flex;gap:4px">${miniTiles}</div>
      <div style="font-size:22px;color:#D9E9E7;line-height:1.35">这 14 天里缺的货，<br>是<span style="color:#FFB558">没得卖</span>，不是<span style="color:#7BE3B4">没人要</span></div>
    </div>
    <div style="display:flex;align-items:center;gap:10px;margin-top:20px;${rise(t,89.82,0.42,10)}">
      <span style="font-size:21px;font-weight:700;color:#FFB558;background:rgba(242,169,59,.1);border:1px solid rgba(242,169,59,.4);border-radius:10px;padding:8px 14px">缺货 14 天</span>
      <span style="color:#6C8D92;font-size:24px">→</span>
      <span style="font-size:21px;font-weight:700;color:#DCEBE9;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.12);border-radius:10px;padding:8px 14px">客户改期</span>
      <span style="color:#6C8D92;font-size:24px">→</span>
      <span style="font-size:21px;font-weight:700;color:#7BE7D7;background:rgba(101,220,203,.1);border:1px solid rgba(101,220,203,.4);border-radius:10px;padding:8px 14px">之后补做</span>
      <span style="margin-left:auto;font-size:23px;font-weight:700;color:#FFDF8C">这些需求，算进 28 盒了吗？</span>
    </div>
  </div>`;
  const h1 = t<86.8 ? '按 <span class="y">56 盒</span>备货？<br>先别急' : '漏掉的变量：<br><span class="a">改期预约</span>';
  const hint=`<div style="position:absolute;left:0;top:364px;width:100%;height:248px;border-radius:24px;border:1px dashed rgba(160,200,200,.16);display:flex;align-items:center;justify-content:center;gap:14px;color:#5F8086;font-size:23px;letter-spacing:2px;opacity:${clamp(prog(t,84.35,0.5))*(1-prog(t,86.72,0.25))};transform:translateY(${(1-eo(prog(t,84.35,0.5)))*14}px)">
    <span style="width:8px;height:8px;border-radius:50%;background:#4E7076"></span>先别急着二选一 —— 还有一个变量没算进来
  </div>`;
  return demoShell(t,{overline:'第五步 · 两种备货方案',h1,body:top+hint+bottom,steps:['补库存视角','算清缺口','找到漏项'],active:t<86.8?1:2});
}
function scene_s10(t){
  // ---------- Phase A: 28 boxes already contain deferred demand ----------
  const fa=Math.min(clamp(prog(t,92.25,0.35)), 1-prog(t,96.55,0.35));
  const seg2=eo(prog(t,93.85,0.7));
  const phaseA=`<div style="position:absolute;inset:0;opacity:${clamp(fa)};transform:translateY(${(1-eo(prog(t,92.25,0.35)))*16}px)">
    <div style="display:flex;align-items:center;gap:12px;height:40px">
      <span class="pill teal" style="font-size:19px">先厘清一件事</span>
      <span style="font-size:24px;color:#B9D4D1">本月出库的 <b class="din" style="font-size:28px;color:#F4FAF9">28 盒</b>，到底用在了哪里？</span>
    </div>
    <div style="margin-top:24px;border-radius:24px;background:rgba(6,22,27,.7);border:1px solid rgba(255,255,255,.08);padding:28px 30px">
      <div style="display:flex;align-items:flex-end;gap:14px">
        <div><div style="font-size:20px;color:#8FA9AE;letter-spacing:1px">9 月实际出库</div><div style="margin-top:4px"><span class="din" style="font-size:92px;line-height:1;color:#F4FAF9">28</span><span style="font-size:30px;color:#A9C4C2;margin-left:6px">盒</span></div></div>
        <div style="margin-left:auto;padding-bottom:12px;text-align:right">
          <div style="font-size:20px;color:#8FA9AE">其中，改期补做已经发生</div>
          <div style="margin-top:4px;${pop(t,93.9,0.45,8,0.9)}"><span class="din" style="font-size:58px;color:#65DCCB">21</span><span style="font-size:24px;color:#9EC9C4;margin-left:6px">盒</span></div>
        </div>
      </div>
      <div style="margin-top:18px;height:64px;border-radius:14px;background:rgba(255,255,255,.04);display:flex;overflow:hidden;border:1px solid rgba(255,255,255,.07)">
        <div style="width:25%;height:100%;background:linear-gradient(180deg,rgba(123,166,222,.55),rgba(76,116,167,.5));display:flex;align-items:center;justify-content:center;font-size:21px;font-weight:700;color:#E6F0FF">正常到店 · 7 盒</div>
        <div style="width:${75*seg2}%;height:100%;background:linear-gradient(180deg,rgba(101,220,203,.72),rgba(46,143,134,.78));display:flex;align-items:center;justify-content:center;font-size:21px;font-weight:900;color:#04211E;white-space:nowrap;overflow:hidden">改期补做 · 21 盒</div>
      </div>
      <div style="display:flex;justify-content:space-between;margin-top:8px;font-size:17px;color:#6C8D92"><span>正常到店 7 盒</span><span style="color:#65DCCB">改期补做 21 盒（已经消耗在本月出库里）</span></div>
    </div>
    <div style="margin-top:22px;border-radius:20px;background:rgba(242,169,59,.08);border:1px solid rgba(242,169,59,.36);padding:20px 24px;display:flex;align-items:center;gap:16px;${rise(t,94.75,0.45,14)}">
      <div style="width:46px;height:46px;border-radius:50%;background:rgba(242,169,59,.16);display:flex;align-items:center;justify-content:center;color:#FFB558;font-size:26px;font-weight:900;flex:none">!</div>
      <div><div style="font-size:25px;font-weight:700;color:#F6E8CF;line-height:1.35">缺口不能全额加回去，否则同一份需求会被算两次</div><div style="font-size:20px;color:#C9A46A;margin-top:4px">下一步：把改期预约逐条核一遍</div></div>
    </div>
  </div>`;
  // ---------- Phase B: appointments table ----------
  const fb=prog(t,96.6,0.42);
  const completed={}; const waiting={};
  const rows=[
    ['A-0912','09-03','09-08','已完成','已含在 28 盒内'],['A-0915','09-04','09-09','已完成','已含在 28 盒内'],
    ['A-0918','09-05','09-10','已完成','已含在 28 盒内'],['A-0921','09-10','09-15','仍在等','尚未补做 · 需补货'],
    ['A-0924','09-11','09-16','已完成','已含在 28 盒内'],['A-0927','09-12','—','仍在等','尚未补做 · 需补货'],
  ];
  const comp=rows.filter(r=>r[3]==='已完成').length, wait=rows.length-comp;
  const scanStart=104.07, scanEnd=106.45;
  const scanRow=Math.floor(clamp((t-scanStart)/(scanEnd-scanStart))*rows.length);
  const rowsHtml=rows.map((r,i)=>{
    const isC=r[3]==='已完成', isW=!isC;
    const showC=isC&&t>=101.15, showW=isW&&t>=102.79;
    const scanned=t>=scanStart+i*((scanEnd-scanStart)/rows.length);
    const scanning=t>=scanStart&&t<scanEnd&&scanRow===i;
    const bg=showC?'rgba(123,227,180,.07)':(showW?'rgba(242,169,59,.09)':'rgba(255,255,255,.015)');
    const bd=scanning?'rgba(101,220,203,.65)':'rgba(255,255,255,.055)';
    const st=rise(t,97.05+i*0.07,0.35,10);
    const pill=showC?`<span style="font-size:18px;color:#8DEEC5;border:1px solid rgba(123,227,180,.45);background:rgba(123,227,180,.1);padding:4px 12px;border-radius:999px">已完成</span>`:(showW?`<span style="font-size:18px;color:#FFB558;border:1px solid rgba(242,169,59,.5);background:rgba(242,169,59,.1);padding:4px 12px;border-radius:999px">仍在等</span>`:`<span style="font-size:18px;color:#7A9CA1">—</span>`);
    const chk=scanned?`<span style="display:inline-flex;align-items:center;gap:7px;font-size:19px;color:${isC?'#8DEEC5':'#FFB558'}"><b>${isC?'✓':'!'}</b>${isC?'已含 · 不重复计':'未补 · 需补货'}</span>`:`<span style="font-size:18px;color:#5F8086">待核</span>`;
    return `<div style="${st}display:flex;align-items:center;height:49px;border-bottom:1px solid rgba(255,255,255,.055);background:${bg};box-shadow:inset 0 0 0 1px ${bd};border-radius:10px;padding:0 14px;margin-bottom:4px;font-size:21px">
      <div style="width:142px;font-family:DIN;font-size:22px;color:${scanned?'#7FE7D7':'#C7DEDC'};letter-spacing:.5px">${r[0]}</div>
      <div style="width:106px;font-family:DIN;color:#A9C4C2">${r[1]}</div>
      <div style="width:116px;font-family:DIN;color:#A9C4C2">${r[2]}</div>
      <div style="width:130px">${pill}</div>
      <div style="flex:1;text-align:right">${chk}</div>
    </div>`;
  }).join('');
  const phaseB=`<div style="position:absolute;inset:0;opacity:${clamp(fb)};transform:translateY(${(1-eo(fb))*16}px)">
    <div style="display:flex;align-items:center;gap:12px;height:48px">
      <span class="pill teal" style="font-size:19px">改期预约记录 · 9 月</span>
      <span style="font-size:22px;color:#A9C4C2">共 <b class="din" style="font-size:26px;color:#F4FAF9">26</b> 条 · 显示 6 条</span>
      ${ (t>=104.07&&t<106.55)?`<span style="font-size:19px;color:#65DCCB;display:inline-flex;align-items:center;gap:8px;margin-left:14px"><span style="width:7px;height:7px;border-radius:50%;background:#65DCCB;box-shadow:0 0 8px #65DCCB"></span>正在按预约编号核对…</span>`:''}
      <div style="margin-left:auto;display:flex;gap:10px">
        <span style="${pop(t,101.15,0.4,8,0.9)}font-size:19px;color:#8DEEC5;border:1px solid rgba(123,227,180,.4);background:rgba(123,227,180,.08);padding:5px 13px;border-radius:999px">已完成 <b class="din" style="font-size:23px">${t>=101.15?cnt(t,101.15,0.7,0,21):'—'}</b></span>
        <span style="${pop(t,102.79,0.4,8,0.9)}font-size:19px;color:#FFB558;border:1px solid rgba(242,169,59,.45);background:rgba(242,169,59,.08);padding:5px 13px;border-radius:999px">仍在等 <b class="din" style="font-size:23px">${t>=102.79?cnt(t,102.79,0.5,0,5):'—'}</b></span>
      </div>
    </div>
    <div style="display:flex;align-items:center;height:40px;padding:0 14px;margin-top:6px;font-size:17px;letter-spacing:1px;color:#6C8D92">
      <div style="width:142px">预约编号</div><div style="width:106px">原定日期</div><div style="width:116px">改期日期</div><div style="width:130px">当前状态</div><div style="flex:1;text-align:right">AI 核对结果</div>
    </div>
    <div style="margin-top:2px">${rowsHtml}</div>
    <div style="position:absolute;left:0;right:0;bottom:0;display:flex;gap:12px;${rise(t,106.55,0.45,14)}">
      <div style="flex:1;height:72px;border-radius:16px;background:rgba(123,227,180,.09);border:1px solid rgba(123,227,180,.4);display:flex;align-items:center;padding:0 16px;gap:10px;font-size:20px;color:#CFF3E1"><b class="din" style="font-size:30px;color:#8DEEC5">21</b> 条已完成 · 已含在 28 盒里 → <b style="color:#8DEEC5">不重复计</b></div>
      <div style="flex:1;height:72px;border-radius:16px;background:rgba(242,169,59,.09);border:1px solid rgba(242,169,59,.45);display:flex;align-items:center;padding:0 16px;gap:10px;font-size:20px;color:#FFE2BE"><b class="din" style="font-size:30px;color:#FFB558">5</b> 条仍在等 · 尚未消耗 → <b style="color:#FFB558">需要补</b></div>
    </div>
  </div>`;
  const h1 = t<96.8 ? '<span class="t">28 盒</span>里，已经包含了<br>改期补做的需求' : '调出改期记录，<br>按编号<span class="y">逐条核对</span>';
  return demoShell(t,{overline:'第六步 · 去重核对',h1,body:phaseA+phaseB,steps:['改期补做','核对记录','剔除重复'],active:t<98.9?1:(t<104.07?1:2)});
}
function scene_s11(t){
  // ---------- Phase A: decision tree ----------
  const fa=Math.min(clamp(prog(t,109.15,0.3)), 1-prog(t,118.5,0.32));
  const line=(d,at,color)=>`<path d="${d}" fill="none" stroke="${color}" stroke-width="3" stroke-linecap="round" stroke-dasharray="420" stroke-dashoffset="${(1-eo(prog(t,at,0.5)))*420}" opacity="${clamp(prog(t,at,0.2))*0.85}"/>`;
  const tree=`<div style="position:absolute;inset:0;opacity:${clamp(fa)}">
    <div style="display:flex;align-items:center;gap:12px;height:40px">
      <span class="pill teal" style="font-size:19px">核对结果</span><span style="font-size:24px;color:#B9D4D1">不是简单二选一，而是<span style="color:#FFDF8C">两条动作线</span></span>
    </div>
    <div style="position:absolute;left:0;top:74px;width:916px;height:480px">
      <svg width="916" height="480" style="position:absolute;left:0;top:0;overflow:visible">
        ${line('M 238 240 C 276 240 270 140 312 140',109.5,'#65DCCB')}
        ${line('M 238 240 C 276 240 270 360 312 360',112.95,'#F2A93B')}
        ${line('M 536 140 C 566 140 568 140 602 140',110.74,'#65DCCB')}
        ${line('M 536 360 C 566 360 568 360 602 360',114.2,'#F2A93B')}
      </svg>
      <!-- root -->
      <div style="${pop(t,109.32,0.45,16,0.92)}position:absolute;left:0;top:162px;width:240px;height:156px;border-radius:22px;background:linear-gradient(150deg,rgba(24,66,74,.95),rgba(10,32,38,.95));border:1px solid rgba(101,220,203,.45);padding:20px 20px;box-shadow:0 18px 40px rgba(0,0,0,.35)">
        <div style="font-size:18px;letter-spacing:2px;color:#7FA6A8">已核对</div>
        <div style="font-size:27px;font-weight:900;color:#F4FAF9;margin-top:4px">改期预约 26 条</div>
        <div style="display:flex;gap:8px;margin-top:14px"><span class="pill mint" style="font-size:17px;padding:4px 10px">完成 21</span><span class="pill amber" style="font-size:17px;padding:4px 10px">在等 5</span></div>
      </div>
      <!-- top branch -->
      <div style="${pop(t,109.5,0.45,16,0.92)}position:absolute;left:312px;top:64px;width:226px;height:152px;border-radius:20px;background:rgba(8,28,34,.78);border:1px solid rgba(123,227,180,.3);padding:18px 20px">
        <div style="font-size:18px;color:#7FA6A8;letter-spacing:1px">大部分已做完</div>
        <div style="font-size:24px;font-weight:700;color:#E9F6F2;margin-top:6px;line-height:1.35">21 条已补做<br><span style="color:#8DEEC5">不重复计入下月</span></div>
      </div>
      <div style="${pop(t,110.74,0.45,16,0.92)}position:absolute;left:602px;top:52px;width:314px;height:176px;border-radius:22px;background:linear-gradient(150deg,rgba(16,52,58,.95),rgba(8,28,34,.95));border:1px solid rgba(101,220,203,.5);padding:20px 22px;box-shadow:0 18px 44px rgba(0,0,0,.4)">
        <div style="font-size:19px;color:#8DEEC5;letter-spacing:1px">动作一</div>
        <div style="font-size:31px;font-weight:900;color:#F4FAF9;margin-top:2px">谈<span style="color:#65DCCB">分批到货</span></div>
        <div style="display:flex;align-items:flex-end;gap:8px;margin-top:8px"><span class="din" style="font-size:54px;line-height:1;color:#65DCCB">51</span><span style="font-size:23px;color:#B9D4D1;padding-bottom:6px">盒 · 分 2 批</span></div>
        <div style="font-size:19px;color:#9DB9BC;margin-top:8px">降低一次性占款与库存压力</div>
      </div>
      <!-- bottom branch -->
      <div style="${pop(t,112.95,0.45,16,0.92)}position:absolute;left:312px;top:284px;width:226px;height:152px;border-radius:20px;background:rgba(8,28,34,.78);border:1px solid rgba(242,169,59,.35);padding:18px 20px">
        <div style="font-size:18px;color:#C9A46A;letter-spacing:1px">下一批到店前要用</div>
        <div style="font-size:24px;font-weight:700;color:#E9F6F2;margin-top:6px;line-height:1.35">仍有 5 条<br><span style="color:#FFB558">还在等</span></div>
      </div>
      <div style="${pop(t,114.2,0.45,16,0.92)}position:absolute;left:602px;top:272px;width:314px;height:176px;border-radius:22px;background:linear-gradient(150deg,rgba(52,40,22,.85),rgba(20,28,30,.95));border:1px solid rgba(242,169,59,.55);padding:20px 22px;box-shadow:0 18px 44px rgba(0,0,0,.4)">
        <div style="font-size:19px;color:#FFB558;letter-spacing:1px">动作二</div>
        <div style="font-size:31px;font-weight:900;color:#F4FAF9;margin-top:2px">先核实<span style="color:#FFDF8C">提前补一批</span></div>
        <div style="display:flex;align-items:flex-end;gap:8px;margin-top:8px"><span class="din" style="font-size:54px;line-height:1;color:#FFB558">5</span><span style="font-size:23px;color:#E3CDB0;padding-bottom:6px">盒 · 本周内到店</span></div>
        <div style="font-size:19px;color:#C9A46A;margin-top:8px">${t>=116.35?'先确认供应商能否提前发货':'先核实能否提前补货'}</div>
      </div>
      <div style="position:absolute;left:0;top:470px;width:916px;height:56px;border-radius:16px;background:rgba(101,220,203,.06);border:1px solid rgba(101,220,203,.2);display:flex;align-items:center;justify-content:center;gap:10px;font-size:22px;color:#BFDCDA;${rise(t,117.45,0.45,10)}">
        <span style="color:#FFB558;font-weight:700">提前补 5 盒</span><span style="color:#5F8086">＋</span><span style="color:#65DCCB;font-weight:700">分批到货 51 盒</span><span style="color:#5F8086">＝</span><span style="font-weight:700;color:#F4FAF9">总备货 56 盒</span><span style="color:#7A9CA1;font-size:19px">（不一次性压库）</span>
      </div>
    </div>
  </div>`;
  // ---------- Phase B: final arrival plan ----------
  const fb=prog(t,118.55,0.42);
  const rows=[
    ['本周内','提前补','5','#FFB558','rgba(242,169,59,.16)','rgba(242,169,59,.55)','给仍在等的 5 位客户',118.82,5/56],
    ['第 1 周','首批到货','25','#65DCCB','rgba(101,220,203,.16)','rgba(101,220,203,.5)','覆盖前两周正常用量',119.45,25/56],
    ['第 3 周','次批到货','26','#8FB8E8','rgba(143,184,232,.15)','rgba(143,184,232,.45)','按实际出库滚动确认',120.08,26/56],
  ];
  const plan=`<div style="position:absolute;inset:0;opacity:${clamp(fb)};transform:translateY(${(1-eo(fb))*16}px)">
    <div style="display:flex;align-items:center;gap:12px;height:40px">
      <span class="pill teal" style="font-size:19px">10 月备货方案</span><span style="font-size:22px;color:#A9C4C2">改的不是总数，是<span style="color:#FFDF8C">到货节奏</span></span><span style="margin-left:auto;font-size:18px;color:#7A9CA1">模拟测算 · 可复算</span>
    </div>
    <div style="display:flex;gap:26px;margin-top:18px">
      <div style="width:246px;height:392px;border-radius:24px;background:linear-gradient(165deg,rgba(16,54,62,.95),rgba(8,26,32,.95));border:1px solid rgba(101,220,203,.4);padding:24px 22px;position:relative;${pop(t,118.62,0.45,18,0.94)}">
        <div style="font-size:20px;letter-spacing:2px;color:#8FB3B5">总备货量</div>
        <div style="display:flex;align-items:flex-end;gap:6px;margin-top:6px"><span class="din" style="font-size:122px;line-height:.95;color:#F4FAF9">56</span><span style="font-size:30px;color:#B9D4D1;padding-bottom:14px">盒</span></div>
        <div style="height:1px;background:rgba(255,255,255,.1);margin:14px 0"></div>
        <div style="font-size:21px;color:#A9C4C2;line-height:1.6">与正常月份用量一致<br>但不一次性压到仓库</div>
        <div style="position:absolute;left:22px;right:22px;bottom:22px;border-radius:14px;background:rgba(101,220,203,.09);border:1px solid rgba(101,220,203,.28);padding:10px 14px;font-size:19px;color:#9FE0D6;line-height:1.45">先补 5 盒止血<br>其余 51 盒分批到</div>
      </div>
      <div style="flex:1;display:flex;flex-direction:column;gap:10px">
        ${rows.map((r,i)=>{const [when,label,qty,color,bg,bd,note,at,frac]=r;return `<div style="${pop(t,at,0.45,16,0.94)}height:124px;border-radius:20px;background:rgba(7,24,30,.7);border:1px solid rgba(255,255,255,.08);padding:16px 20px;position:relative;overflow:hidden">
          <div style="display:flex;align-items:center;gap:12px">
            <span style="font-size:19px;font-weight:700;color:${color};border:1px solid ${bd};background:${bg};border-radius:9px;padding:4px 12px;white-space:nowrap">${when}</span>
            <span style="font-size:25px;font-weight:700;color:#ECF7F5">${label}</span>
            <span style="margin-left:auto"><span class="din" style="font-size:42px;color:${color}">${qty}</span><span style="font-size:20px;color:#A9C4C2;margin-left:4px">盒</span></span>
          </div>
          <div style="margin-top:8px;height:8px;border-radius:4px;background:rgba(255,255,255,.06);overflow:hidden"><div style="height:100%;width:${frac*100*eo(prog(t,at+0.1,0.6))}%;background:linear-gradient(90deg,${color},${color}88);border-radius:4px"></div></div>
          <div style="margin-top:5px;font-size:18px;color:#8FA9AE">${note}</div>
        </div>`;}).join('')}
      </div>
    </div>
    <div style="margin-top:16px;height:64px;border-radius:18px;background:rgba(244,210,122,.08);border:1px solid rgba(244,210,122,.4);display:flex;align-items:center;justify-content:center;font-size:25px;font-weight:700;color:#F3E6C4;letter-spacing:.5px;${rise(t,121.43,0.45,12)}">同一张采购清单，老板要改的是：<span style="color:#FFDF8C;margin-left:6px">到货时间</span></div>
  </div>`;
  const h1 = t<118.55 ? '答案不是多进或少进，<br>是<span class="y">到货节奏</span>' : '同一张采购清单，<br>改的是<span class="y">到货时间</span>';
  return demoShell(t,{overline:'第七步 · 从判断到动作',h1,body:tree+plan,steps:['核对记录','两条动作线','采购计划'],active:t<118.55?1:2});
}
function scene_s12(t){
  const cx=458, cy=290, R=212;
  const nodes=[
    {ang:-90,t0:123.72,title:'缺货 14 天',sub:'没得卖',c:'#FFB558',bd:'rgba(242,169,59,.55)'},
    {ang:-18,t0:125.05,title:'只卖出 28 盒',sub:'出库腰斩',c:'#8DEEC5',bd:'rgba(123,227,180,.45)'},
    {ang:54,t0:127.15,title:'下月少进货',sub:'按 28 盒备',c:'#FFB558',bd:'rgba(242,169,59,.55)'},
    {ang:126,t0:128.35,title:'缺货更久',sub:'缺口放大',c:'#FF9677',bd:'rgba(240,112,74,.6)'},
    {ang:198,t0:129.25,title:'报表难看',sub:'用量 −50%',c:'#FF9677',bd:'rgba(240,112,74,.6)'},
  ];
  const pt=(deg,r=R)=>[cx+r*Math.cos(deg*Math.PI/180),cy+r*Math.sin(deg*Math.PI/180)];
  // arcs between nodes
  const arcs=nodes.map((n,i)=>{
    const nxt=nodes[(i+1)%5];
    const a1=n.ang+17, a2=nxt.ang-17+(i===4?360:0);
    const [x1,y1]=pt(a1), [x2,y2]=pt(a2);
    const large=(a2-a1)>180?1:0;
    const p=eo(prog(t,n.t0+0.25,0.5));
    const col=i<2?'rgba(101,220,203,.75)':(i<3?'rgba(242,169,59,.8)':'rgba(240,112,74,.8)');
    return `<path d="M ${x1.toFixed(1)} ${y1.toFixed(1)} A ${R} ${R} 0 ${large} 1 ${x2.toFixed(1)} ${y2.toFixed(1)}" fill="none" stroke="${col}" stroke-width="3.5" stroke-linecap="round" stroke-dasharray="220" stroke-dashoffset="${(1-p)*220}" marker-end="url(#ah)" opacity="${p>0?1:0}"/>`;
  }).join('');
  const nodeHtml=nodes.map((n,i)=>{
    const [x,y]=pt(n.ang);
    const on=t>=n.t0;
    const p=pop(t,n.t0,0.42,12,0.86);
    const pulse=on?1:0;
    return `<div style="${p}position:absolute;left:${x-90}px;top:${y-43}px;width:180px;height:86px;border-radius:20px;background:${on?'rgba(12,34,40,.96)':'rgba(9,26,32,.85)'};border:1.5px solid ${on?n.bd:'rgba(255,255,255,.1)'};box-shadow:${on?`0 0 30px ${n.bd.replace('0.5','0.18')},0 12px 30px rgba(0,0,0,.35)`:'0 10px 24px rgba(0,0,0,.25)'};padding:11px 14px;z-index:3">
      <div style="display:flex;align-items:center;gap:7px;font-size:14px;letter-spacing:2px;color:${on?n.c:'#5F8086'};font-family:DIN"><span style="width:6px;height:6px;border-radius:50%;background:${on?n.c:'#3E5C62'}"></span>STEP 0${i+1}</div>
      <div style="font-size:25px;font-weight:900;color:${on?'#F5FAF9':'#7F9EA3'};margin-top:2px;letter-spacing:.3px;white-space:nowrap">${n.title}</div>
      <div style="font-size:17px;color:${on?n.c:'#5F8086'};margin-top:1px">${n.sub}</div>
    </div>`;
  }).join('');
  const stamp=prog(t,131.79,0.35);
  const center=`<div style="position:absolute;left:${cx-130}px;top:${cy-112}px;width:260px;height:224px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;z-index:2">
    <div style="${rise(t,123.7,0.4,10)}position:absolute;opacity:${clamp(prog(t,123.7,0.4))*(1-prog(t,129.15,0.3))}">
      <div style="font-size:19px;letter-spacing:4px;color:#6C9298">最怕的循环</div>
      <div style="font-size:31px;font-weight:900;color:#CFE5E2;margin-top:8px;line-height:1.35">越缺，<br>越不敢进</div>
    </div>
    <div style="position:absolute;opacity:${clamp(prog(t,129.2,0.35))*(1-prog(t,131.75,0.25))};transform:scale(${0.85+0.15*eo(prog(t,129.2,0.4))})">
      <div class="din" style="font-size:86px;line-height:1;color:#FFB558">−50%</div>
      <div style="font-size:21px;color:#D9E9E7;margin-top:8px;letter-spacing:1px">报表上的“用量下降”</div>
      <div style="font-size:19px;color:#FF9677;margin-top:6px">真相：只是缺货 14 天</div>
    </div>
  </div>`;
  const body=`<div style="position:absolute;inset:0">
    <svg width="916" height="612" style="position:absolute;left:0;top:0">
      <defs><marker id="ah" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 1 L 9 5 L 0 9 z" fill="rgba(180,210,205,.75)"/></marker></defs>
      <circle cx="${cx}" cy="${cy}" r="${R}" fill="none" stroke="rgba(255,255,255,.05)" stroke-width="2" stroke-dasharray="4 10"/>
      ${arcs}
    </svg>
    ${nodeHtml}${center}
    <div style="position:absolute;left:0;bottom:6px;width:100%;text-align:center;font-size:20px;letter-spacing:2px;color:#6C8D92;opacity:${clamp(prog(t,125.1,0.5))*(1-clamp(prog(t,131.75,0.25)))}">缺货 <span style="color:#4F747A">→</span> 出库下降 <span style="color:#4F747A">→</span> 少进货 <span style="color:#4F747A">→</span> 缺得更久</div>
    <div style="${pop(t,131.79,0.42,14,0.9)}position:absolute;left:150px;top:524px;width:616px;height:70px;border-radius:18px;background:linear-gradient(135deg,rgba(62,20,14,.95),rgba(34,18,16,.95));border:1.5px solid rgba(240,112,74,.75);box-shadow:0 0 36px rgba(240,112,74,.22),0 18px 40px rgba(0,0,0,.45);display:flex;align-items:center;justify-content:center;gap:10px;font-size:25px;color:#FFD9CE;letter-spacing:.5px">
      <span style="font-size:16px;letter-spacing:2px;color:#FF9677;border:1px solid rgba(240,112,74,.5);border-radius:8px;padding:3px 9px">结论</span>
      <span style="font-weight:900;color:#FF9677">这个项目不行了</span><span style="color:#7A4A40">·</span><span style="opacity:${clamp(prog(t,133.02,0.2))};font-weight:900;color:#F4FAF9">我们不卖了</span>
    </div>
  </div>`;
  const h1 = t<127.9 ? '最怕的，是一个<br><span class="a">自我强化</span>的循环' : '把缺货，误读成<br><span class="r">需求下降</span>';
  return demoShell(t,{overline:'第八步 · 经营者的警告',h1,body,steps:['缺货','少进货','做出误判'],active:t<125.0?0:(t<127.1?1:2)});
}
// 场景模板 cta（片尾 CTA 卡：品牌收束 + 本期资料 + 回复关键词领取 + 可选下期预告）  V2.7 模板库
// 对应 scene_frames 类型 type=end（不透明整幅，放成片最后 2~3 秒）
// 时间字段均为「场景内相对秒」；默认：标题 0.06 / 资料卡 0.20 / CTA 按钮 0.30 / 预告 0.46 / 署名 0.52
// 字段：ep total brandLogo brandName brandSub overline title giftLabel giftTitle
//       ctaPrefix ctaKeyword ctaNote next{label,text} author
//       可选时间：giftAt ctaAt nextAt authorAt；可选按钮强调：ctaPulse（呼吸周期秒，默认 1.05，0 关闭）
// 占位符由 scripts/new_scene.py 注入：s14 / /*__DATA__*/
function scene_s14(t){
  const D = {"ep": "001", "total": "100", "overline": "用 AI 重做一家医美机构", "title": "用 <span style='color:#6FE3D3'>AI</span> 解决<br><span style='color:#FFDF8C'>100 个</span>医美经营难题", "giftLabel": "本期带走 · 可落地资料", "giftTitle": "库存分析提示词 <span style='color:#65DCCB'>＋</span> 备货测算表", "ctaPrefix": "评论区回复", "ctaKeyword": "备货", "ctaNote": "领取本期资料", "author": "李刚 <span style='color:#4E7076;margin:0 10px'>·</span> 漾肤轻医美创始人 <span style='color:#4E7076;margin:0 10px'>·</span> 一个正在用 AI 重做自己机构的创业者", "t0": 142.3333, "dur": 2.2667};
  const u = t - (D.t0 || 0);
  const ep = D.ep || '001';
  const total = D.total || '100';
  const giftAt = D.giftAt != null ? D.giftAt : 0.20;
  const ctaAt = D.ctaAt != null ? D.ctaAt : 0.30;
  const nextAt = D.nextAt != null ? D.nextAt : 0.46;
  const authorAt = D.authorAt != null ? D.authorAt : 0.52;
  const pulsePeriod = D.ctaPulse != null ? D.ctaPulse : 1.05;

  const hdrOp = clamp(prog(u, 0.03, 0.4));
  const p2 = eo(prog(u, 0.05, 0.6));
  const e = eo(prog(u, 0.06, 0.55));
  const divOp = clamp(prog(u, 0.16, 0.5));
  const cgP = prog(u, giftAt, 0.45), cgE = eo(cgP);
  const bp = prog(u, ctaAt, 0.36), be = eo(bp);
  // CTA 按钮呼吸：提示「回复关键词」这个动作（比静态按钮更显性，不闪烁不刺眼）
  const pu = Math.max(0, u - ctaAt);
  const on = u >= ctaAt ? 1 : 0;
  const pl = (pulsePeriod > 0 && on) ? (0.5 + 0.5 * Math.sin(pu * 2 * Math.PI / pulsePeriod)) : 0;
  const btnScale = 1 + 0.028 * pl;
  const btnGlow = 0.24 + 0.44 * pl;
  const nxP = prog(u, nextAt, 0.42), nxE = eo(nxP);
  const auOp = clamp(prog(u, authorAt, 0.45) * 1.4);

  const headerHtml = `<div class="header" style="opacity:${hdrOp}">
    <div class="brand"><div class="logo">${D.brandLogo || 'AI'}</div><div>
      <div class="brand-name">${D.brandName || 'AI重构医美'}</div>
      <div class="brand-sub">${D.brandSub || '用 AI 重做一家医美机构'}</div>
    </div></div>
    <div class="hdr-right"><div class="ep din">${ep}<small> / ${total}</small></div></div>
  </div>`;

  const titleHtml = `<div style="position:absolute;left:62px;top:330px;width:956px;text-align:center">
    <div style="font-size:23px;letter-spacing:5px;color:#65DCCB;font-weight:500;opacity:${clamp(p2 * 1.5)};transform:translateY(${((1 - p2) * 14).toFixed(2)}px)">${D.overline || D.brandSub || '用 AI 重做一家医美机构'}</div>
    <div style="margin-top:24px;font-size:86px;font-weight:900;line-height:1.2;letter-spacing:2px;color:#F6FBFA;opacity:${clamp(e * 1.4)};transform:translateY(${((1 - e) * 26).toFixed(2)}px)">${D.title || ''}</div>
    <div style="margin:44px auto 0;width:120px;height:3px;border-radius:2px;background:linear-gradient(90deg,transparent,#65DCCB,transparent);opacity:${divOp}"></div>
  </div>`;

  const giftHtml = `<div style="opacity:${clamp(cgP * 1.5)};transform:translateY(${((1 - cgE) * 24).toFixed(2)}px);border-radius:30px;background:linear-gradient(150deg,rgba(19,52,60,.92),rgba(9,28,34,.92));border:1px solid rgba(101,220,203,.28);padding:34px 42px 36px;box-shadow:0 30px 70px rgba(0,0,0,.5)">
    <div style="font-size:22px;letter-spacing:4px;color:#7A9CA1;font-weight:500">${D.giftLabel || '本期带走 · 可落地资料'}</div>
    <div style="margin-top:14px;font-size:40px;font-weight:900;color:#F4FAF9;letter-spacing:.5px;line-height:1.28">${D.giftTitle || ''}</div>
    <div style="margin-top:22px;display:flex;align-items:center;gap:18px;opacity:${clamp(bp * 1.8)};transform:translateY(${((1 - be) * 14).toFixed(2)}px)">
      <span style="display:inline-flex;align-items:center;justify-content:center;height:64px;padding:0 30px;border-radius:999px;background:linear-gradient(135deg,#7BE7D6,#3BB5A7);color:#042321;font-size:31px;font-weight:900;letter-spacing:1px;white-space:nowrap;transform:scale(${btnScale.toFixed(4)});transform-origin:left center;box-shadow:0 0 ${(20 * btnGlow).toFixed(1)}px rgba(123,231,214,${btnGlow.toFixed(2)}),0 10px 28px rgba(0,0,0,.35)">${D.ctaPrefix || '评论区回复'}「${D.ctaKeyword || ''}」</span>
      <span style="font-size:27px;color:#C7DBDD;letter-spacing:1px">${D.ctaNote || '领取本期资料'}</span>
    </div>
  </div>`;

  const nextHtml = (D.next && D.next.text)
    ? `<div style="margin-top:26px;display:flex;justify-content:center;opacity:${clamp(nxP * 1.6)};transform:translateY(${((1 - nxE) * 14).toFixed(2)}px)">
        <div style="display:inline-flex;align-items:center;gap:14px;padding:13px 28px;border-radius:999px;background:rgba(9,28,34,.78);border:1px solid rgba(101,220,203,.26)">
          <span style="font-size:21px;letter-spacing:3px;color:#7FA6A9;font-weight:500;white-space:nowrap">${D.next.label || '下期预告'}</span>
          <span style="font-size:25px;color:#E4F4F2;font-weight:700;letter-spacing:.5px">${D.next.text}</span>
        </div>
      </div>`
    : '';

  const authorHtml = `<div style="position:absolute;left:0;top:1436px;width:1080px;text-align:center;font-size:25px;color:#8FA9AE;letter-spacing:1.5px;opacity:${auOp}">${D.author || ''}</div>`;

  return `<div class="endcard">
    <div class="bg-vignette"></div>
    ${headerHtml}
    ${titleHtml}
    <div style="position:absolute;left:90px;top:960px;width:900px;display:flex;flex-direction:column">
      ${giftHtml}
      ${nextHtml}
    </div>
    ${authorHtml}
    <div class="grain"></div>
  </div>`;
}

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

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

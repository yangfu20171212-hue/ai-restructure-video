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

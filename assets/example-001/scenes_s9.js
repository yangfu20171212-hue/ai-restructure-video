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

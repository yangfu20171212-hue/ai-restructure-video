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

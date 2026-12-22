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

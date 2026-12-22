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

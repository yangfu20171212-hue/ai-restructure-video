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

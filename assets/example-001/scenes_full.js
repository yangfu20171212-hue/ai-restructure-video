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

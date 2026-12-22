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

// 场景模板 calendar（月历状态网格 + 图例）  V2.4 模板库
// days: [{d:1,st:'ok'|'out'|'none',tag:'有货'}]；ST 颜色可换
// 占位符由 scripts/new_scene.py 注入：__ID__ / /*__DATA__*/
function scene___ID__(t){
  const D = /*__DATA__*/{};
  const u = t - (D.t0 || 0);
  const ST = {
    ok:   ['rgba(123,227,180,.16)', 'rgba(123,227,180,.55)', '#8DEEC5'],
    out:  ['rgba(242,169,59,.16)', 'rgba(242,169,59,.62)', '#FFC06A'],
    none: ['rgba(255,255,255,.04)', 'rgba(255,255,255,.14)', '#8FA9AE']
  };
  const days = D.days || [];
  const cols = D.cols || 7;
  const cellH = D.cellH || (days.length <= 28 ? 84 : 66);
  const cells = days.map(function(x, i){
    const at = D.cellAt != null ? D.cellAt + i * (D.cellStep != null ? D.cellStep : 0.035) : 0.15 + i * (Math.min((D.dur || 2) * 0.5, 2.2) / Math.max(1, days.length));
    const p = prog(u, at, 0.22);
    const st = ST[x.st || 'ok'] || ST.none;
    return `<div style="opacity:${clamp(p * 1.5)};transform:scale(${(0.9 + 0.1 * eo(p)).toFixed(3)});height:${cellH}px;border-radius:12px;background:${st[0]};border:1px solid ${st[1]};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px">
      <div class="din" style="font-size:22px;line-height:1.05;color:${st[2]}">${x.d}</div>${x.tag ? `<div style="font-size:13px;color:${st[2]};opacity:.9;letter-spacing:1px">${x.tag}</div>` : ''}
    </div>`;
  }).join('');
  const legend = (D.legend || []).map(function(l){
    const st = ST[l.st] || ST.none;
    return `<div style="display:flex;align-items:center;gap:10px;font-size:21px;color:#BFD6D6"><span style="width:16px;height:16px;border-radius:5px;background:${st[0]};border:1px solid ${st[1]}"></span>${l.label}${l.n != null ? `<span class="din" style="color:${st[2]};margin-left:2px">${l.n}</span>` : ''}</div>`;
  }).join('');
  const body = `<div style="position:absolute;inset:0;border-radius:24px;background:rgba(6,22,27,.72);border:1px solid rgba(255,255,255,.08);padding:20px 22px 16px;display:flex;flex-direction:column;box-shadow:0 20px 50px rgba(0,0,0,.28)">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px"><div style="font-size:26px;font-weight:800;color:#E8F3F1">${D.title || ''}</div><div style="font-size:20px;color:#7FA2A6">${D.sub || ''}</div></div>
    <div style="display:grid;grid-template-columns:repeat(${cols},1fr);gap:9px;margin-top:4px">${cells}</div>
    <div style="margin-top:auto;display:flex;gap:24px;align-items:center;flex-wrap:wrap"><div style="display:flex;gap:22px;align-items:center">${legend}</div><div style="margin-left:auto;font-size:23px;color:${D.noteColor || '#FFB558'};font-weight:800">${D.note || ''}</div></div>
  </div>`;
  return demoShell(t, { overline: D.overline || '', h1: D.h1 || '', body: body, steps: D.steps || [], active: D.active != null ? D.active : (D.stepsAt || []).filter(x => u >= x).length - 1 });
}

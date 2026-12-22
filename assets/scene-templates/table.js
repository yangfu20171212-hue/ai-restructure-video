// 场景模板 table（数据表 + 高亮行 + 合计）  V2.4 模板库
// 占位符由 scripts/new_scene.py 注入：__ID__ / /*__DATA__*/
function scene___ID__(t){
  const D = /*__DATA__*/{};
  const u = t - (D.t0 || 0);
  const cols = D.columns || [];
  const rows = D.rows || [];
  const hlRow = D.hlRow != null ? D.hlRow : -1;
  const head = `<div style="display:flex;gap:10px;padding:0 22px 13px;border-bottom:1px solid rgba(255,255,255,.12)">${cols.map(c => `<div style="flex:${c.w || 1};font-size:20px;letter-spacing:1.5px;color:#7FA2A6;font-weight:600">${c.name}</div>`).join('')}</div>`;
  const body = rows.map(function(r, i){
    const at = D.rowAt != null ? D.rowAt + i * (D.rowGap != null ? D.rowGap : 0.13) : 0.2 + i * (Math.min((D.dur || 2) * 0.4, 1.5) / Math.max(1, rows.length));
    const hl = i === hlRow;
    return `<div style="${rise(u, at, 0.35, 10)}display:flex;gap:10px;padding:14px 22px;border-radius:14px;align-items:center;margin-top:8px;background:${hl ? 'rgba(242,169,59,.12)' : 'rgba(255,255,255,.025)'};border:1px solid ${hl ? 'rgba(242,169,59,.45)' : 'rgba(255,255,255,.05)'}">
      ${r.map((c, j) => `<div style="flex:${cols[j] && cols[j].w || 1};font-size:${hl ? 26 : 24}px;color:${hl ? '#FFD08A' : (c === '' ? '#5F8086' : '#DCEBE9')};font-weight:${hl ? 700 : 500};white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${c}</div>`).join('')}
    </div>`;
  }).join('');
  const footAt = D.rowAt != null ? D.rowAt + rows.length * (D.rowGap != null ? D.rowGap : 0.13) + 0.3 : 1.6;
  const wrap = `<div style="position:absolute;inset:0;border-radius:24px;background:rgba(6,22,27,.72);border:1px solid rgba(255,255,255,.08);padding:22px 8px 18px;display:flex;flex-direction:column;box-shadow:0 20px 50px rgba(0,0,0,.28)">
    <div style="padding:0 22px 14px;display:flex;align-items:center;justify-content:space-between"><div style="font-size:26px;font-weight:800;color:#E8F3F1;letter-spacing:.5px">${D.title || ''}</div><div style="font-size:19px;color:#7FA2A6">${D.sub || ''}</div></div>
    ${head}
    <div style="padding:0 8px;overflow:hidden">${body}</div>
    ${D.foot ? `<div style="${rise(u, footAt, 0.4, 10)}margin-top:auto;margin-left:14px;margin-right:14px;padding:14px 22px 0;border-top:1px solid rgba(255,255,255,.1);display:flex;justify-content:space-between;font-size:24px;color:#A9C4C4"><span>${D.foot.left || ''}</span><span style="color:${D.foot.color || '#FFB558'};font-weight:800">${D.foot.right || ''}</span></div>` : ''}
  </div>`;
  return demoShell(t, { overline: D.overline || '', h1: D.h1 || '', body: wrap, steps: D.steps || [], active: D.active != null ? D.active : (D.stepsAt || []).filter(x => u >= x).length - 1 });
}

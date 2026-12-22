// 场景模板 kpi（数字卡组 + 底部结论条）  V2.4 模板库
// cards: [{label,num,unit,value,note,color,at,big}]；cards>3 自动 2×2 网格
// 占位符由 scripts/new_scene.py 注入：__ID__ / /*__DATA__*/
function scene___ID__(t){
  const D = /*__DATA__*/{};
  const u = t - (D.t0 || 0);
  const cards = D.cards || [];
  const cardHtml = cards.map(function(c, i){
    const at = c.at != null ? c.at : (D.cardAt != null ? D.cardAt + i * (D.cardGap != null ? D.cardGap : 0.3) : 0.22 + i * 0.3);
    const col = c.color || '#65DCCB';
    return `<div style="${pop(u, at, 0.45, 14, 0.92)}border-radius:22px;background:rgba(6,22,27,.76);border:1px solid ${col}55;padding:20px 22px;display:flex;flex-direction:column;justify-content:space-between;box-shadow:0 18px 44px rgba(0,0,0,.3), inset 0 1px 0 rgba(255,255,255,.04);min-height:${D.tall ? 236 : 188}px">
      <div style="font-size:22px;color:#8FA9AE;letter-spacing:1px">${c.label || ''}</div>
      <div style="display:flex;align-items:flex-end;gap:8px;margin:8px 0">
        <div class="din" style="font-size:${c.big ? 78 : 62}px;line-height:1;color:${col};text-shadow:0 0 26px ${col}33">${c.num != null ? cnt(u, at, 0.6, 0, c.num) : (c.value || '')}</div>
        <div style="font-size:22px;color:#A9C4C4;padding-bottom:8px">${c.unit || ''}</div>
      </div>
      <div style="font-size:19px;color:#7F9EA3;line-height:1.4">${c.note || ''}</div>
    </div>`;
  }).join('');
  const grid = cards.length > 3
    ? `display:grid;grid-template-columns:1fr 1fr;gap:16px;flex:1`
    : `display:flex;gap:16px;flex:1`;
  const body = `<div style="position:absolute;inset:0;display:flex;flex-direction:column;gap:16px">
    <div style="${grid}">${cardHtml}</div>
    ${D.bottom ? `<div style="${rise(u, D.bottomAt != null ? D.bottomAt : 1.25, 0.45, 12)}height:86px;flex:none;border-radius:20px;background:linear-gradient(120deg,rgba(101,220,203,.14),rgba(101,220,203,.03));border:1px solid rgba(101,220,203,.38);display:flex;align-items:center;justify-content:center;gap:12px;font-size:31px;font-weight:800;color:#EAF8F5;letter-spacing:.5px">${D.bottom}</div>` : ''}
  </div>`;
  return demoShell(t, { overline: D.overline || '', h1: D.h1 || '', body: body, steps: D.steps || [], active: D.active != null ? D.active : (D.stepsAt || []).filter(x => u >= x).length - 1 });
}

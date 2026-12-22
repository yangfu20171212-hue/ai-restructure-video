// 场景模板 steps（步骤 / 清单 / 决策 + 结论条）  V2.4 模板库
// items: [{no,title,sub,color,at}]；conclusion 可选
// 占位符由 scripts/new_scene.py 注入：__ID__ / /*__DATA__*/
function scene___ID__(t){
  const D = /*__DATA__*/{};
  const u = t - (D.t0 || 0);
  const items = D.items || [];
  const rows = items.map(function(it, i){
    const at = it.at != null ? it.at : (D.itemAt != null ? D.itemAt + i * (D.itemGap != null ? D.itemGap : 0.4) : 0.22 + i * 0.4);
    const col = it.color || ['#65DCCB', '#F4D27A', '#F2A93B', '#7BE3B4'][i % 4];
    return `<div style="${rise(u, at, 0.4, 14)}display:flex;gap:18px;align-items:flex-start;padding:18px 22px;border-radius:20px;background:rgba(6,22,27,.74);border:1px solid ${col}44;margin-bottom:13px;box-shadow:0 14px 36px rgba(0,0,0,.22)">
      <div class="din" style="flex:none;width:54px;height:54px;border-radius:15px;background:${col}1f;border:1px solid ${col}77;color:${col};font-size:27px;display:flex;align-items:center;justify-content:center">${it.no != null ? it.no : (i + 1)}</div>
      <div style="min-width:0"><div style="font-size:30px;font-weight:800;color:#F0F8F7;letter-spacing:.5px;line-height:1.25">${it.title || ''}</div>${it.sub ? `<div style="margin-top:5px;font-size:22px;color:#9CB6B9;line-height:1.45">${it.sub}</div>` : ''}</div>
    </div>`;
  }).join('');
  const body = `<div style="position:absolute;inset:0;display:flex;flex-direction:column">
    ${D.title ? `<div style="font-size:22px;color:#8FA9AE;letter-spacing:2px;margin-bottom:14px;flex:none">${D.title}</div>` : ''}
    <div style="flex:1;min-height:0;overflow:hidden">${rows}</div>
    ${D.conclusion ? `<div style="${rise(u, D.conclAt != null ? D.conclAt : 1.75, 0.45, 12)}height:92px;flex:none;border-radius:22px;background:linear-gradient(120deg,rgba(101,220,203,.16),rgba(101,220,203,.04));border:1px solid rgba(101,220,203,.4);display:flex;align-items:center;justify-content:center;gap:12px;font-size:32px;font-weight:800;color:#EAF8F5">${D.conclusion}</div>` : ''}
  </div>`;
  return demoShell(t, { overline: D.overline || '', h1: D.h1 || '', body: body, steps: D.steps || [], active: D.active != null ? D.active : (D.stepsAt || []).filter(x => u >= x).length - 1 });
}

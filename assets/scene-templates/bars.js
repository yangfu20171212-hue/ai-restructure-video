// 场景模板 bars（柱状对比 + 结论卡）  V2.4 模板库
// 占位符由 scripts/new_scene.py 注入：__ID__ / /*__DATA__*/
function scene___ID__(t){
  const D = /*__DATA__*/{};
  const u = t - (D.t0 || 0);
  const groups = D.groups || [];
  const max = Math.max(1, D.max || Math.max.apply(null, groups.map(g => g.value).concat([1])));
  const CH = D.chartH || 300;
  const barW = D.barW || 92;
  const n = Math.max(1, groups.length);
  const bars = groups.map(function(g, i){
    const at = g.at != null ? g.at : 0.25 + i * (Math.min((D.dur || 2) * 0.42, 1.4) / n);
    const p = eo(prog(u, at, 0.7));
    const h = Math.max(4, Math.round(g.value / max * CH * p));
    const col = g.color || (i === n - 1 ? '#F2A93B' : '#3FB3A6');
    const valTxt = (D.noCount || g.value % 1 !== 0) ? (p > 0 ? g.value : '') : (p <= 0 ? '' : cnt(u, at, 0.7, 0, g.value));
    return `<div style="display:flex;flex-direction:column;align-items:center;justify-content:flex-end;gap:10px;flex:1;min-width:0">
      <div class="din" style="font-size:${g.big ? 56 : 44}px;line-height:1;color:${col};opacity:${clamp(p * 1.6)};text-shadow:0 0 22px ${col}33">${valTxt}<span style="font-size:22px;margin-left:4px;color:#9CB6B9">${D.unit || ''}</span></div>
      <div style="width:${barW}px;max-width:70%;height:${h}px;border-radius:14px 14px 6px 6px;background:linear-gradient(180deg,${col},${col}66);box-shadow:0 0 30px ${col}2e"></div>
      <div style="font-size:23px;color:#A9C4C4;font-weight:600;letter-spacing:.5px">${g.name || g.label || ''}</div>
      ${g.note ? `<div style="font-size:18px;color:#7F9EA3;margin-top:-4px">${g.note}</div>` : ''}
    </div>`;
  }).join('');
  const left = `<div style="position:absolute;left:0;top:0;width:520px;height:100%;border-radius:24px;background:rgba(6,22,27,.72);border:1px solid rgba(255,255,255,.08);padding:24px 22px 16px;display:flex;flex-direction:column;box-shadow:0 20px 50px rgba(0,0,0,.28)">
    <div style="display:flex;align-items:baseline;justify-content:space-between"><div style="font-size:23px;color:#A9C4C4;letter-spacing:1px;font-weight:600">${D.chartTitle || ''}</div><div style="font-size:18px;color:#5F8086">${D.chartSub || ''}</div></div>
    <div style="display:flex;align-items:flex-end;gap:14px;flex:1;padding:10px 14px 0">${bars}</div>
  </div>`;
  const v = D.verdict || {};
  const vAt = v.at != null ? v.at : Math.min((D.dur || 2) * 0.45, 1.8);
  const right = `<div style="position:absolute;left:548px;top:0;width:368px;height:100%;border-radius:24px;background:linear-gradient(160deg,rgba(18,52,60,.92),rgba(8,26,32,.9));border:1px solid rgba(101,220,203,.26);padding:26px 24px;display:flex;flex-direction:column;box-shadow:0 20px 50px rgba(0,0,0,.3), inset 0 1px 0 rgba(255,255,255,.05)">
    <div style="font-size:22px;color:#8FA9AE;letter-spacing:1px">${v.title || ''}</div>
    <div style="display:flex;align-items:flex-end;gap:8px;margin-top:6px;${pop(u, vAt, 0.5, 14, 0.9)}">
      <div class="din" style="font-size:96px;line-height:1;color:${v.color || '#65DCCB'};text-shadow:0 0 34px ${v.color || '#65DCCB'}3d">${v.num != null ? cnt(u, vAt, 0.6, 0, v.num) : (v.value || '')}</div>
      <div style="font-size:32px;color:#A9C4C4;padding-bottom:12px">${v.unit || ''}</div>
    </div>
    ${v.note ? `<div style="${rise(u, vAt + 0.55, 0.4, 10)}margin-top:16px;font-size:23px;color:#8FA9AE;line-height:1.55">${v.note}</div>` : ''}
    ${v.sub ? `<div style="${rise(u, vAt + 0.85, 0.4, 10)}margin-top:auto;display:flex;align-items:center;gap:10px;font-size:23px;color:${v.subColor || '#FFB558'};font-weight:700"><span style="width:8px;height:8px;border-radius:50%;background:${v.subColor || '#F2A93B'}"></span>${v.sub}</div>` : ''}
  </div>`;
  return demoShell(t, { overline: D.overline || '', h1: D.h1 || '', body: left + right, steps: D.steps || [], active: D.active != null ? D.active : (D.stepsAt || []).filter(x => u >= x).length - 1 });
}

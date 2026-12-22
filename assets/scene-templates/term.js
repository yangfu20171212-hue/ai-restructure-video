// 场景模板 term（术语 / 仪器 / 产品 图卡 —— 工作台内嵌「左图右文」）  V2.8 模板库
// 左：9:16 术语配图卡（term_assets/make_term_card.py 出的 1080×1920 PNG，脚本已叠好标题/说明/声明）
// 右：术语名 + 英文 + 一句话口径 + 要点（≤3 条）+ 合规角标（实物图显示图源）
// 字段：term en img caption points[] foot credit kicker
//       可选：pointsAt（数组，场景内相对秒；默认 0.52 起每条 +0.20）；active/steps/stepsAt 走 demoShell
// 占位符由 scripts/new_scene.py 注入：__ID__ / /*__DATA__*/
function scene___ID__(t){
  const D = /*__DATA__*/{};
  const u = t - (D.t0 || 0);
  const points = D.points || [];
  const isReal = D.source_type && D.source_type !== 'ai_illustration' && D.source_type !== 'icon';

  // 左：9:16 配图卡（stage-body 高 612 → 宽 330 高 587，正好落满）
  const imgHtml = `<div style="${rise(u, 0.10, 0.45, 18, 0, 0.02)}flex:none;width:330px;height:587px;border-radius:22px;overflow:hidden;background:#EAF6F4;border:1px solid rgba(101,220,203,.38);box-shadow:0 22px 48px rgba(0,0,0,.45),0 0 0 4px rgba(101,220,203,.08)">
      <img src="${D.img || ''}" alt="" style="display:block;width:100%;height:100%;object-fit:cover" onerror="this.style.opacity=0">
    </div>`;

  // 右：文字区
  const cap = D.caption
    ? `<div style="${rise(u, 0.40, 0.42, 14)}margin-top:18px;padding:16px 20px;border-radius:18px;background:rgba(6,22,27,.74);border:1px solid rgba(101,220,203,.24);border-left:4px solid #65DCCB">
        <div style="font-size:26px;line-height:1.52;color:#E4F4F2;font-weight:500;letter-spacing:.3px">${D.caption}</div>
      </div>` : '';

  const pts = points.map(function(p, i){
    const at = (D.pointsAt && D.pointsAt[i] != null) ? D.pointsAt[i] : (0.52 + i * 0.20);
    const txt = typeof p === 'string' ? p : (p.text || '');
    const k = (typeof p === 'object' && p && p.k) ? `<span style="color:#F4D27A;font-weight:800;margin-right:8px">${p.k}</span>` : '';
    return `<div style="${rise(u, at, 0.36, 10)}display:flex;align-items:flex-start;gap:12px;margin-top:11px">
      <span style="flex:none;width:9px;height:9px;margin-top:11px;background:#65DCCB;border-radius:2px;transform:rotate(45deg)"></span>
      <div style="min-width:0;font-size:24px;line-height:1.42;color:#C7DBDD;letter-spacing:.2px">${k}${txt}</div>
    </div>`;
  }).join('');

  const footTxt = D.foot || (isReal ? '实物/官方图片 · 仅作科普展示 · 不构成医疗建议' : '科普示意 · 非临床治疗图 · 不构成医疗建议');
  const creditTxt = D.credit ? `<div style="margin-top:8px;font-size:18px;color:#8FA9AE;letter-spacing:.5px">图源：${D.credit}</div>` : '';
  const footHtml = `<div style="${rise(u, 0.78, 0.38, 8)}margin-top:auto;padding-top:12px">
      <span style="display:inline-flex;align-items:center;gap:8px;font-size:19px;font-weight:700;letter-spacing:1px;color:#EBA94B;border:1px solid rgba(235,169,75,.38);background:rgba(235,169,75,.08);border-radius:999px;padding:7px 16px">${footTxt}</span>
      ${creditTxt}
    </div>`;

  const rightHtml = `<div style="flex:1;min-width:0;height:587px;display:flex;flex-direction:column;overflow:hidden">
    <div style="${rise(u, 0.18, 0.38, 10)}font-size:20px;letter-spacing:4px;color:#6FDCCB;font-weight:600">${D.kicker || 'TERM CARD · 术语图卡'}</div>
    <div style="${rise(u, 0.24, 0.40, 14)}margin-top:10px;font-size:48px;line-height:1.18;font-weight:900;color:#F4FAF9;letter-spacing:1px">${D.term || ''}</div>
    ${D.en ? `<div style="${rise(u, 0.30, 0.38, 8)}margin-top:8px;font-size:19px;letter-spacing:2.6px;color:#8FA9AE;font-weight:500;text-transform:uppercase">${D.en}</div>` : ''}
    <div style="${rise(u, 0.32, 0.40, 6)}margin-top:16px;height:2px;width:100%;background:linear-gradient(90deg,rgba(101,220,203,.85),rgba(101,220,203,.06))"></div>
    ${cap}
    <div style="margin-top:6px">${pts}</div>
    ${footHtml}
  </div>`;

  const body = `<div style="position:absolute;inset:0;display:flex;gap:26px;align-items:flex-start">${imgHtml}${rightHtml}</div>`;
  return demoShell(t, {
    overline: D.overline || '术语卡 · 先看图再看结论',
    h1: D.h1 || D.term || '',
    body: body,
    steps: D.steps || [],
    active: D.active != null ? D.active : (D.stepsAt || []).filter(function(x){ return u >= x; }).length - 1
  });
}
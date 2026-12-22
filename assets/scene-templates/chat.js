// 场景模板 chat（群聊催问 + AI 分析）  V2.4 模板库
// 占位符由 scripts/new_scene.py 注入：__ID__ / /*__DATA__*/
function scene___ID__(t){
  const D = /*__DATA__*/{};
  const u = t - (D.t0 || 0);
  const dur = Math.max(0.001, D.dur || 1);
  const ROLES = D.roles || {};
  const msgs = D.messages || [];
  const msgHtml = msgs.map((m, i) => {
    const who = ROLES[m.who] || { av: m.who.slice(0, 1), grad: 'linear-gradient(140deg,#7E9FA4,#3E5F66)', fg: '#08181C' };
    const at = m.at != null ? m.at : 0.15 + i * (Math.min(dur * 0.45, 1.8) / Math.max(1, msgs.length));
    const st = pop(u, at, 0.38, 14, 0.9);
    const hl = m.hl ? 'border-color:rgba(242,169,59,.55);background:rgba(242,169,59,.12);font-weight:700;' : '';
    return `<div style="${st}display:flex;gap:12px;align-items:flex-start;margin-bottom:15px">
      <div style="width:44px;height:44px;border-radius:14px;background:${who.grad};color:${who.fg};font-size:21px;font-weight:900;display:flex;align-items:center;justify-content:center;flex:none;box-shadow:0 6px 14px rgba(0,0,0,.28)">${who.av}</div>
      <div style="max-width:322px">
        <div style="font-size:16px;color:#7E9FA4;margin:1px 0 6px 2px;letter-spacing:1px">${m.who}</div>
        <div style="padding:13px 17px;border-radius:4px 18px 18px 18px;background:#173A42;border:1px solid rgba(255,255,255,.07);font-size:24px;line-height:1.4;color:#E9F4F2;font-weight:500;${hl}">${m.text}</div>
      </div>
    </div>`;
  }).join('');
  const ai = D.ai || {};
  const aiR = ai.result || {};
  const aiStart = ai.startAt != null ? ai.startAt : Math.min(dur * 0.48, 2.2);
  const aiResAt = ai.resultAt != null ? ai.resultAt : Math.min(dur * 0.72, 3.4);
  const showRes = u >= aiResAt;
  const analyzing = u >= aiStart && !showRes;
  const dots = '.'.repeat(1 + Math.floor(u * 2.6) % 3);
  let aiBody;
  if (analyzing) {
    aiBody = `<div style="height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:20px;padding-bottom:30px">
      <div style="width:84px;height:84px;border-radius:50%;border:1px solid rgba(101,220,203,.35);display:flex;align-items:center;justify-content:center;color:#65DCCB;font-size:36px;background:rgba(101,220,203,.07)">✦</div>
      <div style="font-size:24px;color:#B9D6D3;letter-spacing:1px">${ai.analyzingText || '正在分析数据'}<span class="din" style="letter-spacing:3px;margin-left:4px">${dots}</span></div>
      <div style="width:270px;height:5px;border-radius:3px;background:rgba(255,255,255,.08);overflow:hidden"><div style="height:100%;width:${Math.min(100, ((u - aiStart) / Math.max(0.2, aiResAt - aiStart)) * 100)}%;background:linear-gradient(90deg,#2E8F86,#65DCCB);border-radius:3px"></div></div>
      ${ai.analyzingNote ? `<div style="font-size:19px;color:#6C8D92">${ai.analyzingNote}</div>` : ''}
    </div>`;
  } else if (showRes) {
    aiBody = `<div style="${pop(u, aiResAt, 0.45, 12, 0.94)}display:flex;align-items:baseline;justify-content:space-between">
        <div style="font-size:22px;color:#8FA9AE;letter-spacing:1px">${aiR.chartTitle || ''}</div><div style="font-size:18px;color:#5F8086">${aiR.chartNote || ''}</div></div>
      <div style="display:flex;align-items:flex-end;gap:10px;margin-top:2px">${aiR.pct ? `<div class="din" style="font-size:76px;line-height:1.05;color:${aiR.pctColor || '#FFB558'}">${aiR.pct}</div>` : ''}<div style="font-size:20px;color:#9CB6B9;padding-bottom:12px">${aiR.pctNote || ''}</div></div>
      <div style="height:1px;background:linear-gradient(90deg,rgba(255,255,255,.12),rgba(255,255,255,.02));margin:18px 0 16px"></div>
      <div style="font-size:22px;color:#8FA9AE;letter-spacing:1px">${aiR.label || ''}</div>
      <div style="display:flex;align-items:flex-end;gap:12px;margin-top:2px;${pop(u, aiResAt + 0.25, 0.45, 14, 0.88)}">
        <div class="din" style="font-size:100px;line-height:1;color:${aiR.color || '#65DCCB'};text-shadow:0 0 30px ${aiR.color || '#65DCCB'}44">${aiR.num != null ? cnt(u, aiResAt + 0.25, 0.55, 0, aiR.num) : aiR.value || ''}<span style="font-size:38px;margin-left:6px">${aiR.unit || ''}</span></div>
        ${aiR.side ? `<div style="padding-bottom:13px;font-size:20px;color:#8FA9AE;line-height:1.5">${aiR.side}</div>` : ''}
      </div>
      ${aiR.foot ? `<div style="margin-top:16px;display:flex;align-items:flex-start;gap:9px;font-size:18px;color:#87A3A6;line-height:1.4;${rise(u, aiResAt + 0.8, 0.4, 8)}"><span style="width:7px;height:7px;border-radius:50%;background:#F2A93B;margin-top:8px;flex:none"></span>${aiR.foot}</div>` : ''}`;
  } else {
    aiBody = `<div style="height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px;opacity:.8;padding-bottom:30px">
      <div style="width:78px;height:78px;border-radius:50%;border:1px solid rgba(101,220,203,.3);display:flex;align-items:center;justify-content:center;color:#65DCCB;font-size:34px;background:rgba(101,220,203,.06)">✦</div>
      <div style="font-size:22px;color:#8FA9AE;letter-spacing:1px">${ai.waitText || '等待数据…'}<span class="din" style="letter-spacing:3px;margin-left:4px">${dots}</span></div>
    </div>`;
  }
  const left = `<div style="position:absolute;left:0;top:0;width:452px;height:100%;border-radius:24px;background:rgba(6,22,27,.78);border:1px solid rgba(255,255,255,.08);overflow:hidden;box-shadow:0 20px 50px rgba(0,0,0,.3)">
    <div style="height:60px;display:flex;align-items:center;gap:12px;padding:0 22px;border-bottom:1px solid rgba(255,255,255,.07);background:rgba(255,255,255,.02)">
      <div style="width:34px;height:34px;border-radius:10px;background:rgba(242,169,59,.18);border:1px solid rgba(242,169,59,.4);color:#FFB558;display:flex;align-items:center;justify-content:center;font-size:17px;font-weight:900">群</div>
      <div style="font-size:23px;font-weight:700;color:#E8F3F1;white-space:nowrap">${D.group || '门店群'}${D.groupCount ? `<span style="color:#7A9CA1;font-weight:400;font-size:20px">（${D.groupCount}）</span>` : ''}</div>
      <div style="margin-left:auto;font-size:18px;color:#6C8D92" class="din">${D.time || '09:14'}</div>
    </div>
    <div style="padding:22px 18px 10px">
      <div style="text-align:center;font-size:17px;color:#5F8086;margin-bottom:13px;letter-spacing:1px">${D.dateLabel || '今天'}</div>
      ${msgHtml}
    </div>
    <div style="position:absolute;left:0;bottom:0;width:100%;height:54px;border-top:1px solid rgba(255,255,255,.06);display:flex;align-items:center;padding:0 22px;color:#5F8086;font-size:19px">对方正在输入…<span class="din" style="margin-left:6px;letter-spacing:2px">···</span></div>
  </div>`;
  const right = `<div style="position:absolute;left:480px;top:0;width:436px;height:100%;border-radius:24px;background:linear-gradient(160deg,rgba(18,52,60,.92),rgba(8,26,32,.9));border:1px solid rgba(101,220,203,${showRes ? 0.34 : 0.16});overflow:hidden;box-shadow:0 20px 50px rgba(0,0,0,.3), inset 0 1px 0 rgba(255,255,255,.05)">
    <div style="height:60px;display:flex;align-items:center;gap:12px;padding:0 22px;border-bottom:1px solid rgba(255,255,255,.07);background:rgba(101,220,203,.04)">
      <div style="width:34px;height:34px;border-radius:10px;background:rgba(101,220,203,.16);border:1px solid rgba(101,220,203,.45);color:#65DCCB;display:flex;align-items:center;justify-content:center;font-size:17px;font-weight:900">✦</div>
      <div style="font-size:23px;font-weight:700;color:#E8F3F1">${ai.name || 'AI 建议'}</div>
      <div style="margin-left:auto;font-size:15px;color:#6C8D92;letter-spacing:1px">SIMULATED</div>
    </div>
    <div style="padding:24px 24px 0;height:calc(100% - 60px)">${aiBody}</div>
  </div>`;
  return demoShell(t, { overline: D.overline || '', h1: D.h1 || '', body: left + right, steps: D.steps || [], active: D.active != null ? D.active : (D.stepsAt || []).filter(x => u >= x).length - 1 });
}

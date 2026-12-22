// 场景模板 cta（片尾 CTA 卡：品牌收束 + 本期资料 + 回复关键词领取 + 可选下期预告）  V2.7 模板库
// 对应 scene_frames 类型 type=end（不透明整幅，放成片最后 2~3 秒）
// 时间字段均为「场景内相对秒」；默认：标题 0.06 / 资料卡 0.20 / CTA 按钮 0.30 / 预告 0.46 / 署名 0.52
// 字段：ep total brandLogo brandName brandSub overline title giftLabel giftTitle
//       ctaPrefix ctaKeyword ctaNote next{label,text} author
//       可选时间：giftAt ctaAt nextAt authorAt；可选按钮强调：ctaPulse（呼吸周期秒，默认 1.05，0 关闭）
// 占位符由 scripts/new_scene.py 注入：s14 / /*__DATA__*/
function scene_s14(t){
  const D = {"ep": "001", "total": "100", "overline": "用 AI 重做一家医美机构", "title": "用 <span style='color:#6FE3D3'>AI</span> 解决<br><span style='color:#FFDF8C'>100 个</span>医美经营难题", "giftLabel": "本期带走 · 可落地资料", "giftTitle": "库存分析提示词 <span style='color:#65DCCB'>＋</span> 备货测算表", "ctaPrefix": "评论区回复", "ctaKeyword": "备货", "ctaNote": "领取本期资料", "author": "李刚 <span style='color:#4E7076;margin:0 10px'>·</span> 漾肤轻医美创始人 <span style='color:#4E7076;margin:0 10px'>·</span> 一个正在用 AI 重做自己机构的创业者", "t0": 142.3333, "dur": 2.2667};
  const u = t - (D.t0 || 0);
  const ep = D.ep || '001';
  const total = D.total || '100';
  const giftAt = D.giftAt != null ? D.giftAt : 0.20;
  const ctaAt = D.ctaAt != null ? D.ctaAt : 0.30;
  const nextAt = D.nextAt != null ? D.nextAt : 0.46;
  const authorAt = D.authorAt != null ? D.authorAt : 0.52;
  const pulsePeriod = D.ctaPulse != null ? D.ctaPulse : 1.05;

  const hdrOp = clamp(prog(u, 0.03, 0.4));
  const p2 = eo(prog(u, 0.05, 0.6));
  const e = eo(prog(u, 0.06, 0.55));
  const divOp = clamp(prog(u, 0.16, 0.5));
  const cgP = prog(u, giftAt, 0.45), cgE = eo(cgP);
  const bp = prog(u, ctaAt, 0.36), be = eo(bp);
  // CTA 按钮呼吸：提示「回复关键词」这个动作（比静态按钮更显性，不闪烁不刺眼）
  const pu = Math.max(0, u - ctaAt);
  const on = u >= ctaAt ? 1 : 0;
  const pl = (pulsePeriod > 0 && on) ? (0.5 + 0.5 * Math.sin(pu * 2 * Math.PI / pulsePeriod)) : 0;
  const btnScale = 1 + 0.028 * pl;
  const btnGlow = 0.24 + 0.44 * pl;
  const nxP = prog(u, nextAt, 0.42), nxE = eo(nxP);
  const auOp = clamp(prog(u, authorAt, 0.45) * 1.4);

  const headerHtml = `<div class="header" style="opacity:${hdrOp}">
    <div class="brand"><div class="logo">${D.brandLogo || 'AI'}</div><div>
      <div class="brand-name">${D.brandName || 'AI重构医美'}</div>
      <div class="brand-sub">${D.brandSub || '用 AI 重做一家医美机构'}</div>
    </div></div>
    <div class="hdr-right"><div class="ep din">${ep}<small> / ${total}</small></div></div>
  </div>`;

  const titleHtml = `<div style="position:absolute;left:62px;top:330px;width:956px;text-align:center">
    <div style="font-size:23px;letter-spacing:5px;color:#65DCCB;font-weight:500;opacity:${clamp(p2 * 1.5)};transform:translateY(${((1 - p2) * 14).toFixed(2)}px)">${D.overline || D.brandSub || '用 AI 重做一家医美机构'}</div>
    <div style="margin-top:24px;font-size:86px;font-weight:900;line-height:1.2;letter-spacing:2px;color:#F6FBFA;opacity:${clamp(e * 1.4)};transform:translateY(${((1 - e) * 26).toFixed(2)}px)">${D.title || ''}</div>
    <div style="margin:44px auto 0;width:120px;height:3px;border-radius:2px;background:linear-gradient(90deg,transparent,#65DCCB,transparent);opacity:${divOp}"></div>
  </div>`;

  const giftHtml = `<div style="opacity:${clamp(cgP * 1.5)};transform:translateY(${((1 - cgE) * 24).toFixed(2)}px);border-radius:30px;background:linear-gradient(150deg,rgba(19,52,60,.92),rgba(9,28,34,.92));border:1px solid rgba(101,220,203,.28);padding:34px 42px 36px;box-shadow:0 30px 70px rgba(0,0,0,.5)">
    <div style="font-size:22px;letter-spacing:4px;color:#7A9CA1;font-weight:500">${D.giftLabel || '本期带走 · 可落地资料'}</div>
    <div style="margin-top:14px;font-size:40px;font-weight:900;color:#F4FAF9;letter-spacing:.5px;line-height:1.28">${D.giftTitle || ''}</div>
    <div style="margin-top:22px;display:flex;align-items:center;gap:18px;opacity:${clamp(bp * 1.8)};transform:translateY(${((1 - be) * 14).toFixed(2)}px)">
      <span style="display:inline-flex;align-items:center;justify-content:center;height:64px;padding:0 30px;border-radius:999px;background:linear-gradient(135deg,#7BE7D6,#3BB5A7);color:#042321;font-size:31px;font-weight:900;letter-spacing:1px;white-space:nowrap;transform:scale(${btnScale.toFixed(4)});transform-origin:left center;box-shadow:0 0 ${(20 * btnGlow).toFixed(1)}px rgba(123,231,214,${btnGlow.toFixed(2)}),0 10px 28px rgba(0,0,0,.35)">${D.ctaPrefix || '评论区回复'}「${D.ctaKeyword || ''}」</span>
      <span style="font-size:27px;color:#C7DBDD;letter-spacing:1px">${D.ctaNote || '领取本期资料'}</span>
    </div>
  </div>`;

  const nextHtml = (D.next && D.next.text)
    ? `<div style="margin-top:26px;display:flex;justify-content:center;opacity:${clamp(nxP * 1.6)};transform:translateY(${((1 - nxE) * 14).toFixed(2)}px)">
        <div style="display:inline-flex;align-items:center;gap:14px;padding:13px 28px;border-radius:999px;background:rgba(9,28,34,.78);border:1px solid rgba(101,220,203,.26)">
          <span style="font-size:21px;letter-spacing:3px;color:#7FA6A9;font-weight:500;white-space:nowrap">${D.next.label || '下期预告'}</span>
          <span style="font-size:25px;color:#E4F4F2;font-weight:700;letter-spacing:.5px">${D.next.text}</span>
        </div>
      </div>`
    : '';

  const authorHtml = `<div style="position:absolute;left:0;top:1436px;width:1080px;text-align:center;font-size:25px;color:#8FA9AE;letter-spacing:1.5px;opacity:${auOp}">${D.author || ''}</div>`;

  return `<div class="endcard">
    <div class="bg-vignette"></div>
    ${headerHtml}
    ${titleHtml}
    <div style="position:absolute;left:90px;top:960px;width:900px;display:flex;flex-direction:column">
      ${giftHtml}
      ${nextHtml}
    </div>
    ${authorHtml}
    <div class="grain"></div>
  </div>`;
}

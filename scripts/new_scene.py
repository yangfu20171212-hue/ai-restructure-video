#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""V2.4 场景模板生成器 —— 把 `assets/scene-templates/<type>.js` 模板 + 一份 JSON 数据
生成可直接渲染的 `ui/scenes_<id>.js`（function scene_<id>(t)）。

用法：
  python3 new_scene.py --list
  python3 new_scene.py --type chat --id s5 --scenes scene_frames.json --data chat.json --out ui/scenes_s5.js
  python3 new_scene.py --type bars --id s5 --scenes scene_frames.json --example --out ui/scenes_s5.js
  python3 new_scene.py --type table --id s5 --fa 900 --fb 1200 --frames 300 --example --register
  cat chat.json | python3 new_scene.py --type chat --id s5 --scenes scene_frames.json --data - --out ui/scenes_s5.js

说明：
  - 数据里的时间（at / startAt / resultAt / stepsAt …）都是「场景内相对秒」（u = 成片秒 − t0），
    不用自己算成片绝对时间；t0/dur 由脚本按 scene_frames.json 的 fa/fb 自动注入。
  - `--register` 会把该场景追加进 scene_frames.json（若没有）并在 app.js 的 switch 里登记；
    scenes.js 的合并仍需自己执行（脚本会打印命令）。
  - 各类型的数据字段见 `references/scene-templates.md` 或运行 `--example` 看样例。
  - `--type cta` 是片尾 CTA 卡（场景类型 end，非 demo）：默认 2~3 秒，CTA 按钮带呼吸提示；
    `next` 可选（填了才显示下期预告）；`--register` 时自动登记为 type=end。
  - `--type term`（V2.8）是术语/仪器/产品图卡（demo 场景）：左侧 9:16 配图卡（`term_assets/*.png`，
    路径相对 ui/index.html 写 `../term_assets/xx.png`）＋右侧术语名/一句话/要点/合规角标；
    配图先由 `make_term_card.py` 生成，规范见 `references/term-visual-spec.md`。
"""
import argparse, json, os, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TPL_DIR = HERE.parent / "assets" / "scene-templates"

EXAMPLES = {
    "chat": {
        "overline": "第一步 · 现场问题",
        "h1": "店长在群里催，<span class='t'>AI</span> 却让<span class='a'>少进货</span>",
        "group": "漾肤 · 门店群", "groupCount": 4, "time": "09:14", "dateLabel": "今天 09:12",
        "roles": {
            "店长": {"av": "店", "grad": "linear-gradient(140deg,#F7BC62,#D9822E)", "fg": "#2B1603"},
            "咨询师": {"av": "咨", "grad": "linear-gradient(140deg,#8FC3F0,#3F76B8)", "fg": "#0B1E33"}
        },
        "messages": [
            {"who": "店长", "at": 0.2, "text": "姐，玻尿酸只剩 <b style='color:#FFB558'>6 盒</b>了"},
            {"who": "店长", "at": 0.95, "hl": True, "text": "这个货到底<span style='color:#FFB558'>什么时候能到</span>？"},
            {"who": "咨询师", "at": 1.7, "text": "周六还有 <b style='color:#FFD98A'>18 支玻尿酸</b>"}
        ],
        "ai": {
            "name": "AI 建议", "waitText": "读取 9 月出库表", "analyzingText": "正在分析 9 月出库数据",
            "analyzingNote": "读取 28 天 · 56 条记录", "startAt": 2.4, "resultAt": 3.2,
            "result": {
                "chartTitle": "近 4 周出库量", "chartNote": "9 月 vs 8 月", "pct": "−50%", "pctNote": "用量下降",
                "label": "建议下月采购", "num": 28, "unit": "盒",
                "side": "上月 56 盒<br><span style='color:#FFB558'>下调 28 盒</span>",
                "foot": "仅基于出库表 · 未核对库存流水"
            }
        },
        "steps": ["读取出库表", "对比用量", "给出建议"], "stepsAt": [0, 2.4, 3.2]
    },
    "bars": {
        "overline": "第二步 · 数据对比",
        "h1": "8 月 vs 9 月：<span class='a'>用量腰斩</span>",
        "chartTitle": "近两月出库量", "chartSub": "模拟数据 · 盒", "max": 60, "unit": "盒",
        "groups": [
            {"name": "8 月", "value": 56, "color": "#3FB3A6"},
            {"name": "9 月", "value": 28, "color": "#F2A93B"}
        ],
        "verdict": {"title": "建议下月采购", "num": 28, "unit": "盒", "note": "上月 56 盒", "sub": "下调 28 盒"},
        "steps": ["导入出库表", "对比用量", "生成建议"], "stepsAt": [0, 0.6, 1.4]
    },
    "table": {
        "overline": "第三步 · 核对明细",
        "h1": "把<span class='t'>出库流水</span>和<span class='a'>库存流水</span>放在一起",
        "title": "9 月库存流水（节选）", "sub": "模拟数据",
        "columns": [{"name": "日期", "w": 0.8}, {"name": "品项", "w": 1.4}, {"name": "出库", "w": 0.7}, {"name": "结存", "w": 0.8}, {"name": "状态", "w": 1.1}],
        "rows": [
            ["09-03", "玻尿酸 1ml", "4 盒", "6 盒", "偏低"],
            ["09-08", "玻尿酸 1ml", "6 盒", "0 盒", "缺货"],
            ["09-12", "玻尿酸 1ml", "3 盒", "0 盒", "缺货"],
            ["09-16", "玻尿酸 1ml", "5 盒", "3 盒", "偏低"]
        ],
        "hlRow": 1,
        "foot": {"left": "14 天缺货 / 14 天有货", "right": "有货日均出库 2.0 盒"},
        "steps": ["出库表", "库存流水", "按日匹配"], "stepsAt": [0, 0.6, 1.2]
    },
    "calendar": {
        "overline": "第四步 · 按天还原",
        "h1": "28 天里，<span class='a'>14 天缺货</span>、14 天有货",
        "title": "9 月库存日历", "sub": "9/1–9/28 · 玻尿酸 · 28 天",
        "days": [{"d": i, "st": "ok", "tag": "有货"} for i in range(1, 15)]
               + [{"d": i, "st": "out", "tag": "缺货"} for i in range(15, 29)],
        "legend": [{"st": "ok", "label": "有货", "n": 14}, {"st": "out", "label": "缺货", "n": 14}],
        "note": "有货日均仍出库 2.0 盒",
        "steps": ["出库表", "库存流水", "按日匹配"], "stepsAt": [0, 0.4, 0.8]
    },
    "kpi": {
        "overline": "第五步 · 结果",
        "h1": "总备货 <span class='y'>56 盒</span>：已到 21 ＋ 待补 5 ＋ 在途 30",
        "cards": [
            {"label": "已完成", "num": 21, "unit": "盒", "note": "已入库", "color": "#65DCCB"},
            {"label": "分批到货", "num": 51, "unit": "盒", "note": "含在途 30", "color": "#7BE3B4"},
            {"label": "需提前补", "num": 5, "unit": "盒", "note": "预约改期", "color": "#F2A93B"}
        ],
        "bottom": "总备货 <span style='color:#65DCCB'>56 盒</span> · 不再按出库表 28 盒下采购",
        "steps": ["出库表", "库存流水", "预约核对", "给出结论"], "stepsAt": [0, 0.4, 0.8, 1.2]
    },
    "steps": {
        "overline": "第六步 · 行动清单",
        "h1": "把缺货误读成<span class='a'>需求下降</span>，会做出<span class='r'>错误决策</span>",
        "title": "TODAY · 三步自查",
        "items": [
            {"no": "01", "title": "先看库存流水", "sub": "出库表只反映“卖了多少”，不反映“有没有得卖”", "color": "#65DCCB", "at": 0.25},
            {"no": "02", "title": "按日匹配出库与库存", "sub": "区分 4 种日状态：有货有出库 / 有货零出库 / 缺货有单 / 缺货无单", "color": "#F4D27A", "at": 0.8},
            {"no": "03", "title": "把改期预约算进来", "sub": "28 盒已含改期补做，备货 56 盒才是安全线", "color": "#F2A93B", "at": 1.35}
        ],
        "conclusion": "缺货，不等于需求下降",
        "conclAt": 2.0,
        "steps": ["识别风险", "按日核对", "算准备货"], "stepsAt": [0, 0.8, 1.6]
    },
    "cta": {
        "ep": "001", "total": "100",
        "overline": "用 AI 重做一家医美机构",
        "title": "用 <span style='color:#6FE3D3'>AI</span> 解决<br><span style='color:#FFDF8C'>100 个</span>医美经营难题",
        "giftLabel": "本期带走 · 可落地资料",
        "giftTitle": "库存分析提示词 <span style='color:#65DCCB'>＋</span> 备货测算表",
        "ctaPrefix": "评论区回复", "ctaKeyword": "备货", "ctaNote": "领取本期资料",
        "next": {"label": "下期预告", "text": "002 · 用 AI 重构的下一个经营难题"},
        "author": "李刚 <span style='color:#4E7076;margin:0 10px'>·</span> 漾肤轻医美创始人 <span style='color:#4E7076;margin:0 10px'>·</span> 一个正在用 AI 重做自己机构的创业者"
    },
    "term": {
        "overline": "术语卡 · 四大材料先分清",
        "h1": "先分清：<span class='t'>填充剂</span> vs <span class='y'>胶原刺激剂</span>",
        "kicker": "TERM CARD · 术语图卡 01",
        "term": "填充剂 vs 胶原刺激剂",
        "en": "FILLER vs COLLAGEN BIOSTIMULATOR",
        "img": "../term_assets/01_两大底层逻辑_填充剂vs胶原刺激剂.png",
        "caption": "填充剂：打进去什么就撑什么；刺激剂：先搭脚手架，再让身体自己长出组织",
        "points": [
            {"k": "填充剂", "text": "玻尿酸、胶原蛋白：打进去什么就撑什么"},
            {"k": "刺激剂", "text": "童颜针、少女针：微球先当脚手架"},
            {"k": "共同点", "text": "看的不是打了多少，而是留下多少组织"}
        ],
        "foot": "科普示意 · 非临床治疗图 · 不构成医疗建议",
        "source_type": "ai_illustration",
        "steps": ["看术语", "看图解", "记结论"], "stepsAt": [0, 0.6, 1.4]
    }
}


def load_json(path):
    if path == "-":
        return json.loads(sys.stdin.read())
    return json.loads(Path(path).read_text(encoding="utf-8"))


def die(msg):
    print("ERROR:", msg); sys.exit(2)


def main():
    ap = argparse.ArgumentParser(description="V2.4 场景模板生成器")
    ap.add_argument("--list", action="store_true", help="列出可用模板类型与样例数据")
    ap.add_argument("--type", help="模板类型：" + " / ".join(EXAMPLES))
    ap.add_argument("--id", help="场景 id（如 s5），生成 function scene_<id>(t)")
    ap.add_argument("--data", default=None, help="数据 JSON 路径；- 表示 stdin；省略则用 --example")
    ap.add_argument("--example", action="store_true", help="使用内置样例数据")
    ap.add_argument("--scenes", default="scene_frames.json", help="scene_frames.json（默认当前目录）")
    ap.add_argument("--fa", type=int, default=None, help="scene_frames 里没有该 id 时手工指定起帧")
    ap.add_argument("--fb", type=int, default=None, help="手工指定止帧")
    ap.add_argument("--frames", type=int, default=None, help="与 --fa 一起用：--fa + frames 作 fb")
    ap.add_argument("--out", default=None, help="输出 JS（默认 ui/scenes_<id>.js）")
    ap.add_argument("--register", action="store_true", help="把场景追加进 scene_frames.json 并在 app.js 登记 case")
    ap.add_argument("--templates", default=str(TPL_DIR), help="模板目录")
    ap.add_argument("--print-example", action="store_true", help="打印某 type 的样例 JSON 后退出")
    a = ap.parse_args()

    if a.list or a.print_example:
        print("模板类型：" + ", ".join(EXAMPLES.keys()))
        if a.print_example and a.type:
            if a.type not in EXAMPLES: die("未知类型 %r" % a.type)
            print(json.dumps(EXAMPLES[a.type], ensure_ascii=False, indent=2))
        return
    if not a.type or not a.id:
        die("需要 --type 与 --id（--list 查看模板）")
    if a.type not in EXAMPLES:
        die("未知类型 %r，可选：%s" % (a.type, "、".join(EXAMPLES)))
    if not re.match(r"^[A-Za-z][A-Za-z0-9_]*$", a.id):
        die("--id 只能字母开头，字母数字下划线（如 s5 / s15）")
    tpl_path = Path(a.templates) / (a.type + ".js")
    if not tpl_path.exists():
        die("模板不存在：%s" % tpl_path)
    tpl = tpl_path.read_text(encoding="utf-8")

    if a.data:
        data = load_json(a.data)
    else:
        print("（未给 --data，使用内置样例数据）", file=sys.stderr)
        data = json.loads(json.dumps(EXAMPLES[a.type], ensure_ascii=False))

    # 定位 fa/fb
    fa, fb = a.fa, a.fb
    if fb is None and fa is not None and a.frames is not None:
        fb = fa + a.frames
    sf_path = Path(a.scenes)
    sf = None
    if sf_path.exists():
        sf = json.loads(sf_path.read_text(encoding="utf-8"))
        for s in sf:
            if s.get("id") == a.id:
                fa, fb = s["fa"], s["fb"]; break
    if fa is None or fb is None:
        die("scene_frames 里没有 %s；请用 --fa/--frames 指定（或 --register 前先给 --fa --frames）" % a.id)
    if fb <= fa:
        die("fb 必须大于 fa")

    data["t0"] = round(fa / 30.0, 4)
    data["dur"] = round((fb - fa) / 30.0, 4)
    if "/*__DATA__*/{}" not in tpl:
        die("模板里找不到 /*__DATA__*/{} 占位符：%s" % tpl_path)
    js = tpl.replace("__ID__", a.id).replace("/*__DATA__*/{}", json.dumps(data, ensure_ascii=False))
    out = Path(a.out) if a.out else Path("ui") / ("scenes_%s.js" % a.id)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(js, encoding="utf-8")
    print("OK %s  ← 模板 %s（%d 帧 / %.2fs）" % (out, a.type, fb - fa, (fb - fa) / 30.0))

    if a.register:
        sf_path = Path(a.scenes)
        if not sf_path.exists():
            print("WARN: 没有 %s，跳过登记" % sf_path); return
        sf = json.loads(sf_path.read_text(encoding="utf-8"))
        if not any(s.get("id") == a.id for s in sf):
            sf.append({"id": a.id, "type": ("end" if a.type == "cta" else "demo"), "fa": fa, "fb": fb})
            sf.sort(key=lambda s: s["fa"])
            sf_path.write_text(json.dumps(sf, ensure_ascii=False, separators=(", ", ": ")), encoding="utf-8")
            print("已登记到 %s：%s [%d,%d)" % (sf_path, a.id, fa, fb))
        app = Path("ui") / "app.js"
        if app.exists():
            t = app.read_text(encoding="utf-8")
            if ("case '%s'" % a.id) not in t and ("case \"%s\"" % a.id) not in t:
                t = t.replace("  }\n  document.getElementById('root')",
                              "    case '%s': html=call('scene_%s'); break;\n  }\n  document.getElementById('root')" % (a.id, a.id), 1)
                app.write_text(t, encoding="utf-8")
                print("已在 %s 登记 case '%s'" % (app, a.id))
            else:
                print("app.js 已有 case '%s'" % a.id)

    # 下一步提示
    print("""
下一步：
  1) 若该场景是新加的：确认 scene_frames.json 与 ui/data.js 已含它（--register 已处理前者；重新生成 data.js：
     python3 $SK/scripts/build_data.py --captions captions.json --scenes scene_frames.json --out ui/data.js）
  2) 重建合并文件：不用手工 cat —— render_scene.py / run_all.py 会自动把 scenes_full.js + scenes_s*.js 合并成 scenes.js
  3) 预览单帧：cd <工程目录> && python3 $SK/scripts/render_scene.py <id> 0 1   → 看 gfx/<id>/00001.png
  4) 全量渲染该场景：python3 $SK/scripts/render_scene.py <id>
  5) 一条命令收尾（合成+三QA+归档）：python3 $SK/scripts/run_all.py --render <id> --audio final_audio_raw.wav --out final.mp4 --deliver <交付目录>""")


if __name__ == "__main__":
    main()

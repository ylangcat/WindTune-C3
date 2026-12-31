# -*- coding: utf-8 -*-
"""自包含 HTML 评审报告：本地审计证据 + 版图 SVG + 模型评审 + 多模型共识。

不引用任何外部 CSS/JS/字体，离线可直接双击打开或通过邮件发送。
"""
import html
import json

from . import __version__
from .llm.review import CATEGORY_LABELS, SEV_RANK

CSS = """
*{box-sizing:border-box}
body{margin:0;background:#eef1f6;color:#0f172a;font:15px/1.65 "Segoe UI","Microsoft YaHei",system-ui,sans-serif}
.wrap{max-width:1080px;margin:0 auto;padding:28px 22px 60px}
header.hero{background:linear-gradient(135deg,#0b1f33 0%,#123a5c 55%,#155e75 100%);color:#fff;border-radius:18px;padding:28px 32px;position:relative;overflow:hidden}
header.hero:after{content:"";position:absolute;right:-60px;top:-80px;width:280px;height:280px;border-radius:50%;background:radial-gradient(circle,rgba(56,189,248,.35),transparent 65%)}
.brand{font-size:13px;letter-spacing:.14em;text-transform:uppercase;color:#7dd3fc;font-weight:700}
h1{margin:6px 0 4px;font-size:30px;line-height:1.25}
.sub{color:#b8d4ea;font-size:14px}
.hero-grid{display:flex;gap:22px;align-items:center;justify-content:space-between;flex-wrap:wrap;margin-top:14px}
.verdict{display:inline-flex;align-items:center;gap:10px;font-weight:700;border-radius:999px;padding:7px 16px;font-size:14px}
.v-PASS{background:#064e3b;color:#a7f3d0}.v-PASS_WITH_WARNINGS{background:#78350f;color:#fde68a}.v-FAIL{background:#7f1d1d;color:#fecaca}
.score{font-size:44px;font-weight:800;line-height:1;color:#fff}
.score small{font-size:14px;font-weight:500;color:#b8d4ea}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(118px,1fr));gap:12px;margin:18px 0}
.card{background:#fff;border:1px solid #e2e8f0;border-radius:14px;padding:14px 16px;box-shadow:0 1px 2px rgba(15,23,42,.04)}
.card .k{font-size:12px;color:#64748b;letter-spacing:.02em}
.card .v{font-size:24px;font-weight:800;margin-top:2px;font-variant-numeric:tabular-nums}
.card .u{font-size:12px;color:#94a3b8;font-weight:500}
section{background:#fff;border:1px solid #e2e8f0;border-radius:16px;padding:22px 24px;margin-top:18px;box-shadow:0 1px 2px rgba(15,23,42,.04)}
h2{margin:0 0 14px;font-size:19px;display:flex;align-items:center;gap:8px}
h2 .no{display:inline-flex;width:26px;height:26px;border-radius:8px;background:#0b1f33;color:#7dd3fc;font-size:13px;align-items:center;justify-content:center;font-weight:700}
h3{margin:18px 0 8px;font-size:16px}
table{width:100%;border-collapse:collapse;font-size:13.5px}
th,td{text-align:left;padding:9px 10px;border-bottom:1px solid #e8edf5;vertical-align:top}
th{color:#475569;font-size:12px;letter-spacing:.04em;text-transform:uppercase;background:#f8fafc}
tr:last-child td{border-bottom:0}
.pill{display:inline-block;padding:2px 9px;border-radius:999px;font-size:12px;font-weight:700;white-space:nowrap}
.p-pass,.p-info{background:#e0f2fe;color:#075985}.p-warn,.p-warning{background:#fef3c7;color:#92400e}
.p-fail,.p-error{background:#fee2e2;color:#991b1b}.p-low{background:#dcfce7;color:#166534}
.p-medium{background:#fef3c7;color:#92400e}.p-high{background:#fee2e2;color:#991b1b}.p-unknown{background:#e2e8f0;color:#334155}
.board{background:#07111d;border-radius:14px;padding:10px;display:flex;justify-content:center}
.board svg{max-width:100%;height:auto;border-radius:8px}
.mono{font-family:Consolas,"Cascadia Mono",monospace;font-size:12.5px}
.muted{color:#64748b;font-size:13px}
.consensus{border:1px solid #bae6fd;background:linear-gradient(180deg,#f0f9ff,#fff);border-radius:14px;padding:16px 18px;margin-bottom:14px}
.consensus .big{font-size:16px;font-weight:700;margin-bottom:6px}
.model{border:1px solid #e2e8f0;border-radius:14px;padding:16px 18px;margin-top:14px}
.model .head{display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;align-items:center}
.model .name{font-weight:800;font-size:16px}
.model .meta{font-size:12.5px;color:#64748b}
.finding{border-left:4px solid #cbd5e1;background:#f8fafc;border-radius:0 10px 10px 0;padding:10px 14px;margin:10px 0}
.finding.error{border-left-color:#dc2626}.finding.warning{border-left-color:#d97706}.finding.info{border-left-color:#0284c7}
.finding .t{font-weight:700;font-size:14px}
.finding .e,.finding .s{font-size:13px;margin-top:3px}
.finding .lbl{color:#64748b;font-weight:600}
ol.actions{margin:6px 0 0 18px;padding:0}ol.actions li{margin:3px 0;font-size:13.5px}
pre.raw{background:#0f172a;color:#e2e8f0;border-radius:10px;padding:12px;overflow:auto;font-size:12px;max-height:260px}
footer{margin-top:22px;color:#64748b;font-size:12px;text-align:center;line-height:1.8}
.err{background:#fef2f2;border:1px solid #fecaca;color:#991b1b;border-radius:10px;padding:10px 14px;font-size:13px;margin:8px 0}
@media(max-width:640px){.wrap{padding:14px 10px 40px}section{padding:16px}h1{font-size:24px}}
"""


def _e(x):
    return html.escape("" if x is None else str(x))


def _pill(text, cls=None):
    cls = cls or str(text)
    return '<span class="pill p-%s">%s</span>' % (_e(cls), _e(text))


def _verdict_label(v):
    return {"PASS": "PASS · 通过", "PASS_WITH_WARNINGS": "PASS · 带警告通过", "FAIL": "FAIL · 存在阻断项"}.get(v, v)


def _fmt_tokens(u):
    if not u:
        return "—"
    return "%s → %s（共 %s）" % (u.get("prompt_tokens", "—"), u.get("completion_tokens", "—"),
                               u.get("total_tokens", "—"))


def render_report_html(evidence, bundle, svg, title="BoardLens 评审报告"):
    """生成自包含 HTML 报告字符串。"""
    ev = evidence
    s = ev["summary"]
    st = ev["stats"]
    proc = ev["process"]
    drc = ev["drc"]
    cons = (bundle or {}).get("consensus") or {}
    results = (bundle or {}).get("results") or []
    errors = (bundle or {}).get("errors") or []

    cards = [
        ("元件", st["comps"], ""), ("焊盘", st["pads"], ""), ("走线", st["lines"], ""),
        ("过孔", st["vias"], ""), ("网络", "%d / %d" % (st["non_gnd_nets"], st["nets"]), "非 GND / 全部"),
        ("铺铜", st["pours"], "块"), ("丝印", st["silkscreen_strings"], "条"),
        ("彩印对象", st["art_objects"], "个"), ("最小线宽", "%.3f" % proc["min_width_mm"], "mm"),
        ("过孔外径", "%.3f" % proc["min_via_pad_mm"], "mm"),
    ]
    cards_html = "".join(
        '<div class="card"><div class="k">%s</div><div class="v">%s%s</div></div>' % (
            _e(k), _e(v), (' <span class="u">%s</span>' % _e(u)) if u else "")
        for k, v, u in cards)

    # 检查项
    check_rows = []
    for c in ev["checks"]:
        check_rows.append("<tr><td>%s</td><td><b>%s</b></td><td>%s</td></tr>" % (
            _pill(c["status"], {"pass": "pass", "warn": "warn", "fail": "fail"}.get(c["status"], c["status"])),
            _e(c["title"]), _e(c["detail"])))
    checks_html = "\n".join(check_rows)

    # 问题清单
    if ev["issues"]:
        issue_rows = "\n".join(
            "<tr><td>%s</td><td>%s</td><td><b>%s</b> <span class='muted mono'>%s</span>"
            "<div class='muted'>%s</div></td><td>%s</td></tr>" % (
                _pill(i["severity"], i["severity"]), _e(CATEGORY_LABELS.get(i["category"], i["category"])),
                _e(i["title"]), _e(i.get("id", "")), _e(i["detail"]), _e(i["suggestion"]))
            for i in ev["issues"])
        issues_html = ("<table><thead><tr><th>级别</th><th>类别</th><th>问题</th><th>建议</th></tr></thead>"
                       "<tbody>%s</tbody></table>" % issue_rows)
    else:
        issues_html = '<p class="muted">本地审计未发现问题。</p>'

    # 共识
    cons_cat_rows = []
    for c in cons.get("categories", []):
        mark = _pill("一致关注" if c.get("agreed") else ("单模型命中" if cons.get("models", 0) > 1 else "命中"), "pass" if c.get("agreed") else "info")
        cons_cat_rows.append("<tr><td><b>%s</b> <span class='muted'>%s</span></td><td>%s</td><td>%s</td><td>%s</td></tr>" % (
            _e(c["label"]), _e(c["category"]), mark, _e(", ".join(c["providers"]) or "—"),
            _pill(c["max_severity"], c["max_severity"])))
    cons_cats_html = ("<table><thead><tr><th>类别</th><th>一致性</th><th>提出模型</th><th>最高级别</th></tr></thead>"
                      "<tbody>%s</tbody></table>" % "\n".join(cons_cat_rows)) if cons_cat_rows else ""
    cons_actions_html = ""
    if cons.get("consensus_actions"):
        cons_actions_html = "<h3>共识下一步</h3><ol class='actions'>" + "".join(
            "<li>%s <span class='muted'>（%s）</span></li>" % (
                _e(a["text"]), _e("、".join(a["providers"])) + (" ×%d" % a["count"] if a["count"] > 1 else ""))
            for a in cons["consensus_actions"][:8]) + "</ol>"
    ratio = cons.get("agreement_ratio")
    ratio_txt = "—" if ratio is None else ("%d%%" % int(round(ratio * 100)))
    consensus_html = """
<div class="consensus">
  <div class="big">%s</div>
  <div class="muted">模型数 %s ｜ 风险等级 %s ｜ 类别一致率 %s ｜ 评审模式 %s</div>
</div>
%s
%s
""" % (_e(cons.get("summary", "（无模型评审结果）")), _e(cons.get("models", 0)),
       _pill(cons.get("risk_level", "unknown"), cons.get("risk_level", "unknown")), _e(ratio_txt),
       _e((bundle or {}).get("mode", "—")), cons_cats_html, cons_actions_html)

    # 各模型结果
    model_html = []
    for r in results:
        if not r.get("ok"):
            continue
        findings = []
        for f in r.get("findings", []):
            findings.append("""<div class="finding %s">
  <div class="t">%s <span class="pill p-%s">%s</span> <span class="muted">%s</span></div>
  <div class="e"><span class="lbl">证据：</span>%s</div>
  <div class="s"><span class="lbl">建议：</span>%s</div>
</div>""" % (_e(f["severity"]), _e(f["title"]), _e(f["severity"]), _e(f["severity"]),
             _e(CATEGORY_LABELS.get(f["category"], f["category"])), _e(f["evidence"]), _e(f["suggestion"])))
        acts = ""
        if r.get("next_actions"):
            acts = "<h3>下一步</h3><ol class='actions'>" + "".join(
                "<li>%s</li>" % _e(a) for a in r["next_actions"]) + "</ol>"
        raw = ""
        if r.get("parse_error") and r.get("raw_text"):
            raw = "<details><summary class='muted'>查看模型原始回复</summary><pre class='raw'>%s</pre></details>" % _e(r["raw_text"])
        model_html.append("""<div class="model">
  <div class="head">
    <div><span class="name">%s</span> <span class="muted">%s ｜ %s</span></div>
    <div class="meta">风险 %s ｜ 用时 %s ms ｜ tokens %s</div>
  </div>
  <p style="margin:10px 0 4px"><b>结论：</b>%s</p>
  %s %s %s
</div>""" % (_e(r.get("label", r["provider"])), _e(r["provider"]), _e(r.get("model", "")),
             _pill(r.get("risk_level", "unknown"), r.get("risk_level", "unknown")),
             _e(r.get("latency_ms", 0)), _e(_fmt_tokens(r.get("usage"))), _e(r.get("summary", "")),
             "".join(findings), acts, raw))

    # 错误
    err_html = ""
    if errors:
        err_html = "<h3>调用失败 / 跳过的模型</h3>" + "".join(
            "<div class='err'><b>%s</b>（%s）：%s</div>" % (
                _e(e.get("provider")), _e(e.get("model", "")), _e(e.get("message", ""))) for e in errors)

    # 对比表
    comp_rows = []
    for c in cons.get("comparison", []):
        comp_rows.append("<tr><td><b>%s</b></td><td class='mono'>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (
            _e(c["provider"]), _e(c["model"]), _pill(c["risk_level"], c["risk_level"]),
            _e(c["findings"]), _e(c["latency_ms"]), _e(c["total_tokens"] if c["total_tokens"] is not None else "—"),
            "是" if c["parse_error"] else "否"))
    comp_html = ""
    if comp_rows:
        comp_html = ("<h3>模型对比</h3><table><thead><tr><th>Provider</th><th>模型</th><th>风险</th>"
                     "<th>Findings</th><th>耗时 ms</th><th>总 tokens</th><th>解析失败</th></tr></thead><tbody>%s</tbody></table>"
                     % "\n".join(comp_rows))

    mode_label = {"offline": "离线规则评审（未调用模型）", "offline(auto)": "未配置模型 → 自动降级为离线规则评审",
                  "single": "单模型评审", "multi": "多模型评审"}.get((bundle or {}).get("mode"), (bundle or {}).get("mode", "—"))

    return """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>%(title)s</title><style>%(css)s</style></head>
<body><div class="wrap">
<header class="hero">
  <div class="brand">BoardLens · 板鉴 ｜ AI PCB Design Review</div>
  <h1>%(title)s</h1>
  <div class="sub">数据源 %(src)s ｜ 生成时间 %(gen)s ｜ 评审模式：%(mode)s</div>
  <div class="hero-grid">
    <div><span class="verdict v-%(verdict)s">%(verdict_label)s</span>
      <span class="sub" style="margin-left:10px">error %(errs)d ｜ warning %(warns)d ｜ info %(infos)d</span></div>
    <div class="score">%(score)d<small> / 100</small></div>
  </div>
</header>

<div class="cards">%(cards)s</div>

<section><h2><span class="no">1</span>版图（dump 渲染）</h2>
  <div class="board">%(svg)s</div>
  <p class="muted">由上至下：底层走线（蓝绿）/ 顶层走线（橙红）/ 焊盘 / 过孔；仅作直观展示，不作为制造依据。板框 %(bw)s × %(bh)s mm（%(bsrc)s）。</p>
</section>

<section><h2><span class="no">2</span>本地审计检查项（确定性，零网络）</h2>
  <table><thead><tr><th style="width:74px">状态</th><th style="width:190px">检查项</th><th>结果</th></tr></thead>
  <tbody>%(checks)s</tbody></table>
</section>

<section><h2><span class="no">3</span>问题清单</h2>%(issues)s</section>

<section><h2><span class="no">4</span>模型评审与多模型共识</h2>
  %(consensus)s
  %(models)s
  %(errors)s
  %(comp)s
</section>

<footer>
  BoardLens v%(ver)s ｜ 数据源 sha256 %(sha)s<br>
  本地审计为确定性规则；模型输出仅作辅助参考，最终以人工复核与实物验证为准。模型不替代嘉立创 EDA 官方 DRC / DFM 工具。
</footer>
</div></body></html>""" % {
        "title": _e(title), "css": CSS, "src": _e(ev.get("source", {}).get("name", "?")),
        "gen": _e(ev.get("generated_at", "")), "mode": _e(mode_label),
        "verdict": _e(s["verdict"]), "verdict_label": _e(_verdict_label(s["verdict"])),
        "errs": s["errors"], "warns": s["warnings"], "infos": s["infos"], "score": s["score"],
        "cards": cards_html, "svg": svg, "bw": _e(ev["board"].get("width_mm")),
        "bh": _e(ev["board"].get("height_mm")), "bsrc": _e(ev["board"].get("source", "")),
        "checks": checks_html, "issues": issues_html, "consensus": consensus_html,
        "models": "\n".join(model_html), "errors": err_html, "comp": comp_html,
        "ver": _e(__version__), "sha": _e((ev.get("source") or {}).get("sha256", "")[:16]),
    }


def render_report_markdown(evidence, bundle):
    """生成 Markdown 版评审摘要（便于贴到 Issue / PR / 群聊）。"""
    ev = evidence
    s = ev["summary"]
    st = ev["stats"]
    proc = ev["process"]
    cons = (bundle or {}).get("consensus") or {}
    lines = []
    lines.append("# %s · BoardLens 评审报告（%s）" % (
        ev.get("source", {}).get("name", "board"), ev.get("generated_at", "")))
    lines.append("")
    lines.append("- 本地判定：**%s**，评分 **%d/100**（error %d / warning %d / info %d）" % (
        _verdict_label(s["verdict"]), s["score"], s["errors"], s["warnings"], s["infos"]))
    lines.append("- 规模：元件 %d / 焊盘 %d / 走线 %d / 过孔 %d / 网络 %d（非 GND %d）/ 铺铜 %d" % (
        st["comps"], st["pads"], st["lines"], st["vias"], st["nets"], st["non_gnd_nets"], st["pours"]))
    lines.append("- 连通性：非 GND OPEN %d 个；DRC total=%d（阻断 %d / Netlist %d）；最小线宽 %.3f mm；过孔 %s" % (
        ev["connectivity"]["open_count"], ev["drc"]["total"], ev["drc"]["blocking"],
        ev["drc"]["netlist_errors"], proc["min_width_mm"] or 0, ", ".join(proc["via_counts_mm"])))
    lines.append("")
    lines.append("## 本地检查项")
    mark = {"pass": "✅", "warn": "⚠️", "fail": "❌"}
    for c in ev["checks"]:
        lines.append("- %s **%s**：%s" % (mark.get(c["status"], c["status"]), c["title"], c["detail"]))
    lines.append("")
    lines.append("## 问题清单")
    if not ev["issues"]:
        lines.append("- 无")
    for i in ev["issues"]:
        lines.append("- `%s` [%s] **%s** — %s 建议：%s" % (
            i["severity"], CATEGORY_LABELS.get(i["category"], i["category"]), i["title"],
            i["detail"], i["suggestion"]))
    lines.append("")
    lines.append("## 模型评审（模式：%s）" % (bundle or {}).get("mode", "—"))
    lines.append("")
    lines.append("> %s" % cons.get("summary", "（无结果）"))
    lines.append("")
    for r in (bundle or {}).get("results", []):
        if not r.get("ok"):
            continue
        lines.append("### %s（%s / %s）" % (r.get("label", r["provider"]), r["provider"], r.get("model", "")))
        lines.append("")
        lines.append("- 风险：**%s**；耗时 %s ms；findings %d 条" % (
            r.get("risk_level", "unknown"), r.get("latency_ms", 0), len(r.get("findings", []))))
        lines.append("- 结论：%s" % r.get("summary", ""))
        for f in r.get("findings", []):
            lines.append("  - [%s][%s] **%s** — 证据：%s；建议：%s" % (
                f["severity"], CATEGORY_LABELS.get(f["category"], f["category"]), f["title"],
                f["evidence"], f["suggestion"]))
        for a in r.get("next_actions", []):
            lines.append("  - 下一步：%s" % a)
        if r.get("parse_error") and r.get("raw_text"):
            lines.append("- ⚠️ 模型回复未解析为 JSON，原文已保留在 JSON 输出中。")
        lines.append("")
    if cons.get("consensus_actions"):
        lines.append("### 共识下一步")
        for a in cons["consensus_actions"]:
            lines.append("- %s（%s）" % (a["text"], "、".join(a["providers"])))
        lines.append("")
    for e in (bundle or {}).get("errors", []):
        lines.append("- ❌ **%s**（%s）：%s" % (e.get("provider"), e.get("model", ""), e.get("message", "")))
    return "\n".join(lines).rstrip() + "\n"


def render_bundle_json(evidence, bundle, indent=2):
    """把证据 + 评审结果序列化为完整 JSON（不含任何 API Key）。"""
    return json.dumps({"evidence": evidence, "review": bundle}, ensure_ascii=False, indent=indent)

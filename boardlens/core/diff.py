# -*- coding: utf-8 -*-
"""改板差异对比：对比两份嘉立创 EDA PCB dump，给出可核验的差异与回归判断。

只比较审计证据中的确定性字段（不含时间戳、文件路径等易变信息），
输出可直接 JSON 序列化的 dict；另提供 Markdown 报告渲染。

用法（库）：
    from boardlens.core.diff import diff_files
    d = diff_files("old.json", "new.json")

判定（verdict）：
    REGRESSED  出现新增的 error / warning 级问题（回归）
    IMPROVED   解决了 error / warning 级问题且没有新增
    MIXED      既有新增也有解决
    CHANGED    没有 error/warning 级变化，但存在中性差异（如多了 info 提示、元件换值）
    UNCHANGED  两份 dump 的审计结论完全一致
"""
from .audit import audit, load_dump

VERDICT_LABELS = {
    "REGRESSED": "出现回归",
    "IMPROVED": "有改进",
    "MIXED": "有增有减",
    "CHANGED": "有中性变化",
    "UNCHANGED": "无变化",
}
# 旧版审计判定 -> 文本（避免与 diff 的 verdict 混淆）
AUDIT_VERDICT_RANK = {"PASS": 0, "PASS_WITH_WARNINGS": 1, "FAIL": 2}
ACTIONABLE = ("error", "warning")

STAT_KEYS = (
    "comps", "pads", "lines", "vias", "nets", "non_gnd_nets", "pours",
    "silkscreen_strings", "art_objects", "empty_net_pads", "through_hole_pads",
    "gnd_vias",
)
STAT_LABELS = {
    "comps": "元件", "pads": "焊盘", "lines": "走线", "vias": "过孔", "nets": "网络",
    "non_gnd_nets": "非 GND 网络", "pours": "铺铜", "silkscreen_strings": "丝印字符串",
    "art_objects": "彩印对象", "empty_net_pads": "空网络焊盘", "through_hole_pads": "通孔焊盘",
    "gnd_vias": "GND 过孔",
}
PROCESS_KEYS = (
    ("min_width_mm", "最小走线宽度", "mm"),
    ("min_via_drill_mm", "最小过孔钻孔", "mm"),
    ("min_via_pad_mm", "最小过孔焊盘外径", "mm"),
    ("min_annular_ring_mm", "最小过孔单边焊环", "mm"),
    ("pad_min_feature_mm", "元件焊盘最小外形", "mm"),
    ("tht_min_drill_mm", "通孔焊盘最小钻孔", "mm"),
)


def _attr_map(attrs):
    out = {}
    for a in attrs or []:
        parent, key = a.get("parent"), a.get("key")
        if parent and key and a.get("text") not in (None, ""):
            out.setdefault(parent, {})[key] = a.get("text")
    return out


def _comp_map(d):
    """位号 -> 元件信息；value 优先取 comp.value，否则取 attrs 里的 Name（如 U2 的型号）。"""
    d = d or {}
    attrs = _attr_map(d.get("attrs"))
    out = {}
    for c in d.get("comps") or []:
        key = c.get("d") or c.get("id") or ""
        if not key:
            continue
        at = attrs.get(c.get("id"), {})
        out[key] = {
            "designator": key,
            "value": c.get("value") or at.get("Name") or "",
            "device": at.get("Device") or "",
            "footprint": at.get("Footprint") or "",
            "layer": c.get("layer"),
        }
    return out


def _component_changes(old_d, new_d):
    old_comps = _comp_map(old_d)
    new_comps = _comp_map(new_d)
    added = [new_comps[k] for k in sorted(set(new_comps) - set(old_comps))]
    removed = [old_comps[k] for k in sorted(set(old_comps) - set(new_comps))]
    changed = []
    for k in sorted(set(old_comps) & set(new_comps)):
        a, b = old_comps[k], new_comps[k]
        for field in ("value", "device", "footprint", "layer"):
            if a.get(field) != b.get(field):
                changed.append({"designator": k, "field": field, "old": a.get(field), "new": b.get(field)})
    return {"added": added, "removed": removed, "changed": changed}


def _net_changes(old_ev, new_ev):
    old_nets = old_ev["connectivity"]["nets"]
    new_nets = new_ev["connectivity"]["nets"]
    added = sorted(set(new_nets) - set(old_nets))
    removed = sorted(set(old_nets) - set(new_nets))
    newly_open, fixed, still_open, island_changed = [], [], [], []
    for n in sorted(new_nets):
        if n == "GND":
            continue  # GND 依赖铺铜，不参与单连通断言
        now_open = new_nets[n]["islands"] != 1
        was_open = (n in old_nets) and old_nets[n]["islands"] != 1
        if n in old_nets and old_nets[n]["islands"] != new_nets[n]["islands"]:
            island_changed.append({"net": n, "old": old_nets[n]["islands"], "new": new_nets[n]["islands"]})
        if now_open and not was_open:
            newly_open.append(n)
        elif was_open and not now_open:
            fixed.append(n)
        elif now_open and was_open:
            still_open.append(n)
    return {
        "added": added, "removed": removed, "newly_open": newly_open, "fixed": fixed,
        "still_open": still_open, "island_changed": island_changed,
    }


def _drc_changes(old_ev, new_ev):
    od, nd = old_ev["drc"], new_ev["drc"]
    groups_changed = {}
    for k in sorted(set(od["groups"]) | set(nd["groups"])):
        a, b = nd["groups"].get(k, 0), od["groups"].get(k, 0)
        if a != b:
            groups_changed[k] = {"old": b, "new": a}
    return {
        "total": {"old": od["total"], "new": nd["total"]},
        "blocking": {"old": od["blocking"], "new": nd["blocking"]},
        "netlist_errors": {"old": od["netlist_errors"], "new": nd["netlist_errors"]},
        "groups_changed": groups_changed,
        "consistent": {"old": od["consistent"], "new": nd["consistent"]},
    }


def _process_changes(old_ev, new_ev):
    po, pn = old_ev["process"], new_ev["process"]
    values = {}
    for key, label, unit in PROCESS_KEYS:
        if po.get(key) != pn.get(key):
            values[key] = {"label": label, "unit": unit, "old": po.get(key), "new": pn.get(key)}
    old_checks = {c["id"]: c for c in po["checks"]}
    check_changes = []
    for c in pn["checks"]:
        prev = old_checks.get(c["id"])
        if prev is not None and prev["ok"] != c["ok"]:
            check_changes.append({"id": c["id"], "label": c["label"],
                                  "old_ok": prev["ok"], "new_ok": c["ok"]})
    return {"values": values, "check_changes": check_changes}


def _issue_changes(old_ev, new_ev):
    old_issues = {i.get("id", ""): i for i in old_ev["issues"]}
    new_issues = {i.get("id", ""): i for i in new_ev["issues"]}
    added = [dict(i) for i in new_ev["issues"] if i.get("id", "") not in old_issues]
    resolved = [dict(i) for i in old_ev["issues"] if i.get("id", "") not in new_issues]
    changed = []
    for i in new_ev["issues"]:
        key = i.get("id", "")
        prev = old_issues.get(key)
        if prev is not None and (prev.get("title") != i.get("title") or prev.get("severity") != i.get("severity")):
            changed.append({"id": key, "old_title": prev.get("title"), "new_title": i.get("title"),
                            "old_severity": prev.get("severity"), "new_severity": i.get("severity")})
    return {"added": added, "resolved": resolved, "changed": changed}


def diff_evidence(old_ev, new_ev, old_d=None, new_d=None):
    """对比两份 audit() 证据包（可选传入原始 dump 以比较元件值）。"""
    old_s, new_s = old_ev["summary"], new_ev["summary"]
    old_st, new_st = old_ev["stats"], new_ev["stats"]
    stats_delta = {}
    for k in STAT_KEYS:
        a, b = old_st.get(k), new_st.get(k)
        if isinstance(a, int) and isinstance(b, int) and a != b:
            stats_delta[k] = {"old": a, "new": b, "delta": b - a}

    comps = _component_changes(old_d, new_d)
    nets = _net_changes(old_ev, new_ev)
    drc = _drc_changes(old_ev, new_ev)
    process = _process_changes(old_ev, new_ev)
    issues = _issue_changes(old_ev, new_ev)

    regressions = [i["id"] for i in issues["added"] if i.get("severity") in ACTIONABLE]
    improvements = [i["id"] for i in issues["resolved"] if i.get("severity") in ACTIONABLE]
    score = {"old": old_s["score"], "new": new_s["score"], "delta": new_s["score"] - old_s["score"]}
    audit_verdict = {"old": old_s["verdict"], "new": new_s["verdict"]}

    material_change = bool(
        stats_delta or comps["added"] or comps["removed"] or comps["changed"]
        or nets["added"] or nets["removed"] or nets["newly_open"] or nets["fixed"]
        or nets["island_changed"] or drc["groups_changed"] or process["values"]
        or process["check_changes"] or issues["added"] or issues["resolved"] or issues["changed"]
        or audit_verdict["old"] != audit_verdict["new"]
    )
    if regressions and improvements:
        verdict = "MIXED"
    elif regressions:
        verdict = "REGRESSED"
    elif improvements:
        verdict = "IMPROVED"
    elif material_change:
        verdict = "CHANGED"
    else:
        verdict = "UNCHANGED"

    if verdict == "REGRESSED":
        summary = "出现 %d 项新增 error/warning 问题（%s）；评分 %d → %d。" % (
            len(regressions), "、".join(regressions), score["old"], score["new"])
    elif verdict == "IMPROVED":
        summary = "解决 %d 项 error/warning 问题（%s）；评分 %d → %d。" % (
            len(improvements), "、".join(improvements), score["old"], score["new"])
    elif verdict == "MIXED":
        summary = "新增 %d 项、解决 %d 项 error/warning 问题；评分 %d → %d。" % (
            len(regressions), len(improvements), score["old"], score["new"])
    elif verdict == "CHANGED":
        summary = "无 error/warning 级新增或解决（中性变化）；评分 %d → %d。" % (score["old"], score["new"])
    else:
        summary = "两份 dump 的审计结论完全一致，无差异。"

    return {
        "tool": "BoardLens",
        "verdict": verdict,
        "verdict_label": VERDICT_LABELS[verdict],
        "summary": summary,
        "old": {"name": (old_ev.get("source") or {}).get("name", "old"),
                "sha256": (old_ev.get("source") or {}).get("sha256", "")},
        "new": {"name": (new_ev.get("source") or {}).get("name", "new"),
                "sha256": (new_ev.get("source") or {}).get("sha256", "")},
        "audit_verdict": audit_verdict,
        "score": score,
        "stats": {"old": {k: old_st.get(k) for k in STAT_KEYS},
                  "new": {k: new_st.get(k) for k in STAT_KEYS},
                  "delta": stats_delta},
        "components": comps,
        "nets": nets,
        "drc": drc,
        "process": process,
        "issues": issues,
        "regressions": regressions,
        "improvements": improvements,
    }


def diff_dumps(old_d, new_d, old_meta=None, new_meta=None):
    """对两份已加载的 dump dict 做差异对比。"""
    old_meta = old_meta or {"name": "old.json"}
    new_meta = new_meta or {"name": "new.json"}
    old_ev = audit(old_d, old_meta.get("name", "old.json"), old_meta)
    new_ev = audit(new_d, new_meta.get("name", "new.json"), new_meta)
    return diff_evidence(old_ev, new_ev, old_d, new_d)


def diff_files(old_path, new_path):
    """读取两个 dump 文件并做差异对比。"""
    old_d, old_meta = load_dump(old_path)
    new_d, new_meta = load_dump(new_path)
    diff = diff_dumps(old_d, new_d, old_meta, new_meta)
    diff["old"]["sha256"] = old_meta.get("sha256", "")
    diff["new"]["sha256"] = new_meta.get("sha256", "")
    return diff


def _fmt_change(d):
    if not d or d.get("old") == d.get("new"):
        return ""
    old, new = d.get("old"), d.get("new")
    if isinstance(old, (int, float)) and isinstance(new, (int, float)):
        delta = new - old
        return "%s → %s（%+g）" % (old, new, delta)
    return "%s → %s" % (old, new)


def render_diff_markdown(diff):
    """把 diff_evidence() 的结果渲染成 Markdown 差异报告。"""
    d = diff
    lines = ["# BoardLens 改板差异：%s → %s" % (d["old"]["name"], d["new"]["name"]), ""]
    lines.append("- 结论：**%s**（%s）" % (d["verdict"], d["verdict_label"]))
    lines.append("- 摘要：%s" % d["summary"])
    lines.append("- 评分：%d → %d（%+d）；审计判定：%s → %s" % (
        d["score"]["old"], d["score"]["new"], d["score"]["delta"],
        d["audit_verdict"]["old"], d["audit_verdict"]["new"]))
    lines.append("- 旧版 sha256：`%s`；新版 sha256：`%s`" % (
        (d["old"].get("sha256") or "—")[:16], (d["new"].get("sha256") or "—")[:16]))
    lines.append("")

    lines.append("## 规模变化")
    lines.append("")
    lines.append("| 项目 | 旧版 | 新版 | 变化 |")
    lines.append("|---|---:|---:|---:|")
    for k in STAT_KEYS:
        a = d["stats"]["old"].get(k, 0)
        b = d["stats"]["new"].get(k, 0)
        if a != b:
            lines.append("| %s | %d | %d | %+d |" % (STAT_LABELS.get(k, k), a, b, b - a))
    if not d["stats"]["delta"]:
        lines.append("| （无变化） | — | — | — |")
    lines.append("")

    lines.append("## 元件变化")
    lines.append("")
    comps = d["components"]
    if not (comps["added"] or comps["removed"] or comps["changed"]):
        lines.append("- 无")
    for c in comps["added"]:
        lines.append("- 新增位号 `%s`（value: %s；device: %s）" % (
            c["designator"], c.get("value") or "—", c.get("device") or "—"))
    for c in comps["removed"]:
        lines.append("- 删除位号 `%s`（value: %s；device: %s）" % (
            c["designator"], c.get("value") or "—", c.get("device") or "—"))
    for c in comps["changed"]:
        lines.append("- 修改位号 `%s`：%s %s → %s" % (
            c["designator"], c["field"], c.get("old") or "（空）", c.get("new") or "（空）"))
    lines.append("")

    lines.append("## 网络连通性变化")
    lines.append("")
    nets = d["nets"]
    net_lines = []
    if nets["newly_open"]:
        net_lines.append("- 新增 OPEN：%s" % "、".join(nets["newly_open"]))
    if nets["fixed"]:
        net_lines.append("- 已修复 OPEN：%s" % "、".join(nets["fixed"]))
    if nets["still_open"]:
        net_lines.append("- 仍为 OPEN：%s" % "、".join(nets["still_open"]))
    if nets["added"]:
        net_lines.append("- 新增网络：%s" % "、".join(nets["added"]))
    if nets["removed"]:
        net_lines.append("- 删除网络：%s" % "、".join(nets["removed"]))
    for c in nets["island_changed"]:
        if c["net"] not in nets["newly_open"] and c["net"] not in nets["fixed"]:
            net_lines.append("- `%s` 连通岛数 %d → %d" % (c["net"], c["old"], c["new"]))
    lines.extend(net_lines or ["- 无变化"])
    lines.append("")

    lines.append("## DRC 变化")
    lines.append("")
    drc = d["drc"]
    if drc["total"]["old"] != drc["total"]["new"] or drc["groups_changed"]:
        lines.append("| DRC 分组 | 旧版 | 新版 |")
        lines.append("|---|---:|---:|")
        for k, v in drc["groups_changed"].items():
            lines.append("| %s | %d | %d |" % (k, v["old"], v["new"]))
        lines.append("")
        lines.append("- 合计：%d → %d；阻断项：%d → %d；Netlist Error：%d → %d" % (
            drc["total"]["old"], drc["total"]["new"], drc["blocking"]["old"], drc["blocking"]["new"],
            drc["netlist_errors"]["old"], drc["netlist_errors"]["new"]))
        if not (drc["consistent"]["old"] and drc["consistent"]["new"]):
            lines.append("- ⚠ DRC 分组之和与 drcTotal 不一致，请检查 dump 是否完整")
    else:
        lines.append("- 无变化（合计 %d）" % drc["total"]["new"])
    lines.append("")

    lines.append("## 工艺指标变化")
    lines.append("")
    proc = d["process"]
    if not (proc["values"] or proc["check_changes"]):
        lines.append("- 无变化")
    for key, v in proc["values"].items():
        a, b = v["old"], v["new"]
        if isinstance(a, (int, float)) and isinstance(b, (int, float)):
            trend = "变差" if (key.startswith("min_") and b < a) else ("变好" if key.startswith("min_") and b > a else "变化")
            lines.append("- %s：%.4f → %.4f mm（%s）" % (v["label"], a, b, trend))
        else:
            lines.append("- %s：%s → %s" % (v["label"], a, b))
    for c in proc["check_changes"]:
        lines.append("- 检查项 `%s`：%s → %s" % (
            c["label"], "通过" if c["old_ok"] else "不通过", "通过" if c["new_ok"] else "不通过"))
    lines.append("")

    lines.append("## 问题清单变化")
    lines.append("")
    issues = d["issues"]
    if issues["added"]:
        lines.append("### 新增问题（%d）" % len(issues["added"]))
        lines.append("")
        for i in issues["added"]:
            lines.append("- `[%s/%s]` **%s**（%s）" % (i.get("severity"), i.get("category"), i.get("title"), i.get("id", "")))
    if issues["resolved"]:
        lines.append("### 已解决问题（%d）" % len(issues["resolved"]))
        lines.append("")
        for i in issues["resolved"]:
            lines.append("- `[%s/%s]` ~~%s~~（%s）" % (i.get("severity"), i.get("category"), i.get("title"), i.get("id", "")))
    for c in issues["changed"]:
        lines.append("- 变化 `%s`：%s → %s" % (c["id"], c["old_title"], c["new_title"]))
    if not (issues["added"] or issues["resolved"] or issues["changed"]):
        lines.append("- 无变化")
    lines.append("")
    if d["regressions"] or d["improvements"]:
        lines.append("## 回归判断")
        lines.append("")
        if d["regressions"]:
            lines.append("- 回归（新增 error/warning）：%s" % "、".join("`%s`" % x for x in d["regressions"]))
        if d["improvements"]:
            lines.append("- 改进（解决 error/warning）：%s" % "、".join("`%s`" % x for x in d["improvements"]))
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"

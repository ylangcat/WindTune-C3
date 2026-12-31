# -*- coding: utf-8 -*-
"""本地确定性审计引擎：把一份嘉立创 EDA 专业版 PCB dump 变成结构化证据包。

输入：dump JSON（顶层为 {"ok":true,"value":{...}}，或直接是 value 字典）。
输出：可直接 JSON 序列化的 dict，包含统计、连通性、DRC、工艺检查、结论与问题清单。
所有结论只依赖 dump 内数据，不调用任何模型、不访问网络。
"""
import hashlib
import json
import math
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from .geometry import MIL, connectivity

# 嘉立创 2 层板常规工艺能力（mm）
PROCESS_RULES = {
    "min_trace_width_mm": 0.127,   # 5 mil
    "min_via_drill_mm": 0.300,     # 0.30 mm
    "min_via_pad_mm": 0.500,       # 0.50 mm 外径
    "min_annular_ring_mm": 0.100,  # 单边焊环 (外径 - 钻孔) / 2
}

# DRC 分组中属于"制板阻断项"的类别；Netlist Error 单独按警告处理
BLOCKING_DRC = (
    "Clearance Error",
    "Clearance Error in the same footprint",
    "Physical Error",
    "Connection Error",
    "Creepage Error",
    "Differential Pair Error",
    "Panel Interference",
)

SINGLE_PAD_OK_NET_HINT = "单焊盘网络（如喇叭端子）通常是有意为之，仅作提示"


def load_dump(path):
    """读取 dump 文件；兼容顶层带 value 或直接是 value 的两种格式。"""
    p = Path(path)
    raw = json.loads(p.read_text(encoding="utf-8"))
    if isinstance(raw, dict) and isinstance(raw.get("value"), dict):
        d = raw["value"]
        wrapper = {k: v for k, v in raw.items() if k != "value"}
    elif isinstance(raw, dict) and "pads" in raw:
        d, wrapper = raw, {}
    else:
        raise ValueError("不是可识别的嘉立创 EDA PCB dump：%s" % p)
    meta = {
        "path": str(p),
        "name": p.name,
        "bytes": p.stat().st_size,
        "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
        "wrapper": wrapper,
    }
    return d, meta


def _mm(mil):
    return None if mil is None else round(float(mil) * MIL, 4)


def _pad_dims_mm(p):
    pd = p["pad"]
    sh = pd[0]
    if sh == "RECT":
        return min(pd[1] * MIL, pd[2] * MIL), max(pd[1] * MIL, pd[2] * MIL)
    if sh == "OVAL":
        return min(pd[1], pd[2] * MIL), max(pd[1], pd[2] * MIL)
    return pd[1], pd[1]


def _pad_drill_mm(p):
    h = p.get("hole")
    if not h:
        return None
    if h[0] == "ROUND":
        return h[1] * MIL
    # SLOT：宽 x 长（mil），取短边
    return min(h[1], h[2]) * MIL


def process_analysis(d):
    """线宽 / 过孔 / 焊盘工艺能力分析。"""
    lines, vias, pads = d["lines"], d["vias"], d["pads"]
    width_counts = Counter(round(l["w"] * MIL, 3) for l in lines)
    via_counts = Counter((round(v["hole"] * MIL, 3), round(v["d"] * MIL, 3)) for v in vias)

    widths = sorted(l["w"] * MIL for l in lines)
    drills = sorted(v["hole"] * MIL for v in vias)
    vpads = sorted(v["d"] * MIL for v in vias)
    rings = sorted((v["d"] - v["hole"]) * MIL / 2.0 for v in vias)

    pad_drills = [x for x in (_pad_drill_mm(p) for p in pads) if x]
    pad_min = min((_pad_dims_mm(p)[0] for p in pads), default=None)

    # 每个网络的最细线宽，便于定位细线
    thinnest_by_net = {}
    for l in lines:
        net = l.get("net") or ""
        w = round(l["w"] * MIL, 3)
        if net and (net not in thinnest_by_net or w < thinnest_by_net[net]):
            thinnest_by_net[net] = w

    rules = PROCESS_RULES
    raw_checks = [
        ("process.trace_width", "最小走线宽度", widths[0] if widths else None,
         rules["min_trace_width_mm"], "mm", "≥ %.3f mm（5 mil）" % rules["min_trace_width_mm"], 0.0005),
        ("process.via_drill", "最小过孔钻孔", drills[0] if drills else None,
         rules["min_via_drill_mm"], "mm", "≥ %.3f mm" % rules["min_via_drill_mm"], 0.001),
        ("process.via_pad", "最小过孔焊盘外径", vpads[0] if vpads else None,
         rules["min_via_pad_mm"], "mm", "≥ %.3f mm" % rules["min_via_pad_mm"], 0.001),
        ("process.annular_ring", "最小过孔单边焊环", rings[0] if rings else None,
         rules["min_annular_ring_mm"], "mm", "≥ %.3f mm" % rules["min_annular_ring_mm"], 0.001),
    ]
    checks = []
    for cid, label, val, limit, unit, rule, tol in raw_checks:
        if val is None:
            checks.append({"id": cid, "label": label, "value": None, "limit": limit,
                           "unit": unit, "rule": rule, "ok": True,
                           "note": "数据中没有此类对象"})
            continue
        ok = val >= limit - tol
        checks.append({"id": cid, "label": label, "value": round(val, 4), "limit": limit,
                       "unit": unit, "rule": rule, "ok": ok})

    return {
        "width_counts_mm": {"%.3f" % k: v for k, v in sorted(width_counts.items())},
        "via_counts_mm": ["%.3f/%.3f×%d" % (h, dia, c) for (h, dia), c in sorted(via_counts.items())],
        "min_width_mm": round(widths[0], 4) if widths else None,
        "max_width_mm": round(widths[-1], 4) if widths else None,
        "min_via_drill_mm": round(drills[0], 4) if drills else None,
        "min_via_pad_mm": round(vpads[0], 4) if vpads else None,
        "min_annular_ring_mm": round(rings[0], 4) if rings else None,
        "pad_min_feature_mm": round(pad_min, 4) if pad_min is not None else None,
        "tht_min_drill_mm": round(min(pad_drills), 4) if pad_drills else None,
        "thinnest_by_net_mm": {k: thinnest_by_net[k] for k in sorted(thinnest_by_net)},
        "checks": checks,
    }


def _extent_mm(d):
    xs, ys = [], []
    for p in d["pads"]:
        xs.append(p["x"]); ys.append(p["y"])
    for l in d["lines"]:
        xs += [l["x1"], l["x2"]]; ys += [l["y1"], l["y2"]]
    for v in d["vias"]:
        xs.append(v["x"]); ys.append(v["y"])
    if not xs:
        return None
    return {
        "min_x_mm": round(min(xs) * MIL, 2), "max_x_mm": round(max(xs) * MIL, 2),
        "min_y_mm": round(min(ys) * MIL, 2), "max_y_mm": round(max(ys) * MIL, 2),
        "width_mm": round((max(xs) - min(xs)) * MIL, 2),
        "height_mm": round((max(ys) - min(ys)) * MIL, 2),
    }


def audit(dump, dump_name="dump.json", dump_meta=None, board_size=None):
    """对 dump 做全量本地审计，返回证据包 dict。

    board_size: 可选 (宽 mm, 高 mm)；缺省取版图元素范围向上取整到 5 mm。
    """
    d = dump["value"] if isinstance(dump, dict) and isinstance(dump.get("value"), dict) else dump
    comps, pads, lines, vias = d["comps"], d["pads"], d["lines"], d["vias"]
    pours_raw = d.get("pours")
    if isinstance(pours_raw, list):
        pours = pours_raw
    else:
        pours = [None] * int(pours_raw or 0)
    strs = d.get("strs") or []
    objs = d.get("objs") or []
    groups = {g["n"]: int(g["c"]) for g in d.get("groups") or []}
    drc_total = int(d.get("drcTotal", 0))

    conn = connectivity(d)
    nets = sorted(conn)
    non_gnd = [n for n in nets if n != "GND"]
    open_nets = sorted(n for n in non_gnd if conn[n]["islands"] != 1)
    gnd = conn.get("GND", {"islands": 0, "pads": 0, "tracks": 0, "vias": 0})

    extent = _extent_mm(d)
    if board_size:
        bw, bh = float(board_size[0]), float(board_size[1])
        board_source = "user"
    elif extent:
        bw = float(math.ceil(extent["width_mm"] / 5.0) * 5)
        bh = float(math.ceil(extent["height_mm"] / 5.0) * 5)
        board_source = "auto(5mm)"
    else:
        bw = bh = None
        board_source = "unknown"

    empty_net_pads = [p for p in pads if not p.get("net")]
    tht_pads = [p for p in pads if p.get("hole")]
    gnd_vias = sum(1 for v in vias if v.get("net") == "GND")
    single_pad_nets = sorted(n for n in non_gnd if conn[n]["pads"] == 1 and conn[n]["tracks"] == 0)
    netlist_errors = groups.get("Netlist Error", 0)
    blocking_items = {k: groups.get(k, 0) for k in BLOCKING_DRC if groups.get(k, 0)}
    blocking = sum(blocking_items.values())
    other_groups = {k: v for k, v in groups.items() if k not in BLOCKING_DRC and k != "Netlist Error" and v}
    proc = process_analysis(d)

    # ---------- 检查项 ----------
    checks = []

    def add(cid, title, status, detail):
        checks.append({"id": cid, "title": title, "status": status, "detail": detail})

    if open_nets:
        add("conn.non_gnd", "非 GND 网络连通性", "fail",
            "%d 个非 GND 网络中 %d 个存在 OPEN：%s" % (len(non_gnd), len(open_nets), ", ".join(open_nets)))
    else:
        add("conn.non_gnd", "非 GND 网络连通性", "pass",
            "%d 个非 GND 网络全部单连通（OPEN = 0）" % len(non_gnd))

    if gnd.get("pads", 0):
        add("conn.gnd", "GND 网络", "pass" if (pours or gnd.get("islands", 0) <= 1) else "warn",
            "GND：%d 焊盘 / %d 走线 / %d 过孔；仅按走线+过孔几何分为 %d 个岛，%s" % (
                gnd["pads"], gnd["tracks"], gnd["vias"], gnd["islands"],
                "由 %d 块铺铜（含缝合孔）连通，不参与单连通断言" % len(pours) if pours else "未见铺铜，请人工确认回流路径"))

    if blocking:
        add("drc.blocking", "DRC 制板阻断项", "fail",
            "Clearance / Physical / Connection 等阻断项共 %d 条：%s" % (
                blocking, ", ".join("%s=%d" % (k, v) for k, v in blocking_items.items())))
    elif other_groups or drc_total - sum(groups.values()) != 0 or (drc_total and netlist_errors != drc_total):
        add("drc.blocking", "DRC 制板阻断项", "fail",
            "DRC 阻断项为 0，但仍有未归类的错误分组或总数不一致（drcTotal=%d, %s）" % (
                drc_total, ", ".join("%s=%d" % (k, v) for k, v in other_groups.items()) or "无分组"))
    else:
        add("drc.blocking", "DRC 制板阻断项", "pass",
            "Clearance / Connection / Physical / Creepage / 差分对 / 拼板 全为 0")

    if netlist_errors:
        add("drc.netlist", "DRC Netlist Error", "warn",
            "Netlist Error %d 条（drcTotal=%d）：通常为原理图与 PCB 未同步（例如器件型号/符号更换后未同步），"
            "属于流程一致性问题，不等同于制板缺陷；请同步原理图/BOM 后复验" % (netlist_errors, drc_total))
    elif drc_total:
        add("drc.netlist", "DRC Netlist Error", "warn",
            "DRC 仍有 %d 条非阻断项，请人工核对" % drc_total)

    for c in proc["checks"]:
        detail = "%s = %.4f mm（要求 %s）" % (c["label"], c["value"], c["rule"]) if c["value"] is not None \
            else "%s：%s" % (c["label"], c.get("note", "无数据"))
        add(c["id"], c["label"], "pass" if c["ok"] else "fail", detail)

    add("dfm.gnd_stitching", "GND 缝合孔 / 铺铜", "pass" if (gnd_vias >= 8 and pours) else "warn",
        "铺铜 %d 块，GND 过孔 %d 个（其中缝合孔按 GND 过孔统计）" % (len(pours), gnd_vias))
    add("dfm.silkscreen", "丝印与彩印对象", "pass",
        "丝印字符串 %d 条（顶层 %d / 底层 %d），彩印对象 %d 个" % (
            len(strs), sum(1 for s in strs if s.get("L") == 3), sum(1 for s in strs if s.get("L") == 4), len(objs)))
    add("dfm.empty_pads", "空网络焊盘", "pass",
        "%d 个焊盘未分配网络（模块座 / 裸焊盘，属设计选择，装配时按网表人工确认）" % len(empty_net_pads))
    if single_pad_nets:
        add("dfm.single_pad_nets", "单焊盘网络", "pass",
            "%d 个：%s（%s）" % (len(single_pad_nets), ", ".join(single_pad_nets), SINGLE_PAD_OK_NET_HINT))

    # ---------- 问题清单（给模型 / 报告用，仅列真实存在的问题）----------
    issues = []
    for n in open_nets:
        r = conn[n]
        issues.append({
            "id": "conn.open.%s" % n, "severity": "error", "category": "connectivity",
            "title": "网络 %s 未连通（%d 个岛）" % (n, r["islands"]),
            "detail": "该网络有 %d 焊盘 / %d 走线 / %d 过孔，几何上分成 %d 个岛。" % (
                r["pads"], r["tracks"], r["vias"], r["islands"]),
            "suggestion": "在布局中补线或调整走线层/过孔，使全部焊盘连成 1 个岛后重新导出 dump 复验。",
        })
    if blocking:
        for k, v in blocking_items.items():
            issues.append({
                "id": "drc.%s" % k, "severity": "error", "category": "drc",
                "title": "%s × %d" % (k, v), "detail": "该类别属于制板阻断项。",
                "suggestion": "在嘉立创 EDA 专业版中定位 DRC 标记并修正后复验。",
            })
    else:
        for k, v in other_groups.items():
            issues.append({
                "id": "drc.other.%s" % k, "severity": "error", "category": "drc",
                "title": "%s × %d（未归类的 DRC 错误）" % (k, v), "detail": "该分组不在已知阻断类别内，按阻断项处理。",
                "suggestion": "在 EDA 中逐条查看并确认是否为制板阻断项。",
            })
    if netlist_errors:
        issues.append({
            "id": "drc.netlist", "severity": "warning", "category": "consistency",
            "title": "Netlist Error × %d（原理图未同步）" % netlist_errors,
            "detail": "drcTotal=%d 全部来自 Netlist Error：通常是原理图/PCB 器件型号未同步（例如 U2 仍为旧型号）。" % drc_total,
            "suggestion": "同步原理图与 BOM 中的器件型号并重新导入；确认无电气差异后再下单。",
        })
    elif drc_total and not blocking and not other_groups:
        # 只有"既非阻断项、也非 Netlist Error"的剩余 DRC 才记为待核对警告；
        # 阻断项与未归类错误已在上方作为 error 列出，不重复报。
        issues.append({
            "id": "drc.other", "severity": "warning", "category": "drc",
            "title": "DRC 尚有 %d 条非阻断项" % drc_total,
            "detail": "未归入阻断类别，需人工核对。", "suggestion": "在 EDA 中逐条确认。",
        })
    for c in proc["checks"]:
        if not c["ok"]:
            issues.append({
                "id": c["id"], "severity": "error", "category": "process",
                "title": "%s低于常规工艺能力：%.4f mm（要求 %s）" % (c["label"], c["value"], c["rule"]),
                "detail": "当前最小值 %.4f mm，工艺下限 %.3f mm。" % (c["value"], c["limit"]),
                "suggestion": "加宽走线 / 放大过孔或焊盘，或在嘉立创下单时选择更高阶工艺并确认可制造。",
            })
    if not (gnd_vias >= 8 and pours):
        issues.append({
            "id": "dfm.gnd_stitching", "severity": "warning", "category": "dfm",
            "title": "GND 缝合孔偏少或未见铺铜（铺铜 %d 块 / GND 过孔 %d 个）" % (len(pours), gnd_vias),
            "detail": "双层板 GND 回流依赖铺铜与缝合孔。",
            "suggestion": "在空余区域增加 GND 缝合孔，并避开射频禁布区与丝印。",
        })
    if single_pad_nets:
        issues.append({
            "id": "dfm.single_pad_nets", "severity": "info", "category": "dfm",
            "title": "单焊盘网络 %d 个：%s" % (len(single_pad_nets), ", ".join(single_pad_nets)),
            "detail": "这些网络只有 1 个焊盘、没有走线；常见于喇叭端子等对外接口，属正常设计。",
            "suggestion": "装配时按网表/丝印确认与端子排的连接关系即可。",
        })
    if empty_net_pads:
        issues.append({
            "id": "dfm.empty_pads", "severity": "info", "category": "dfm",
            "title": "空网络焊盘 %d 个" % len(empty_net_pads),
            "detail": "未分配网络的焊盘（模块座 / 裸焊盘），属设计选择。",
            "suggestion": "手焊或装配时按硬件网表文件逐脚确认连接关系。",
        })

    # ---------- 评分与结论 ----------
    errors = [i for i in issues if i["severity"] == "error"]
    warnings = [i for i in issues if i["severity"] == "warning"]
    score = 100 - 15 * len(open_nets) - 10 * blocking - 10 * sum(1 for c in proc["checks"] if not c["ok"])
    score -= 3 * len(warnings)
    score -= 20 * sum(1 for k, v in other_groups.items())
    score = max(0, min(100, score))
    if errors:
        verdict = "FAIL"
    elif warnings:
        verdict = "PASS_WITH_WARNINGS"
    else:
        verdict = "PASS"

    stats = {
        "comps": len(comps), "pads": len(pads), "lines": len(lines), "vias": len(vias),
        "nets": len(nets), "non_gnd_nets": len(non_gnd), "pours": len(pours),
        "silkscreen_strings": len(strs), "art_objects": len(objs), "attrs": len(d.get("attrs") or []),
        "empty_net_pads": len(empty_net_pads), "through_hole_pads": len(tht_pads),
        "gnd_vias": gnd_vias, "single_pad_nets": single_pad_nets,
        "line_layers": sorted({l["layer"] for l in lines}),
        "comp_layers": sorted({c["layer"] for c in comps}),
    }

    return {
        "tool": "BoardLens",
        "version": "1.0.0",
        "generated_at": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
        "source": dump_meta or {"name": dump_name},
        "board": {"width_mm": bw, "height_mm": bh, "source": board_source, "extent": extent},
        "stats": stats,
        "connectivity": {
            "net_count": len(nets), "non_gnd_count": len(non_gnd),
            "open_nets": open_nets, "open_count": len(open_nets),
            "gnd": {k: gnd[k] for k in ("islands", "pads", "tracks", "vias")},
            "nets": {n: {k: conn[n][k] for k in ("islands", "pads", "tracks", "vias")} for n in nets},
        },
        "drc": {
            "groups": groups, "total": drc_total, "sum": sum(groups.values()),
            "consistent": sum(groups.values()) == drc_total,
            "blocking": blocking, "netlist_errors": netlist_errors,
            "other": other_groups,
        },
        "process": proc,
        "checks": checks,
        "issues": issues,
        "summary": {
            "verdict": verdict, "score": score,
            "errors": len(errors), "warnings": len(warnings),
            "infos": sum(1 for i in issues if i["severity"] == "info"),
        },
    }


def evidence_digest(evidence, include_nets=True):
    """把证据包压成给模型看的紧凑文本（控制 token 消耗）。"""
    st = evidence["stats"]
    s = evidence["summary"]
    c = evidence["connectivity"]
    drc = evidence["drc"]
    proc = evidence["process"]
    lines = [
        "【BoardLens 本地审计证据】",
        "对象: %s | 判定: %s | 评分: %d/100 | error=%d warning=%d info=%d" % (
            evidence.get("source", {}).get("name", "?"), s["verdict"], s["score"],
            s["errors"], s["warnings"], s["infos"]),
        "板子: %s × %s mm (%s) | 层: 走线 %s 元件 %s" % (
            evidence["board"].get("width_mm"), evidence["board"].get("height_mm"),
            evidence["board"].get("source"), st["line_layers"], st["comp_layers"]),
        "规模: 元件 %d / 焊盘 %d / 走线 %d / 过孔 %d / 网络 %d（非 GND %d）/ 铺铜 %d / 丝印 %d / 彩印对象 %d" % (
            st["comps"], st["pads"], st["lines"], st["vias"], st["nets"], st["non_gnd_nets"],
            st["pours"], st["silkscreen_strings"], st["art_objects"]),
        "连通性: 非 GND 网络 %d 个，OPEN %d 个%s；GND 按走线/过孔几何 %d 岛，靠 %d 块铺铜连通" % (
            c["non_gnd_count"], c["open_count"],
            ("（" + ", ".join(c["open_nets"]) + "）") if c["open_nets"] else "",
            c["gnd"].get("islands", 0), st["pours"]),
        "DRC: total=%d, sum=%d, blocking=%d, netlist=%d | 分组: %s" % (
            drc["total"], drc["sum"], drc["blocking"], drc["netlist_errors"],
            ", ".join("%s=%d" % (k, v) for k, v in drc["groups"].items() if v) or "无"),
        "工艺: 最小线宽 %.3f mm；过孔钻孔/外径 %s；最小焊环 %.4f mm；元件焊盘最小 %.3f mm；通孔最小钻孔 %.3f mm" % (
            proc["min_width_mm"] or 0, ", ".join(proc["via_counts_mm"]),
            proc["min_annular_ring_mm"] or 0, proc["pad_min_feature_mm"] or 0, proc["tht_min_drill_mm"] or 0),
        "线宽分布(mm): %s" % ", ".join("%s×%d" % (k, v) for k, v in proc["width_counts_mm"].items()),
        "丝印/彩印: 丝印 %d 条，彩印对象 %d 个" % (st["silkscreen_strings"], st["art_objects"]),
        "GND: 焊盘 %d / 走线 %d / 过孔 %d | 空网络焊盘 %d | 单焊盘网络: %s" % (
            c["gnd"].get("pads", 0), c["gnd"].get("tracks", 0), c["gnd"].get("vias", 0),
            st["empty_net_pads"], ", ".join(st["single_pad_nets"]) or "无"),
    ]
    if include_nets and c["nets"]:
        parts = []
        for n, r in c["nets"].items():
            if r["islands"] > 1 or n in ("VBAT", "VSYS", "+5V", "+3V3", "ANT", "MONO", "PAM_L", "PAM_R", "SDA", "SCL"):
                parts.append("%s(islands=%d,pads=%d,tracks=%d,vias=%d)" % (
                    n, r["islands"], r["pads"], r["tracks"], r["vias"]))
        if parts:
            lines.append("关键网络: " + "; ".join(parts))
    lines.append("问题清单:")
    for i in evidence["issues"]:
        lines.append("- [%s/%s] %s（%s）：%s 建议：%s" % (
            i["severity"], i["category"], i["title"], i.get("id", ""), i["detail"], i["suggestion"]))
    if not evidence["issues"]:
        lines.append("- 无")
    lines.append("本地检查项:")
    for ck in evidence["checks"]:
        lines.append("- [%s] %s：%s" % (ck["status"], ck["title"], ck["detail"]))
    return "\n".join(lines)

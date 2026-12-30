# -*- coding: utf-8 -*-
"""
WindTune C3 · T1 连通性检查
------------------------------------------------------------
数据源: data/dump10.json（嘉立创 EDA 专业版 PCB 工程 dump，2026-12-27 17:49）
判定:   除 GND 外的 26 个网络必须各自"单连通"（同一网络的全部焊盘 / 走线 /
        过孔在几何上连成 1 个岛，即 OPEN = 0）。
        GND 由顶层 + 底层 2 块铺铜与 17 个缝合孔承担，不参与单连通断言。
依赖:   仅 Python 标准库（>= 3.9）。
用法:   python tests/test_connectivity.py [可选: dump10.json 路径]
"""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

# 1 mil = 0.0254 mm；dump 中坐标 / 尺寸单位均为 mil
MIL = 0.0254
# 几何接触容差（mm）：远小于 0.25 mm 最小线宽，仅用于吸收浮点误差
TOL = 0.02


def load_dump(argv):
    if len(argv) > 1:
        p = Path(argv[1])
    else:
        p = Path(__file__).resolve().parent.parent / "data" / "dump10.json"
    raw = json.loads(p.read_text(encoding="utf-8"))
    return raw["value"], p


def pad_geo(p):
    """返回焊盘形状与 (w, h) mm。

    dump 中 pad 字段:
      RECT    : [RECT, w_mil, h_mil, rot]
      OVAL    : [OVAL, w_mm, len_mil]        （宽 mm，长 mil）
      ELLIPSE : [ELLIPSE, dia_mm, dia_mil]   （圆形，直径 mm）
    rot 为 90/270 时交换 w/h。
    """
    pd = p["pad"]
    sh = pd[0]
    rot = (p.get("rot") or 0) % 360
    if sh == "RECT":
        w, h = pd[1] * MIL, pd[2] * MIL
    elif sh == "OVAL":
        w, h = pd[2] * MIL, pd[1]
    else:  # ELLIPSE
        w = h = pd[1]
    if rot in (90, 270):
        w, h = h, w
    return sh, w, h


def dist_pt_pad(x, y, p):
    """点到焊盘形状的最短距离（mm）；点在焊盘内为 0。"""
    sh, w, h = pad_geo(p)
    dx, dy = x - p["x"] * MIL, y - p["y"] * MIL
    if sh == "ELLIPSE":
        return max(0.0, math.hypot(dx, dy) - w / 2.0)
    # RECT / OVAL 采用圆角矩形（胶囊）近似，对连接判定只会略偏保守
    qx = max(abs(dx) - w / 2.0, 0.0)
    qy = max(abs(dy) - h / 2.0, 0.0)
    return math.hypot(qx, qy)


def dist_pt_seg(px, py, l):
    """点到线段的最短距离（mm）。"""
    x1, y1, x2, y2 = l["x1"] * MIL, l["y1"] * MIL, l["x2"] * MIL, l["y2"] * MIL
    dx, dy = x2 - x1, y2 - y1
    l2 = dx * dx + dy * dy
    t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / l2))
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))


def dist_seg_seg(a, b):
    """两线段最短距离（mm），相交时为 0。"""
    ax, ay, bx, by = a["x1"] * MIL, a["y1"] * MIL, a["x2"] * MIL, a["y2"] * MIL
    cx, cy, dx, dy = b["x1"] * MIL, b["y1"] * MIL, b["x2"] * MIL, b["y2"] * MIL

    def cross(ox, oy, px, py, qx, qy):
        return (px - ox) * (qy - oy) - (py - oy) * (qx - ox)

    d1 = cross(cx, cy, dx, dy, ax, ay)
    d2 = cross(cx, cy, dx, dy, bx, by)
    d3 = cross(ax, ay, bx, by, cx, cy)
    d4 = cross(ax, ay, bx, by, dx, dy)
    if ((d1 > 0) != (d2 > 0)) and ((d3 > 0) != (d4 > 0)):
        return 0.0
    return min(
        dist_pt_seg(ax, ay, b), dist_pt_seg(bx, by, b),
        dist_pt_seg(cx, cy, a), dist_pt_seg(dx, dy, a),
    )


def dist_seg_pad(l, p):
    """线段到焊盘的最短距离（mm）：沿线段以 1 mil 步长采样取最小值。"""
    x1, y1, x2, y2 = l["x1"] * MIL, l["y1"] * MIL, l["x2"] * MIL, l["y2"] * MIL
    length = math.hypot(x2 - x1, y2 - y1)
    n = max(1, int(math.ceil(length / MIL)))
    best = float("inf")
    for i in range(n + 1):
        t = i / n
        d = dist_pt_pad(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, p)
        if d < best:
            best = d
    return best


def layer_ok(line_layer, pad_layer):
    """走线层与焊盘层是否物理接触。1=顶层 2=底层 12=多层通孔焊盘。"""
    if line_layer == 1:
        return pad_layer in (1, 12)
    if line_layer == 2:
        return pad_layer in (2, 12)
    return True


def check(d):
    pads, lines, vias = d["pads"], d["lines"], d["vias"]

    items = defaultdict(list)
    for i, p in enumerate(pads):
        if p["net"]:
            items[p["net"]].append(("P", i))
    for i, l in enumerate(lines):
        if l["net"]:
            items[l["net"]].append(("L", i))
    for i, v in enumerate(vias):
        if v["net"]:
            items[v["net"]].append(("V", i))

    result = {}
    for net, its in items.items():
        n = len(its)
        parent = list(range(n))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(a, b):
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb

        geoms = []
        for k, idx in its:
            if k == "P":
                p = pads[idx]
                geoms.append((k, p["x"] * MIL, p["y"] * MIL, p))
            elif k == "L":
                l = lines[idx]
                geoms.append((k, l["x1"] * MIL, l["y1"] * MIL, l))
            else:
                v = vias[idx]
                geoms.append((k, v["x"] * MIL, v["y"] * MIL, v))

        for a in range(n):
            ka, xa, ya, ga = geoms[a]
            for b in range(a + 1, n):
                kb, xb, yb, gb = geoms[b]
                if ka == "P" and kb == "P":
                    continue  # 同一网络焊盘之间不靠"焊盘重叠"导电
                connected = False
                if ka == "L" and kb == "L":
                    if ga["layer"] == gb["layer"]:
                        connected = dist_seg_seg(ga, gb) <= (ga["w"] + gb["w"]) * MIL / 2 + TOL
                elif ka == "V" and kb == "V":
                    connected = math.hypot(xa - xb, ya - yb) <= (ga["d"] + gb["d"]) * MIL / 2 + TOL
                elif (ka == "V" and kb == "L") or (ka == "L" and kb == "V"):
                    v, l = (ga, gb) if ka == "V" else (gb, ga)
                    connected = dist_pt_seg(xa if ka == "V" else xb, ya if ka == "V" else yb, l) <= (v["d"] * MIL + l["w"] * MIL) / 2 + TOL
                elif (ka == "P" and kb == "L") or (ka == "L" and kb == "P"):
                    p, l = (ga, gb) if ka == "P" else (gb, ga)
                    if layer_ok(l["layer"], p["layer"]):
                        connected = dist_seg_pad(l, p) <= l["w"] * MIL / 2 + TOL
                elif (ka == "P" and kb == "V") or (ka == "V" and kb == "P"):
                    p, v = (ga, gb) if ka == "P" else (gb, ga)
                    vx, vy = (xa, ya) if ka == "V" else (xb, yb)
                    connected = dist_pt_pad(vx, vy, p) <= v["d"] * MIL / 2 + TOL
                if connected:
                    union(a, b)

        islands = defaultdict(list)
        for i in range(n):
            islands[find(i)].append(its[i])

        pad_nets = [pads[i]["n"] for k, i in its if k == "P"]
        result[net] = {
            "islands": len(islands),
            "pads": len(pad_nets),
            "tracks": sum(1 for k, _ in its if k == "L"),
            "vias": sum(1 for k, _ in its if k == "V"),
        }
    return result


def main(argv):
    d, path = load_dump(argv)
    res = check(d)
    total_nets = len(res)
    non_gnd = sorted(n for n in res if n != "GND")
    open_nets = [n for n in non_gnd if res[n]["islands"] != 1]

    print("=" * 60)
    print(" WindTune C3 · T1 连通性检查")
    print(" 数据源: %s" % path.name)
    print("=" * 60)
    print("元件 %d | 焊盘 %d | 过孔 %d | 走线 %d | 网络 %d" % (
        len(d["comps"]), len(d["pads"]), len(d["vias"]), len(d["lines"]), total_nets))
    print("-" * 60)
    print("%-12s %8s %6s %8s %6s" % ("net", "islands", "pads", "tracks", "vias"))
    for n in non_gnd:
        r = res[n]
        flag = "" if r["islands"] == 1 else "  <-- OPEN"
        print("%-12s %8d %6d %8d %6d%s" % (n, r["islands"], r["pads"], r["tracks"], r["vias"], flag))
    g = res["GND"]
    print("-" * 60)
    print("GND: 焊盘 %d / 走线 %d / 过孔 %d；仅靠走线+过孔分成 %d 个岛，"
          % (g["pads"], g["tracks"], g["vias"], g["islands"]))
    print("     由顶层+底层 2 块铺铜与缝合孔连通，不参与单连通断言（按设计）。")
    print("非 GND 网络: %d 个" % len(non_gnd))
    print("OPEN 网络: %d 个%s" % (len(open_nets), ("  -> " + ", ".join(open_nets)) if open_nets else ""))
    print("-" * 60)
    for n in ("MONO", "PAM_L", "PAM_R"):
        if n in res:
            print("抽查 %-5s: islands=%d (pads=%d, tracks=%d)" % (n, res[n]["islands"], res[n]["pads"], res[n]["tracks"]))
    ok = (len(non_gnd) == 26 and not open_nets)
    print("RESULT: %d nets, %d OPEN, %s" % (len(non_gnd), len(open_nets), "PASS" if ok else "FAIL"))
    print("=" * 60)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

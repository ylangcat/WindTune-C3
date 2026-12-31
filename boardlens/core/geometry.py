# -*- coding: utf-8 -*-
"""几何与网络连通性判定（与 tests/test_connectivity.py 同一套算法）。

dump 中坐标与尺寸单位均为 mil（1 mil = 0.0254 mm）。
判定方式：对每个网络，把该网络的焊盘 / 走线 / 过孔作为节点，按几何接触关系
做并查集合并，得到"岛"的数量。非 GND 网络必须恰好 1 个岛（OPEN = 0）。
"""
import math
from collections import defaultdict

MIL = 0.0254
# 几何接触容差（mm）：远小于最小线宽，只吸收浮点误差
TOL = 0.02


def pad_geometry(p):
    """返回焊盘形状与 (w, h) mm。

    dump 中 pad 字段：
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
    sh, w, h = pad_geometry(p)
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


def _items_by_net(d):
    pads, lines, vias = d["pads"], d["lines"], d["vias"]
    items = defaultdict(list)
    for i, p in enumerate(pads):
        if p.get("net"):
            items[p["net"]].append(("P", i))
    for i, l in enumerate(lines):
        if l.get("net"):
            items[l["net"]].append(("L", i))
    for i, v in enumerate(vias):
        if v.get("net"):
            items[v["net"]].append(("V", i))
    return items


def connected(ka, ga, xa, ya, kb, gb, xb, yb):
    """两个同网络几何对象是否接触（ka/kb: P=焊盘 L=走线 V=过孔）。"""
    if ka == "L" and kb == "L":
        return ga["layer"] == gb["layer"] and dist_seg_seg(ga, gb) <= (
            ga["w"] + gb["w"]) * MIL / 2 + TOL
    if ka == "V" and kb == "V":
        return math.hypot(xa - xb, ya - yb) <= (ga["d"] + gb["d"]) * MIL / 2 + TOL
    if (ka == "V" and kb == "L") or (ka == "L" and kb == "V"):
        vx, vy, v = (xa, ya, ga) if ka == "V" else (xb, yb, gb)
        l = gb if ka == "V" else ga
        return dist_pt_seg(vx, vy, l) <= (v["d"] * MIL + l["w"] * MIL) / 2 + TOL
    if (ka == "P" and kb == "L") or (ka == "L" and kb == "P"):
        px, py, p = (xa, ya, ga) if ka == "P" else (xb, yb, gb)
        l = gb if ka == "P" else ga
        return layer_ok(l["layer"], p["layer"]) and dist_seg_pad(l, p) <= l["w"] * MIL / 2 + TOL
    if (ka == "P" and kb == "V") or (ka == "V" and kb == "P"):
        px, py, p = (xa, ya, ga) if ka == "P" else (xb, yb, gb)
        vx, vy, v = (xb, yb, gb) if ka == "P" else (xa, ya, ga)
        return dist_pt_pad(vx, vy, p) <= v["d"] * MIL / 2 + TOL
    return False  # 焊盘-焊盘不靠重叠导电


def connectivity(d):
    """逐网络计算连通岛数量。

    返回: {net: {"islands": int, "pads": int, "tracks": int, "vias": int,
                 "pad_nets": [焊盘 n 号], "open": bool}}
    其中 open = 非 GND 且 islands != 1。
    """
    pads, lines, vias = d["pads"], d["lines"], d["vias"]
    items = _items_by_net(d)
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
                    continue
                if connected(ka, ga, xa, ya, kb, gb, xb, yb):
                    union(a, b)

        roots = {find(i) for i in range(n)}
        pad_nets = [pads[i]["n"] for k, i in its if k == "P"]
        islands = len(roots)
        result[net] = {
            "islands": islands,
            "pads": len(pad_nets),
            "tracks": sum(1 for k, _ in its if k == "L"),
            "vias": sum(1 for k, _ in its if k == "V"),
            "pad_nets": pad_nets,
            "open": net != "GND" and islands != 1,
        }
    return result

# -*- coding: utf-8 -*-
"""把 PCB dump 渲染成自包含 SVG 版图缩略图（不依赖任何图形库）。

配色：顶层走线 橙红 / 底层走线 蓝绿 / 贴片焊盘 金色 / 通孔焊盘 银白 / 过孔 青色。
仅用于评审报告与 Web 工作台的直观展示，不作为制造依据。
"""
import html

from .geometry import MIL

TOP_COLOR = "#ff7a59"
BOTTOM_COLOR = "#36b3a8"
PAD_TOP = "#ffd166"
PAD_THT = "#e8eef7"
VIA_COLOR = "#7dd3fc"


def _num(x):
    return ("%.2f" % x).rstrip("0").rstrip(".")


def render_svg(dump, width_mm=None, height_mm=None, px_w=1000, max_height=680):
    """返回 SVG 字符串。dump 可以是完整 raw 或已解包的 value 字典。"""
    d = dump["value"] if isinstance(dump, dict) and isinstance(dump.get("value"), dict) else dump
    pads, lines, vias = d["pads"], d["lines"], d["vias"]

    xs, ys = [], []
    for p in pads:
        xs.append(p["x"] * MIL); ys.append(p["y"] * MIL)
    for l in lines:
        xs += [l["x1"] * MIL, l["x2"] * MIL]; ys += [l["y1"] * MIL, l["y2"] * MIL]
    for v in vias:
        xs.append(v["x"] * MIL); ys.append(v["y"] * MIL)
    if not xs:
        xs, ys = [0, 100], [0, 70]

    min_x, max_x, min_y, max_y = min(xs), max(xs), min(ys), max(ys)
    bw = float(width_mm) if width_mm else max(max_x, 100.0)
    bh = float(height_mm) if height_mm else max(max_y, 70.0)
    # 以板框为视图（元素可能略超板框，留 4% 边距）
    padmm = max(bw, bh) * 0.04
    vb_x, vb_y = -padmm, -padmm
    vb_w, vb_h = bw + 2 * padmm, bh + 2 * padmm
    scale = px_w / vb_w
    px_h = int(vb_h * scale)
    if px_h > max_height:
        scale *= max_height / px_h
        px_h = max_height
    px_w2 = int(vb_w * scale)

    out = []
    out.append('<svg xmlns="http://www.w3.org/2000/svg" viewBox="%s %s %s %s" width="%d" height="%d" '
               'font-family="Segoe UI, Microsoft YaHei, sans-serif">' % (
                   _num(vb_x), _num(vb_y), _num(vb_w), _num(vb_h), px_w2, px_h))
    out.append('<defs><radialGradient id="bg" cx="35%%" cy="30%%" r="90%%">'
               '<stop offset="0%%" stop-color="#0f2135"/><stop offset="100%%" stop-color="#07111d"/>'
               '</radialGradient></defs>')
    out.append('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="url(#bg)"/>' % (
        _num(vb_x), _num(vb_y), _num(vb_w), _num(vb_h), _num(max(bw, bh) * 0.02)))
    out.append('<rect x="0" y="0" width="%s" height="%s" rx="%s" fill="none" stroke="#2b4a66" '
               'stroke-width="%s"/>' % (_num(bw), _num(bh), _num(max(bw, bh) * 0.015), _num(max(bw, bh) * 0.003)))

    # 网格（每 10 mm）
    for gx in range(0, int(bw) + 1, 10):
        out.append('<line x1="%s" y1="0" x2="%s" y2="%s" stroke="#16324a" stroke-width="%s"/>' % (
            gx, gx, _num(bh), _num(max(bw, bh) * 0.0012)))
    for gy in range(0, int(bh) + 1, 10):
        out.append('<line x1="0" y1="%s" x2="%s" y2="%s" stroke="#16324a" stroke-width="%s"/>' % (
            gy, _num(bw), gy, _num(max(bw, bh) * 0.0012)))

    # 底层走线 → 顶层走线
    for layer, color in ((2, BOTTOM_COLOR), (1, TOP_COLOR)):
        for l in lines:
            if l.get("layer") != layer:
                continue
            w = max(l["w"] * MIL, max(bw, bh) * 0.004)
            out.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s" '
                       'stroke-linecap="round" opacity="0.9"/>' % (
                           _num(l["x1"] * MIL), _num(l["y1"] * MIL), _num(l["x2"] * MIL),
                           _num(l["y2"] * MIL), color, _num(w)))

    # 焊盘
    for p in pads:
        sh, w, h = _pad_shape(p)
        x, y = p["x"] * MIL, p["y"] * MIL
        color = PAD_THT if p.get("layer") == 12 else PAD_TOP
        rot = (p.get("rot") or 0) % 360
        tr = ' transform="rotate(%s %s %s)"' % (_num(rot), _num(x), _num(y)) if rot else ""
        if sh == "ELLIPSE":
            out.append('<circle cx="%s" cy="%s" r="%s" fill="%s" opacity="0.92"%s/>' % (
                _num(x), _num(y), _num(w / 2), color, tr))
        else:
            rx = min(w, h) * 0.28
            out.append('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s" opacity="0.92"%s/>' % (
                _num(x - w / 2), _num(y - h / 2), _num(w), _num(h), _num(rx), color, tr))
        if p.get("hole"):
            out.append('<circle cx="%s" cy="%s" r="%s" fill="#0a1420"/>' % (
                _num(x), _num(y), _num(max(w, h) * 0.16)))

    # 过孔
    for v in vias:
        out.append('<circle cx="%s" cy="%s" r="%s" fill="%s" fill-opacity="0.25" stroke="%s" '
                   'stroke-width="%s"/>' % (
                       _num(v["x"] * MIL), _num(v["y"] * MIL), _num(v["d"] * MIL / 2),
                       VIA_COLOR, VIA_COLOR, _num(max(v["d"] * MIL * 0.18, max(bw, bh) * 0.002))))

    # 图例
    legend = [("顶层走线", TOP_COLOR), ("底层走线", BOTTOM_COLOR), ("贴片焊盘", PAD_TOP),
              ("通孔/多层焊盘", PAD_THT), ("过孔", VIA_COLOR)]
    lx = max(bw, bh) * 0.025
    ly = bh - max(bw, bh) * 0.012 * len(legend) - max(bw, bh) * 0.02
    for i, (name, color) in enumerate(legend):
        yy = ly + i * max(bw, bh) * 0.012
        out.append('<rect x="%s" y="%s" width="%s" height="%s" fill="%s" rx="1"/>' % (
            _num(lx), _num(yy), _num(max(bw, bh) * 0.008), _num(max(bw, bh) * 0.008), color))
        out.append('<text x="%s" y="%s" font-size="%s" fill="#a9c1d9">%s</text>' % (
            _num(lx + max(bw, bh) * 0.012), _num(yy + max(bw, bh) * 0.0085),
            _num(max(bw, bh) * 0.009), html.escape(name)))
    out.append('<text x="%s" y="%s" text-anchor="end" font-size="%s" fill="#7f9ab5">%s</text>' % (
        _num(bw - max(bw, bh) * 0.025), _num(max(bw, bh) * 0.03), _num(max(bw, bh) * 0.014),
        html.escape("BoardLens · %d pads / %d tracks / %d vias" % (len(pads), len(lines), len(vias)))))
    out.append('</svg>')
    return "".join(out)


def _pad_shape(p):
    pd = p["pad"]
    sh = pd[0]
    rot = (p.get("rot") or 0) % 360
    if sh == "RECT":
        w, h = pd[1] * MIL, pd[2] * MIL
    elif sh == "OVAL":
        w, h = pd[2] * MIL, pd[1]
    else:
        w = h = pd[1]
    if rot in (90, 270):
        w, h = h, w
    return sh, w, h

# -*- coding: utf-8 -*-
"""
WindTune C3 · T3 线宽与过孔工艺检查
------------------------------------------------------------
数据源: data/dump10.json 中的 lines / vias / pads。
判定:   最小走线宽度、最小过孔钻孔、最小过孔焊盘均在嘉立创 2 层板常规工艺
        能力内（线宽 >= 0.127 mm / 5 mil，钻孔 >= 0.30 mm，过孔外径 >= 0.50 mm）。
        注: "最小焊盘 0.599 mm" 指过孔焊盘（via 外径），不是元件焊盘；
            元件焊盘最小尺寸明显更大（见输出中的参考行）。
依赖:   仅 Python 标准库（>= 3.9）。
用法:   python tests/test_process.py [可选: dump10.json 路径]
"""
import json
import sys
from collections import Counter
from pathlib import Path

MIL = 0.0254  # mm

# 嘉立创 2 层板常规工艺下限（mm）
LIMIT_WIDTH = 0.127   # 5 mil
LIMIT_DRILL = 0.300   # 0.30 mm
LIMIT_VIA_PAD = 0.500  # 0.50 mm


def load_dump(argv):
    if len(argv) > 1:
        p = Path(argv[1])
    else:
        p = Path(__file__).resolve().parent.parent / "data" / "dump10.json"
    raw = json.loads(p.read_text(encoding="utf-8"))
    return raw["value"], p


def pad_dims_mm(p):
    """元件焊盘的最小外形尺寸（mm），用于信息行，不参与断言。"""
    pd = p["pad"]
    sh = pd[0]
    if sh == "RECT":
        return min(pd[1] * MIL, pd[2] * MIL)
    if sh == "OVAL":
        return min(pd[1], pd[2] * MIL)
    return pd[1]  # ELLIPSE 直径 mm


def main(argv):
    d, path = load_dump(argv)
    widths = sorted(l["w"] * MIL for l in d["lines"])
    via_holes = sorted(v["hole"] * MIL for v in d["vias"])
    via_pads = sorted(v["d"] * MIL for v in d["vias"])

    pad_drills = []
    for p in d["pads"]:
        h = p.get("hole")
        if not h:
            continue
        if h[0] == "ROUND":
            pad_drills.append(h[1] * MIL)
        else:  # SLOT: 宽 x 长，取短边
            pad_drills.append(min(h[1], h[2]) * MIL)

    min_w = widths[0]
    min_hole = via_holes[0]
    min_vpad = via_pads[0]
    min_pad = min(pad_dims_mm(p) for p in d["pads"])
    min_pad_drill = min(pad_drills) if pad_drills else None

    print("=" * 60)
    print(" WindTune C3 · T3 线宽与过孔工艺检查")
    print(" 数据源: %s" % path.name)
    print("=" * 60)
    wc = Counter(round(w, 3) for w in widths)
    print("走线宽度分布 (mm): " + ", ".join("%.3f×%d" % (k, wc[k]) for k in sorted(wc)))
    vc = Counter((round(v["hole"] * MIL, 3), round(v["d"] * MIL, 3)) for v in d["vias"])
    print("过孔 (钻孔/外径 mm): " + ", ".join("%.3f/%.3f×%d" % (k[0], k[1], vc[k]) for k in sorted(vc)))
    print("-" * 60)

    checks = [
        ("最小走线宽度", min_w, LIMIT_WIDTH, ">= 0.127 mm (5 mil)"),
        ("最小过孔钻孔", min_hole, LIMIT_DRILL, ">= 0.300 mm"),
        ("最小过孔焊盘", min_vpad, LIMIT_VIA_PAD, ">= 0.500 mm"),
    ]
    ok = True
    for label, val, limit, rule in checks:
        # 容差 0.001 mm：dump 里 0.30 mm 记为 11.8 mil = 0.29972 mm
        good = val >= limit - 0.001
        ok = ok and good
        print("%-12s : %.3f mm  (%s)  %s" % (label, val, rule, "PASS" if good else "FAIL"))
    print("-" * 60)
    print("参考: 元件焊盘最小外形尺寸 %.3f mm；通孔焊盘最小钻孔 %.3f mm（均不参与上述断言）" % (
        min_pad, min_pad_drill if min_pad_drill is not None else float("nan")))
    print("注: 过孔焊盘 0.599 mm 是 18 个 0.30/0.599 mm 过孔（含 17 个 GND 缝合孔）；其余 23 个为 0.30x0.61 / 0.305x0.61 mm。")
    print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    print("=" * 60)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

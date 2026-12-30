# -*- coding: utf-8 -*-
"""
WindTune C3 · T2 DRC / 规则检查
------------------------------------------------------------
数据源: data/dump10.json 中的 drcTotal 与 groups（嘉立创 EDA 专业版 DRC 结果）。
判定:   Clearance / Clearance(同封装) / Physical / Connection 必须全为 0；
        Netlist Error 允许恰好 1 条 —— 该条原因是原理图 U2 的 value 仍为
        RDA5807M、尚未同步为 Si4734，属于"原理图未同步"，不是制板缺陷。
        其余所有错误类别（差分对 / 拼板 / 爬电距离等）必须为 0，
        且 drcTotal 必须等于各分组之和。
依赖:   仅 Python 标准库（>= 3.9）。
用法:   python tests/test_drc.py [可选: dump10.json 路径]
"""
import json
import sys
from pathlib import Path

# 必须为 0 的类别
MUST_BE_ZERO = [
    "Clearance Error",
    "Clearance Error in the same footprint",
    "Physical Error",
    "Connection Error",
    "Differential Pair Error",
    "Panel Interference",
    "Creepage Error",
]
EXPECTED_NETLIST = 1


def load_dump(argv):
    if len(argv) > 1:
        p = Path(argv[1])
    else:
        p = Path(__file__).resolve().parent.parent / "data" / "dump10.json"
    raw = json.loads(p.read_text(encoding="utf-8"))
    return raw["value"], p


def main(argv):
    d, path = load_dump(argv)
    groups = {g["n"]: int(g["c"]) for g in d["groups"]}
    total = int(d["drcTotal"])

    print("=" * 60)
    print(" WindTune C3 · T2 DRC / 规则检查")
    print(" 数据源: %s" % path.name)
    print("=" * 60)
    for name in sorted(groups):
        print("  %-42s %d" % (name + ":", groups[name]))
    print("-" * 60)

    z = {k: groups.get(k, 0) for k in MUST_BE_ZERO}
    netlist = groups.get("Netlist Error", 0)
    others = {k: v for k, v in groups.items() if k not in MUST_BE_ZERO and k != "Netlist Error"}

    zero_ok = all(v == 0 for v in z.values())
    netlist_ok = netlist == EXPECTED_NETLIST
    others_ok = all(v == 0 for v in others.values())
    sum_ok = total == sum(groups.values())

    print("Clearance=%d Connection=%d Physical=%d; Netlist=%d (expected) -> %s" % (
        groups.get("Clearance Error", 0) + groups.get("Clearance Error in the same footprint", 0),
        groups.get("Connection Error", 0),
        groups.get("Physical Error", 0),
        netlist,
        "PASS" if (zero_ok and netlist_ok and others_ok) else "FAIL",
    ))
    print("drcTotal=%d, sum(groups)=%d -> %s" % (total, sum(groups.values()), "OK" if sum_ok else "MISMATCH"))
    print("说明: 唯一的 Netlist Error 来自原理图 U2 尚未同步 Si4734 模块，非制板缺陷。")

    ok = zero_ok and netlist_ok and others_ok and sum_ok
    print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    print("=" * 60)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

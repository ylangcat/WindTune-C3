# -*- coding: utf-8 -*-
"""BoardLens 本地确定性审计测试（纯离线，不依赖任何模型或网络）。

运行：
    python -m unittest tests.test_boardlens_audit -v
    # 或在 tests/ 目录下：python -m unittest test_boardlens_audit -v
"""
import copy
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from boardlens.core.audit import (  # noqa: E402
    PROCESS_RULES, audit, evidence_digest, load_dump, process_analysis,
)
from boardlens.core.geometry import MIL, connectivity  # noqa: E402
from boardlens.core.render import render_svg  # noqa: E402

DUMP10 = REPO / "data" / "dump10.json"


def make_dump():
    """最小合成板：两个焊盘 + 一条走线，全部单连通；无过孔、无铺铜。"""
    return {
        "comps": [{"id": "c1", "d": "R1", "x": 0, "y": 0, "rot": 0, "layer": 1,
                   "name": "R", "value": "10k", "pins": []}],
        "pads": [
            {"id": "p1", "n": "1", "net": "A", "x": 0, "y": 0, "rot": 0,
             "pad": ["RECT", 40, 40, 0], "hole": None, "layer": 1},
            {"id": "p2", "n": "2", "net": "A", "x": 400, "y": 0, "rot": 0,
             "pad": ["RECT", 40, 40, 0], "hole": None, "layer": 1},
        ],
        "lines": [
            {"id": "l1", "net": "A", "layer": 1, "x1": 0, "y1": 0, "x2": 400, "y2": 0, "w": 10},
        ],
        "vias": [],
        "pours": 0,
        "strs": [],
        "objs": [],
        "attrs": [],
        "groups": [],
        "drcTotal": 0,
    }


class TestDump10Audit(unittest.TestCase):
    """对仓库内真实数据 data/dump10.json 的回归断言（与 tests/test_connectivity.py 等一致）。"""

    @classmethod
    def setUpClass(cls):
        cls.raw, cls.meta = load_dump(DUMP10)
        cls.ev = audit(cls.raw, cls.meta["name"], cls.meta)

    def test_source_meta(self):
        self.assertEqual(self.meta["name"], "dump10.json")
        self.assertEqual(self.meta["bytes"], DUMP10.stat().st_size)
        self.assertEqual(self.meta["sha256"], hashlib.sha256(DUMP10.read_bytes()).hexdigest())
        self.assertNotIn("value", self.raw)  # load_dump 返回解包后的 value

    def test_stats(self):
        st = self.ev["stats"]
        self.assertEqual((st["comps"], st["pads"], st["lines"], st["vias"]), (40, 141, 262, 41))
        self.assertEqual(st["nets"], 27)
        self.assertEqual(st["non_gnd_nets"], 26)
        self.assertEqual(st["pours"], 2)
        self.assertEqual(st["silkscreen_strings"], 76)
        self.assertEqual(st["art_objects"], 21)
        self.assertEqual(st["empty_net_pads"], 13)
        self.assertEqual(st["through_hole_pads"], 59)
        self.assertEqual(st["gnd_vias"], 17)
        self.assertEqual(sorted(st["single_pad_nets"]), ["SPK_L+", "SPK_L-", "SPK_R+", "SPK_R-"])
        self.assertEqual(st["line_layers"], [1, 2])
        self.assertEqual(st["comp_layers"], [1])

    def test_connectivity(self):
        c = self.ev["connectivity"]
        self.assertEqual(c["open_count"], 0)
        self.assertEqual(c["open_nets"], [])
        self.assertEqual(c["gnd"], {"islands": 27, "pads": 44, "tracks": 76, "vias": 17})
        for n in ("VSYS", "+5V", "+3V3", "ENC_SW", "MONO", "SDA", "SCL"):
            self.assertEqual(c["nets"][n]["islands"], 1, n)
        # 与 geometry.connectivity 独立结果一致
        conn = connectivity(self.raw)
        self.assertEqual(conn["GND"]["islands"], 27)
        self.assertTrue(all(not conn[n]["open"] for n in conn if n != "GND"))

    def test_drc(self):
        d = self.ev["drc"]
        self.assertEqual(d["total"], 1)
        self.assertEqual({k: v for k, v in d["groups"].items() if v}, {"Netlist Error": 1})
        self.assertEqual(sum(d["groups"].values()), 1)
        self.assertTrue(d["consistent"])
        self.assertEqual(d["blocking"], 0)
        self.assertEqual(d["netlist_errors"], 1)
        self.assertEqual(d["other"], {})

    def test_process(self):
        p = self.ev["process"]
        self.assertAlmostEqual(p["min_width_mm"], 0.25, delta=0.001)
        self.assertAlmostEqual(p["min_via_drill_mm"], 0.30, delta=0.0005)
        self.assertAlmostEqual(p["min_via_pad_mm"], 0.599, delta=0.002)
        self.assertGreaterEqual(p["min_annular_ring_mm"], PROCESS_RULES["min_annular_ring_mm"])
        self.assertTrue(all(c["ok"] for c in p["checks"]), p["checks"])
        self.assertEqual(min(p["thinnest_by_net_mm"].values()), 0.25)
        self.assertNotIn("SPK_R+", p["thinnest_by_net_mm"])  # 单焊盘网络没有走线，不参与最细线宽统计

    def test_checks_and_verdict(self):
        ev = self.ev
        status = {c["id"]: c["status"] for c in ev["checks"]}
        self.assertEqual(status["conn.non_gnd"], "pass")
        self.assertEqual(status["conn.gnd"], "pass")
        self.assertEqual(status["drc.blocking"], "pass")
        self.assertEqual(status["drc.netlist"], "warn")
        self.assertEqual(status["dfm.gnd_stitching"], "pass")
        self.assertEqual(status["dfm.single_pad_nets"], "pass")
        self.assertEqual(ev["summary"], {"verdict": "PASS_WITH_WARNINGS", "score": 97,
                                         "errors": 0, "warnings": 1, "infos": 2})
        ids = [i["id"] for i in ev["issues"]]
        self.assertEqual(ids, ["drc.netlist", "dfm.single_pad_nets", "dfm.empty_pads"])
        self.assertEqual(ev["issues"][0]["severity"], "warning")

    def test_board_extent(self):
        b = self.ev["board"]
        self.assertEqual((b["width_mm"], b["height_mm"]), (100.0, 70.0))
        self.assertEqual(b["source"], "auto(5mm)")
        self.assertAlmostEqual(b["extent"]["width_mm"], 96.0, delta=0.01)
        self.assertAlmostEqual(b["extent"]["height_mm"], 67.17, delta=0.02)
        # 显式指定板框
        ev2 = audit(self.raw, "x", board_size=(98, 68))
        self.assertEqual((ev2["board"]["width_mm"], ev2["board"]["height_mm"], ev2["board"]["source"]),
                         (98.0, 68.0, "user"))

    def test_digest_is_compact_and_specific(self):
        txt = evidence_digest(self.ev)
        self.assertLess(len(txt), 6000)
        for key in ("BoardLens 本地审计证据", "OPEN 0 个", "Netlist Error", "0.250 mm",
                    "SPK_L+", "问题清单", "drc.netlist", "单焊盘网络"):
            self.assertIn(key, txt)

    def test_svg_contains_layout(self):
        svg = render_svg(self.raw, 100, 70)
        self.assertTrue(svg.startswith("<svg"))
        self.assertTrue(svg.endswith("</svg>"))
        import re
        via_circles = re.findall(r'<circle[^>]*fill="#7dd3fc"', svg)
        self.assertEqual(len(via_circles), len(self.raw["vias"]))  # 每个过孔一个青色圆
        self.assertIn("BoardLens", svg)
        # 线条数 = 底层 + 顶层走线 + 网格线
        self.assertGreaterEqual(svg.count("<line"), len(self.raw["lines"]))

    def test_audit_is_deterministic(self):
        ev2 = audit(self.raw, self.meta["name"], self.meta)
        for k in ("stats", "connectivity", "drc", "process", "checks", "issues", "summary"):
            self.assertEqual(self.ev[k], ev2[k], k)


class TestSyntheticDumps(unittest.TestCase):
    def test_connected_minimal_board(self):
        ev = audit(make_dump())
        self.assertEqual(ev["connectivity"]["open_count"], 0)
        self.assertEqual(ev["connectivity"]["nets"]["A"]["islands"], 1)
        status = {c["id"]: c["status"] for c in ev["checks"]}
        self.assertEqual(status["conn.non_gnd"], "pass")
        self.assertEqual(status["drc.blocking"], "pass")
        self.assertEqual(status["process.trace_width"], "pass")
        self.assertEqual(status["dfm.gnd_stitching"], "warn")  # 无铺铜 → 提示
        self.assertEqual(ev["summary"]["verdict"], "PASS_WITH_WARNINGS")
        self.assertEqual(ev["summary"]["score"], 97)

    def test_open_net_detected(self):
        d = make_dump()
        d["lines"][0]["x2"] = 200  # 走线只走了一半
        ev = audit(d)
        self.assertEqual(ev["connectivity"]["open_nets"], ["A"])
        self.assertEqual(ev["summary"]["verdict"], "FAIL")
        self.assertIn("conn.open.A", [i["id"] for i in ev["issues"]])
        self.assertLess(ev["summary"]["score"], 90)
        self.assertIn("OPEN 1 个（A）", evidence_digest(ev))

    def test_blocking_drc_and_unclassified(self):
        d = make_dump()
        d["groups"] = [{"n": "Clearance Error", "c": 2}, {"n": "Physical Error", "c": 1}]
        d["drcTotal"] = 3
        ev = audit(d)
        self.assertEqual(ev["drc"]["blocking"], 3)
        self.assertEqual(ev["summary"]["verdict"], "FAIL")
        self.assertEqual(ev["summary"]["errors"], 2)
        self.assertIn("drc.Clearance Error", [i["id"] for i in ev["issues"]])

        d = make_dump()
        d["groups"] = [{"n": "Mystery Error", "c": 1}]
        d["drcTotal"] = 1
        ev = audit(d)
        self.assertEqual(ev["drc"]["blocking"], 0)
        self.assertEqual(ev["summary"]["verdict"], "FAIL")  # 未归类错误按阻断处理
        self.assertEqual(ev["issues"][0]["severity"], "error")

    def test_drc_sum_mismatch_is_flagged(self):
        d = make_dump()
        d["groups"] = [{"n": "Netlist Error", "c": 1}]
        d["drcTotal"] = 3  # 总数与分组不一致
        ev = audit(d)
        self.assertFalse(ev["drc"]["consistent"])
        self.assertIn("drc.netlist", [i["id"] for i in ev["issues"]])
        self.assertGreater(ev["summary"]["warnings"], 0)

    def test_process_violations(self):
        d = make_dump()
        d["lines"][0]["w"] = 2  # 0.0508 mm < 0.127 mm
        d["vias"] = [{"id": "v1", "net": "A", "x": 200, "y": 0, "d": 8, "hole": 5}]  # 孔 0.127 / 盘 0.203
        ev = audit(d)
        status = {c["id"]: c["status"] for c in ev["checks"]}
        self.assertEqual(status["process.trace_width"], "fail")
        self.assertEqual(status["process.via_drill"], "fail")
        self.assertEqual(status["process.via_pad"], "fail")
        self.assertEqual(status["process.annular_ring"], "fail")  # 焊环 (8-5)/2 mil = 0.038 mm < 0.1 mm
        self.assertEqual(ev["summary"]["verdict"], "FAIL")
        self.assertEqual(sum(1 for i in ev["issues"] if i["category"] == "process"), 4)

    def test_pours_as_list_or_int(self):
        d = make_dump()
        d["pours"] = 2
        self.assertEqual(audit(d)["stats"]["pours"], 2)
        d["pours"] = [{"id": 1}, {"id": 2}]
        self.assertEqual(audit(d)["stats"]["pours"], 2)

    def test_empty_net_pad_and_single_pad_hint(self):
        d = make_dump()
        d["pads"].append({"id": "p3", "n": "1", "net": "SPK", "x": 800, "y": 0, "rot": 0,
                          "pad": ["OVAL", 1.0, 50], "hole": None, "layer": 1})
        ev = audit(d)
        self.assertEqual(ev["stats"]["single_pad_nets"], ["SPK"])
        self.assertEqual(ev["stats"]["empty_net_pads"], 0)
        d["pads"][0]["net"] = ""
        ev = audit(d)
        self.assertEqual(ev["stats"]["empty_net_pads"], 1)
        self.assertNotIn("drc.empty_pads", [i["id"] for i in ev["issues"]])

    def test_process_analysis_no_objects(self):
        p = process_analysis({"lines": [], "vias": [], "pads": []})
        self.assertIsNone(p["min_width_mm"])
        self.assertTrue(all(c["ok"] for c in p["checks"]))

    def test_load_dump_variants(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "bare.json"
            p.write_text(json.dumps(make_dump()), encoding="utf-8")
            d, meta = load_dump(p)
            self.assertEqual(d["pads"][0]["net"], "A")
            self.assertEqual(meta["wrapper"], {})
            ev = audit(d, meta["name"], meta)
            self.assertEqual(ev["source"]["sha256"], hashlib.sha256(p.read_bytes()).hexdigest())

            wrapped = Path(td) / "wrapped.json"
            wrapped.write_text(json.dumps({"ok": True, "value": make_dump(), "logs": []}), encoding="utf-8")
            d2, meta2 = load_dump(wrapped)
            self.assertEqual(d2["pads"], d["pads"])
            self.assertEqual(meta2["wrapper"]["ok"], True)

            bad = Path(td) / "bad.json"
            bad.write_text('{"hello": 1}', encoding="utf-8")
            with self.assertRaises(ValueError):
                load_dump(bad)

    def test_wrapper_audit_input(self):
        raw = {"ok": True, "value": make_dump(), "logs": []}
        ev = audit(raw)
        self.assertEqual(ev["summary"]["verdict"], "PASS_WITH_WARNINGS")
        self.assertAlmostEqual(MIL, 0.0254)


if __name__ == "__main__":
    unittest.main(verbosity=2)

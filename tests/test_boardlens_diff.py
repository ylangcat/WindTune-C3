# -*- coding: utf-8 -*-
"""BoardLens 改板差异对比（diff）测试：纯离线，不依赖模型或网络。

运行：
    python -m unittest tests.test_boardlens_diff -v
"""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from boardlens.core.audit import load_dump  # noqa: E402
from boardlens.core.diff import (  # noqa: E402
    diff_dumps, diff_files, render_diff_markdown,
)

DUMP10 = REPO / "data" / "dump10.json"


def make_dump():
    """最小合成板：R1 + 两个焊盘 + 一条走线（网络 A 单连通）+ 8 个 GND 过孔 + 2 块铺铜。

    基线审计为 PASS / 100 分、无任何问题；后续用例在此基础上制造单一变化。
    """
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
        "vias": [{"id": "vg%d" % i, "net": "GND", "x": 1000 + 100 * i, "y": 1000, "d": 23.62, "hole": 11.811}
                 for i in range(8)],
        "pours": 2,
        "strs": [],
        "objs": [],
        "attrs": [],
        "groups": [],
        "drcTotal": 0,
    }


def with_netlist_error(d):
    d["groups"] = [{"n": "Clearance Error", "c": 0}, {"n": "Netlist Error", "c": 1}]
    d["drcTotal"] = 1
    return d


class TestDiffUnit(unittest.TestCase):
    def test_identical_is_unchanged(self):
        df = diff_dumps(make_dump(), make_dump())
        self.assertEqual(df["verdict"], "UNCHANGED")
        self.assertEqual(df["summary"], "两份 dump 的审计结论完全一致，无差异。")
        self.assertEqual(df["regressions"], [])
        self.assertEqual(df["improvements"], [])
        self.assertEqual(df["stats"]["delta"], {})
        self.assertEqual(df["score"]["delta"], 0)
        self.assertEqual(df["components"], {"added": [], "removed": [], "changed": []})
        self.assertEqual(df["issues"], {"added": [], "resolved": [], "changed": []})
        self.assertEqual(df["audit_verdict"], {"old": "PASS", "new": "PASS"})

    def test_removed_track_creates_open_regression(self):
        old = make_dump()
        new = copy.deepcopy(old)
        new["lines"] = []
        df = diff_dumps(old, new)
        self.assertEqual(df["verdict"], "REGRESSED")
        self.assertEqual(df["nets"]["newly_open"], ["A"])
        self.assertEqual(df["regressions"], ["conn.open.A"])
        self.assertEqual(df["stats"]["delta"]["lines"], {"old": 1, "new": 0, "delta": -1})
        self.assertEqual(df["score"], {"old": 100, "new": 85, "delta": -15})  # 每个 OPEN 网络 -15
        self.assertEqual(df["audit_verdict"], {"old": "PASS", "new": "FAIL"})
        added = df["issues"]["added"]
        self.assertEqual([(i["id"], i["severity"]) for i in added], [("conn.open.A", "error")])
        self.assertIn("出现 1 项新增", df["summary"])

    def test_fixed_open_is_improved(self):
        old = make_dump()
        old["lines"] = []
        new = make_dump()
        df = diff_dumps(old, new)
        self.assertEqual(df["verdict"], "IMPROVED")
        self.assertEqual(df["nets"]["fixed"], ["A"])
        self.assertEqual(df["improvements"], ["conn.open.A"])
        self.assertEqual(df["score"], {"old": 85, "new": 100, "delta": 15})
        self.assertEqual(df["audit_verdict"], {"old": "FAIL", "new": "PASS"})

    def test_both_added_and_resolved_is_mixed(self):
        old = with_netlist_error(make_dump())
        new = copy.deepcopy(old)
        new["lines"] = []
        new["groups"][1]["c"] = 0
        new["drcTotal"] = 0
        df = diff_dumps(old, new)
        self.assertEqual(df["verdict"], "MIXED")
        self.assertIn("conn.open.A", df["regressions"])
        self.assertIn("drc.netlist", df["improvements"])

    def test_removed_component(self):
        old = make_dump()
        new = copy.deepcopy(old)
        new["comps"] = []
        df = diff_dumps(old, new)
        self.assertEqual([c["designator"] for c in df["components"]["removed"]], ["R1"])
        self.assertEqual(df["components"]["removed"][0]["value"], "10k")
        self.assertEqual(df["verdict"], "CHANGED")  # 元件减少但不影响 error/warning
        self.assertEqual(df["score"]["delta"], 0)

    def test_added_and_changed_components_and_attr_name(self):
        old = make_dump()
        old["comps"].append({"id": "c2", "d": "U2", "x": 10, "y": 10, "rot": 0, "layer": 1,
                             "name": "={Value}", "value": "", "pins": []})
        old["attrs"] = [
            {"id": "a1", "parent": "c2", "key": "Name", "x": 0, "y": 0, "fs": 45, "lw": 6, "text": "RDA5807MRRD-102V2.0"},
            {"id": "a2", "parent": "c2", "key": "Device", "x": 0, "y": 0, "fs": 45, "lw": 6, "text": "RDA5807"},
            {"id": "a3", "parent": "c2", "key": "Footprint", "x": 0, "y": 0, "fs": 45, "lw": 6, "text": "MODULE-16P"},
        ]
        new = copy.deepcopy(old)
        new["comps"] = [c for c in new["comps"] if c["d"] != "R1"]
        new["comps"].append({"id": "c3", "d": "R2", "x": 20, "y": 20, "rot": 0, "layer": 1,
                             "name": "R", "value": "4.7k", "pins": []})
        new["attrs"] = [a for a in new["attrs"] if a["parent"] != "c2"] + [
            {"id": "b1", "parent": "c2", "key": "Name", "x": 0, "y": 0, "fs": 45, "lw": 6, "text": "Si4734-MODULE"},
            {"id": "b2", "parent": "c2", "key": "Device", "x": 0, "y": 0, "fs": 45, "lw": 6, "text": "Si4734"},
            {"id": "b3", "parent": "c2", "key": "Footprint", "x": 0, "y": 0, "fs": 45, "lw": 6, "text": "MODULE-24P"},
        ]
        df = diff_dumps(old, new)
        self.assertEqual([c["designator"] for c in df["components"]["added"]], ["R2"])
        self.assertEqual([c["designator"] for c in df["components"]["removed"]], ["R1"])
        changed = {(c["designator"], c["field"]): (c["old"], c["new"]) for c in df["components"]["changed"]}
        self.assertEqual(changed[("U2", "value")], ("RDA5807MRRD-102V2.0", "Si4734-MODULE"))
        self.assertEqual(changed[("U2", "device")], ("RDA5807", "Si4734"))
        self.assertEqual(changed[("U2", "footprint")], ("MODULE-16P", "MODULE-24P"))
        self.assertEqual(df["verdict"], "CHANGED")
        md = render_diff_markdown(df)
        self.assertIn("新增位号 `R2`", md)
        self.assertIn("删除位号 `R1`", md)
        self.assertIn("修改位号 `U2`：value RDA5807MRRD-102V2.0 → Si4734-MODULE", md)

    def test_netlist_error_added(self):
        old = make_dump()
        new = with_netlist_error(copy.deepcopy(old))
        df = diff_dumps(old, new)
        self.assertEqual(df["verdict"], "REGRESSED")
        self.assertEqual(df["drc"]["groups_changed"], {"Netlist Error": {"old": 0, "new": 1}})
        self.assertEqual(df["drc"]["total"], {"old": 0, "new": 1})
        self.assertEqual(df["regressions"], ["drc.netlist"])
        self.assertEqual(df["score"]["delta"], -3)

    def test_drc_clearance_is_error_regression(self):
        old = make_dump()
        new = copy.deepcopy(old)
        new["groups"] = [{"n": "Clearance Error", "c": 1}]
        new["drcTotal"] = 1
        df = diff_dumps(old, new)
        self.assertEqual(df["verdict"], "REGRESSED")
        self.assertEqual(df["regressions"], ["drc.Clearance Error"])
        self.assertEqual(df["audit_verdict"]["new"], "FAIL")
        self.assertEqual(df["score"]["delta"], -10)

    def test_netlist_error_fixed_is_improved(self):
        old = with_netlist_error(make_dump())
        new = copy.deepcopy(old)
        new["groups"][1]["c"] = 0
        new["drcTotal"] = 0
        df = diff_dumps(old, new)
        self.assertEqual(df["verdict"], "IMPROVED")
        self.assertEqual(df["improvements"], ["drc.netlist"])
        self.assertEqual(df["audit_verdict"], {"old": "PASS_WITH_WARNINGS", "new": "PASS"})
        self.assertEqual(df["score"], {"old": 97, "new": 100, "delta": 3})

    def test_process_degraded(self):
        old = make_dump()
        new = copy.deepcopy(old)
        new["lines"][0]["w"] = 2  # 2 mil = 0.0508 mm < 0.127 mm
        df = diff_dumps(old, new)
        self.assertEqual(df["verdict"], "REGRESSED")
        self.assertIn("process.trace_width", df["regressions"])
        pv = df["process"]["values"]["min_width_mm"]
        self.assertAlmostEqual(pv["old"], 0.254, places=4)
        self.assertAlmostEqual(pv["new"], 0.0508, places=4)
        self.assertEqual([c["id"] for c in df["process"]["check_changes"]], ["process.trace_width"])
        self.assertEqual(df["process"]["check_changes"][0]["new_ok"], False)
        self.assertEqual(df["nets"]["newly_open"], [])  # 线还在，只是太细

    def test_info_only_change_is_changed_not_regression(self):
        old = make_dump()
        new = copy.deepcopy(old)
        new["pads"].append({"id": "p3", "n": "1", "net": "SPK_X", "x": 800, "y": 0, "rot": 0,
                            "pad": ["RECT", 40, 40, 0], "hole": None, "layer": 1})
        df = diff_dumps(old, new)
        self.assertEqual(df["verdict"], "CHANGED")
        self.assertEqual(df["regressions"], [])
        self.assertEqual([(i["id"], i["severity"]) for i in df["issues"]["added"]], [("dfm.single_pad_nets", "info")])
        self.assertEqual(df["nets"]["added"], ["SPK_X"])

    def test_markdown_sections(self):
        old = make_dump()
        new = copy.deepcopy(old)
        new["lines"] = []
        df = diff_dumps(old, new, {"name": "old.json"}, {"name": "new.json"})
        md = render_diff_markdown(df)
        self.assertTrue(md.startswith("# BoardLens 改板差异：old.json → new.json"))
        for section in ("## 规模变化", "## 元件变化", "## 网络连通性变化", "## DRC 变化",
                        "## 工艺指标变化", "## 问题清单变化", "## 回归判断"):
            self.assertIn(section, md)
        self.assertIn("| 走线 | 1 | 0 | -1 |", md)
        self.assertIn("新增 OPEN：A", md)
        self.assertIn("`conn.open.A`", md)
        self.assertIn("REGRESSED", md)
        # 无差异时的 markdown
        md2 = render_diff_markdown(diff_dumps(old, old))
        self.assertIn("- 无变化", md2)
        self.assertNotIn("## 回归判断", md2)

    def test_diff_files_and_no_local_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            old_p = Path(tmp) / "old.json"
            new_p = Path(tmp) / "new.json"
            old = make_dump()
            new = copy.deepcopy(old)
            new["lines"] = []
            old_p.write_text(json.dumps({"ok": True, "value": old}, ensure_ascii=False), encoding="utf-8")
            new_p.write_text(json.dumps({"ok": True, "value": new}, ensure_ascii=False), encoding="utf-8")
            df = diff_files(old_p, new_p)
            self.assertEqual(df["old"]["name"], "old.json")
            self.assertEqual(df["new"]["name"], "new.json")
            self.assertEqual(len(df["old"]["sha256"]), 64)
            self.assertNotEqual(df["old"]["sha256"], df["new"]["sha256"])
            self.assertEqual(df["verdict"], "REGRESSED")
            self.assertNotIn(tmp, json.dumps(df, ensure_ascii=False))


class TestDiffDump10(unittest.TestCase):
    """对仓库真实 data/dump10.json 做改板模拟（数据只读，修改在内存副本上进行）。"""

    @classmethod
    def setUpClass(cls):
        cls.raw, cls.meta = load_dump(DUMP10)

    def _diff(self, mutate):
        new = copy.deepcopy(self.raw)
        mutate(new)
        return diff_dumps(self.raw, new, self.meta, {"name": "dump10-mod.json"})

    def test_dump10_self_is_unchanged(self):
        df = diff_dumps(self.raw, copy.deepcopy(self.raw), self.meta, self.meta)
        self.assertEqual(df["verdict"], "UNCHANGED")
        self.assertEqual(df["score"], {"old": 97, "new": 97, "delta": 0})
        self.assertEqual(df["stats"]["delta"], {})

    def test_dump10_remove_mono_track_regresses(self):
        def mutate(d):
            idx = next(i for i, l in enumerate(d["lines"]) if l.get("net") == "MONO")
            del d["lines"][idx]
        df = self._diff(mutate)
        self.assertEqual(df["verdict"], "REGRESSED")
        self.assertIn("MONO", df["nets"]["newly_open"])
        self.assertIn("conn.open.MONO", df["regressions"])
        self.assertEqual(df["stats"]["delta"]["lines"], {"old": 262, "new": 261, "delta": -1})
        self.assertEqual(df["audit_verdict"]["new"], "FAIL")
        self.assertLess(df["score"]["new"], 97)

    def test_dump10_sync_u2_model_and_add_clearance(self):
        def mutate(d):
            for a in d["attrs"]:
                if a.get("parent") == next(c["id"] for c in d["comps"] if c["d"] == "U2") and a.get("key") == "Name":
                    a["text"] = "Si4734-MODULE"
            for g in d["groups"]:
                if g["n"] == "Clearance Error":
                    g["c"] += 1
            d["drcTotal"] += 1
        df = self._diff(mutate)
        changed = {(c["designator"], c["field"]): (c["old"], c["new"]) for c in df["components"]["changed"]}
        self.assertIn(("U2", "value"), changed)
        self.assertEqual(changed[("U2", "value")][1], "Si4734-MODULE")
        self.assertEqual(df["drc"]["groups_changed"], {"Clearance Error": {"old": 0, "new": 1}})
        self.assertEqual(df["verdict"], "REGRESSED")
        self.assertIn("drc.Clearance Error", df["regressions"])

    def test_dump10_remove_info_issue_does_not_regress(self):
        def mutate(d):
            # 删掉 13 个空网络焊盘 → dfm.empty_pads（info）消失；走线不经过这些焊盘，连通性不受影响
            d["pads"] = [p for p in d["pads"] if p.get("net")]
        df = self._diff(mutate)
        self.assertEqual(df["regressions"], [])
        self.assertEqual(df["improvements"], [])  # info 级不算 actionable 改进
        self.assertEqual(df["issues"]["resolved"][0]["id"], "dfm.empty_pads")
        self.assertEqual(df["verdict"], "CHANGED")


class TestDiffCli(unittest.TestCase):
    """子进程端到端：python -X utf8 -m boardlens diff OLD NEW。"""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.old = self.dir / "old.json"
        self.new = self.dir / "new.json"
        old = make_dump()
        new = copy.deepcopy(old)
        new["lines"] = []
        self.old.write_text(json.dumps({"ok": True, "value": old}, ensure_ascii=False), encoding="utf-8")
        self.new.write_text(json.dumps({"ok": True, "value": new}, ensure_ascii=False), encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def run_cli(self, *args):
        return subprocess.run([sys.executable, "-X", "utf8", "-m", "boardlens"] + list(args),
                              cwd=str(REPO), capture_output=True, timeout=60, env={**__import__("os").environ, "BOARDLENS_OFFLINE": "1"})

    def test_help_lists_diff(self):
        r = self.run_cli("diff", "--help")
        self.assertEqual(r.returncode, 0)
        out = r.stdout.decode("utf-8", "replace")
        self.assertIn("旧版 dump JSON 路径", out)
        self.assertIn("新版 dump JSON 路径", out)
        self.assertIn("--json", out)

    def test_identical_exit_zero(self):
        r = self.run_cli("diff", str(self.old), str(self.old))
        self.assertEqual(r.returncode, 0, r.stderr.decode("utf-8", "replace"))
        out = r.stdout.decode("utf-8", "replace")
        self.assertIn("UNCHANGED", out)
        self.assertIn("无变化", out)

    def test_regression_exit_one_and_exports(self):
        jpath = self.dir / "diff.json"
        mpath = self.dir / "diff.md"
        r = self.run_cli("diff", str(self.old), str(self.new), "--json", str(jpath), "--md", str(mpath))
        self.assertEqual(r.returncode, 1, r.stderr.decode("utf-8", "replace"))
        out = r.stdout.decode("utf-8", "replace")
        self.assertIn("REGRESSED", out)
        self.assertIn("新增 OPEN: A", out)
        self.assertIn("新增问题（1）", out)
        j = json.loads(jpath.read_text(encoding="utf-8"))
        self.assertEqual(j["verdict"], "REGRESSED")
        self.assertEqual(j["regressions"], ["conn.open.A"])
        md = mpath.read_text(encoding="utf-8")
        self.assertTrue(md.startswith("# BoardLens 改板差异：old.json → new.json"))
        self.assertIn("新增 OPEN：A", md)

    def test_quiet_prints_nothing(self):
        r = self.run_cli("diff", str(self.old), str(self.old), "--quiet")
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stdout.decode("utf-8", "replace").strip(), "")

    def test_missing_file_exit_two(self):
        r = self.run_cli("diff", str(self.old), str(self.dir / "nope.json"))
        self.assertEqual(r.returncode, 2)
        err = r.stderr.decode("utf-8", "replace")
        self.assertIn("找不到新版 dump 文件", err)
        self.assertNotIn("Traceback", err)

    def test_invalid_dump_exit_two(self):
        bad = self.dir / "bad.json"
        bad.write_text("{\"hello\": 1}", encoding="utf-8")
        r = self.run_cli("diff", str(self.old), str(bad))
        self.assertEqual(r.returncode, 2)
        err = r.stderr.decode("utf-8", "replace")
        self.assertIn("无法解析 dump 文件", err)
        self.assertNotIn("Traceback", err)


if __name__ == "__main__":
    unittest.main(verbosity=2)

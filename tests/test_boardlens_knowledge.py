# -*- coding: utf-8 -*-
"""BoardLens 文档检索（RAG-lite）测试：HTML 清洗、中英文分词、切块、BM25 排序与项目真实文档召回。"""
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from boardlens.core.knowledge import (  # noqa: E402
    KnowledgeBase, chunk_text, strip_html, tokenize,
)


class TestTextPipeline(unittest.TestCase):
    def test_strip_html(self):
        raw = """<html><head><title>T</title><style>body{color:red}</style>
        <script>alert("x")</script></head><body><h1>标题 &amp; 说明</h1>
        <p>第一段&nbsp;内容</p><div>第二段<br>换行</div><table><tr><td>A</td><td>B</td></tr></table>
        <p>a &lt; b &gt; c &#x4e2d;</p></body></html>"""
        text = strip_html(raw)
        self.assertNotIn("script", text)
        self.assertNotIn("color:red", text)
        self.assertNotIn("<", text.replace("a < b", ""))
        self.assertIn("标题 & 说明", text)
        self.assertIn("第一段 内容", text)
        self.assertIn("第二段\n换行", text)
        self.assertIn("a < b > c 中", text)
        self.assertNotIn("  ", text)

    def test_tokenize(self):
        toks = tokenize("U2 反装，ANT_N 走线 0.25mm")
        self.assertIn("u2", toks)
        self.assertIn("ant_n", toks)
        self.assertIn("0.25mm", toks)
        self.assertIn("反", toks)
        self.assertIn("反装", toks)
        self.assertIn("走线", toks)
        self.assertEqual(tokenize("  ，。！"), [])

    def test_chunk_text(self):
        text = "\n".join("第%02d行：这是一段用于测试切块的说明文字，包含网络名 NET_%d 与参数 %d mm。" % (i, i, i) for i in range(60))
        chunks = chunk_text(text, size=300, overlap=60)
        self.assertGreater(len(chunks), 5)
        joined = "\n".join(chunks)
        for i in range(60):
            self.assertIn("NET_%d" % i, joined)
        self.assertTrue(all(len(c) < 500 for c in chunks))
        self.assertEqual(chunk_text("\n\n  \n"), [])


class TestKnowledgeBase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        (root / "hardware").mkdir()
        (root / "docs").mkdir()
        (root / "README.md").write_text(
            "# WindTune C3\n\n本项目当前处于待回货状态，固件尚未开始。\n\n"
            "## 环境变量\n\n设置 ZHIPU_API_KEY 与 DEEPSEEK_API_KEY 后运行 BoardLens。\n", encoding="utf-8")
        (root / "hardware" / "NETLIST.txt").write_text(
            "# 网表\nU2 的 ANT 引脚经由 51.7 欧姆高阻走线与天线相连。\n", encoding="utf-8")
        (root / "docs" / "01_design.html").write_text(
            "<html><body><h1>设计说明</h1><p>U2 反装可以让天线朝向板边，减少遮挡。</p>"
            "<script>var secret = '不应被检索';</script></body></html>", encoding="utf-8")
        (root / "docs" / "02_notes.md").write_text(
            "# 备注\n\nMONO 走线与 +5V 的间距从 0.25 mm 调整到 0.4 mm。\n", encoding="utf-8")
        (root / "docs" / "ignore.png").write_bytes(b"\x89PNG\r\n")
        (root / "other.txt").write_text("不在默认范围内的文件：火星基地", encoding="utf-8")
        self.root = root

    def tearDown(self):
        self.tmp.cleanup()

    def test_load_and_stats(self):
        kb = KnowledgeBase(self.root).load()
        st = kb.stats()
        self.assertEqual(st["files"], ["README.md", "docs/01_design.html", "docs/02_notes.md", "hardware/NETLIST.txt"])
        self.assertGreater(st["chunks"], 0)
        self.assertGreater(st["terms"], 20)
        blob = "\n".join(c["text"] for c in kb.chunks)
        self.assertNotIn("不应被检索", blob)  # script 被剔除
        self.assertNotIn("火星基地", blob)     # 非默认路径不加载
        self.assertEqual(kb.search(""), [])
        self.assertEqual(kb.search("，。！"), [])

    def test_search_chinese(self):
        kb = KnowledgeBase(self.root).load()
        hits = kb.search("为什么 U2 要反装", top_k=3)
        self.assertGreaterEqual(len(hits), 2)
        self.assertEqual(hits[0]["source"], "docs/01_design.html")
        self.assertIn("反装", hits[0]["snippet"])
        self.assertEqual(hits[0]["title"], "设计说明")
        self.assertTrue(all(h["score"] > 0 for h in hits))

        hits = kb.search("MONO 与 +5V 间距", top_k=2)
        self.assertEqual(hits[0]["source"], "docs/02_notes.md")
        self.assertIn("MONO", hits[0]["text"])

    def test_search_english_and_mixed(self):
        kb = KnowledgeBase(self.root).load()
        hits = kb.search("ZHIPU_API_KEY 环境变量", top_k=2)
        self.assertEqual(hits[0]["source"], "README.md")
        hits = kb.search("待回货 固件", top_k=2)
        self.assertEqual(hits[0]["source"], "README.md")
        self.assertIn("待回货", hits[0]["text"])
        self.assertEqual(kb.search("完全不存在的量子纠缠词条xyzzy"), [])

    def test_extra_texts_and_min_score(self):
        kb = KnowledgeBase(self.root).load(extra_texts=[("manual/test", "额外的测试文档：SPI 总线需要 10 MHz 时钟。")])
        self.assertIn("manual/test", kb.stats()["files"])
        hits = kb.search("SPI 时钟", top_k=1)
        self.assertEqual(hits[0]["source"], "manual/test")
        hits = kb.search("天线", top_k=10, min_score=1000.0)
        self.assertEqual(hits, [])

    def test_gbk_fallback_decoding(self):
        (self.root / "docs" / "03_gbk.md").write_bytes("# 旧文档\n\nGBK 编码保存的天线匹配说明。\n".encode("gb18030"))
        kb = KnowledgeBase(self.root).load()
        hits = kb.search("天线匹配", top_k=3)
        self.assertTrue(any(h["source"] == "docs/03_gbk.md" for h in hits))

    def test_auto_load_on_first_search(self):
        kb = KnowledgeBase(self.root)
        hits = kb.search("反装")
        self.assertTrue(hits)
        self.assertGreater(kb.stats()["chunks"], 0)


class TestRealProjectDocs(unittest.TestCase):
    """仓库真实文档（README + 6 份 HTML 报告 + 网表 + 手册）的召回冒烟测试。"""

    @classmethod
    def setUpClass(cls):
        cls.kb = KnowledgeBase(REPO).load()
        cls.st = cls.kb.stats()

    def test_sources_loaded(self):
        files = self.st["files"]
        self.assertIn("README.md", files)
        self.assertIn("hardware/NETLIST.txt", files)
        html_docs = [f for f in files if f.startswith("docs/") and f.endswith(".html")]
        self.assertGreaterEqual(len(html_docs), 6)
        self.assertGreater(self.st["chunks"], 50)

    def _top_sources(self, q, k=5):
        hits = self.kb.search(q, top_k=k)
        self.assertTrue(hits, "检索无结果：" + q)
        return hits

    def test_recall_u2_reverse_mount(self):
        hits = self._top_sources("为什么 U2 要反装", 5)
        self.assertTrue(any("反装" in h["text"] for h in hits))

    def test_recall_high_impedance_trace(self):
        hits = self._top_sources("高阻走线 节能 迁移", 5)
        self.assertTrue(any(("高阻" in h["text"] or "走线" in h["text"]) for h in hits))
        self.assertTrue(any(h["source"].startswith(("docs/", "README")) for h in hits))

    def test_recall_mono_spacing(self):
        hits = self._top_sources("MONO 走线 +5V 间距", 5)
        self.assertTrue(any("MONO" in h["text"] and ("间距" in h["text"] or "+5V" in h["text"]) for h in hits))

    def test_recall_honest_status(self):
        hits = self._top_sources("待回货 固件 未开始 未验证", 5)
        self.assertTrue(any("待回货" in h["text"] for h in hits))
        hits = self._top_sources("彩色丝印 封面 题字", 5)
        self.assertTrue(any("丝印" in h["text"] for h in hits))

    def test_snippet_is_short(self):
        for h in self._top_sources("PCB 线宽 过孔 工艺", 3):
            self.assertLessEqual(len(h["snippet"]), 300)
            self.assertNotIn("\n", h["snippet"])


if __name__ == "__main__":
    unittest.main(verbosity=2)

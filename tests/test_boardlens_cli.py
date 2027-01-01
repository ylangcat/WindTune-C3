# -*- coding: utf-8 -*-
"""BoardLens CLI 端到端冒烟测试：以子进程方式运行 `python -m boardlens ...`。

模型路径全部指向本地 MockLLM；不联网、不消耗任何真实额度。
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
TESTS = Path(__file__).resolve().parent
for p in (str(TESTS), str(REPO)):
    if p not in sys.path:
        sys.path.insert(0, p)

from mock_llm_server import MockLLM, chat_payload, review_json  # noqa: E402

KEYS = ("ZHIPU_API_KEY", "DEEPSEEK_API_KEY", "MOONSHOT_API_KEY", "BOARDLENS_API_KEY", "BOARDLENS_OFFLINE",
        "ZHIPU_BASE_URL", "DEEPSEEK_BASE_URL", "MOONSHOT_BASE_URL", "BOARDLENS_BASE_URL",
        "ZHIPU_MODEL", "DEEPSEEK_MODEL", "MOONSHOT_MODEL", "BOARDLENS_MODEL",
        "ZHIPU_TEMPERATURE", "DEEPSEEK_TEMPERATURE", "MOONSHOT_TEMPERATURE", "BOARDLENS_TEMPERATURE")


def run_cli(args, env_extra=None, timeout=120):
    env = {k: v for k, v in os.environ.items() if k not in KEYS}
    env["PYTHONIOENCODING"] = "utf-8"
    if env_extra:
        env.update(env_extra)
    p = subprocess.run([sys.executable, "-X", "utf8", "-m", "boardlens"] + list(args),
                       cwd=str(REPO), env=env, capture_output=True, timeout=timeout)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def open_net_dump():
    return {
        "comps": [], "pours": 0, "strs": [], "objs": [], "attrs": [], "groups": [], "drcTotal": 0,
        "pads": [
            {"id": "p1", "n": "1", "net": "A", "x": 0, "y": 0, "rot": 0, "pad": ["RECT", 40, 40, 0], "hole": None, "layer": 1},
            {"id": "p2", "n": "2", "net": "A", "x": 400, "y": 0, "rot": 0, "pad": ["RECT", 40, 40, 0], "hole": None, "layer": 1},
        ],
        "lines": [{"id": "l1", "net": "A", "layer": 1, "x1": 0, "y1": 0, "x2": 200, "y2": 0, "w": 10}],
        "vias": [],
    }


class TestCli(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.tmpdir = Path(cls.tmp.name)
        cls.mock = MockLLM().start()
        cls.env_both = {"ZHIPU_API_KEY": "zk", "ZHIPU_BASE_URL": cls.mock.url(), "ZHIPU_MODEL": "glm-4.7-flash",
                        "DEEPSEEK_API_KEY": "dk", "DEEPSEEK_BASE_URL": cls.mock.url(), "DEEPSEEK_MODEL": "deepseek-v4-pro"}

    @classmethod
    def tearDownClass(cls):
        cls.mock.stop()
        cls.tmp.cleanup()

    def setUp(self):
        self.mock.requests.clear()
        self.mock.script.clear()
        self.mock.default_callable = None

    # ---------- 基础 ----------
    def test_version_and_help(self):
        code, out, _ = run_cli(["--version"])
        self.assertEqual(code, 0)
        self.assertIn("BoardLens 1.0.0", out)
        code, out, _ = run_cli([])
        self.assertEqual(code, 0)
        for cmd in ("audit", "review", "compare", "ask", "providers", "web", "selftest"):
            self.assertIn(cmd, out)

    def test_audit_files(self):
        j, s, d = self.tmpdir / "audit.json", self.tmpdir / "audit.svg", self.tmpdir / "digest.txt"
        code, out, err = run_cli(["audit", "--quiet", "--json", str(j), "--svg", str(s), "--digest", str(d)])
        self.assertEqual(code, 0, err)
        self.assertEqual(out.strip(), "")
        ev = json.loads(j.read_text(encoding="utf-8"))
        self.assertEqual(ev["summary"]["verdict"], "PASS_WITH_WARNINGS")
        self.assertEqual(ev["summary"]["score"], 97)
        self.assertEqual(ev["stats"]["pads"], 141)
        self.assertTrue(s.read_text(encoding="utf-8").startswith("<svg"))
        digest = d.read_text(encoding="utf-8")
        self.assertIn("BoardLens 本地审计证据", digest)
        self.assertIn("OPEN 0 个", digest)

    def test_audit_human_output_and_board_size(self):
        code, out, err = run_cli(["audit", "--board-size", "98x68", "--json", str(self.tmpdir / "bs.json")])
        self.assertEqual(code, 0, err)
        self.assertIn("判定: PASS_WITH_WARNINGS | 评分: 97/100", out)
        self.assertIn("[pass] 非 GND 网络连通性", out)
        self.assertIn("[warn] DRC Netlist Error", out)
        self.assertIn("[warning/consistency]", out)
        ev = json.loads((self.tmpdir / "bs.json").read_text(encoding="utf-8"))
        self.assertEqual((ev["board"]["width_mm"], ev["board"]["height_mm"], ev["board"]["source"]), (98.0, 68.0, "user"))

    def test_audit_fail_exit_code_and_missing_dump(self):
        bad = self.tmpdir / "open.json"
        bad.write_text(json.dumps(open_net_dump()), encoding="utf-8")
        code, out, _ = run_cli(["audit", "--dump", str(bad)])
        self.assertEqual(code, 1)
        self.assertIn("FAIL", out)
        self.assertIn("存在 OPEN：A", out)
        self.assertIn("[error/connectivity]", out)
        code, out, err = run_cli(["audit", "--dump", str(self.tmpdir / "missing.json")])
        self.assertEqual(code, 2)
        self.assertIn("配置错误", err)
        self.assertIn("找不到 dump", err)
        not_a_dump = self.tmpdir / "not_a_dump.json"
        not_a_dump.write_text("{\"hello\": 1}", encoding="utf-8")
        code, out, err = run_cli(["audit", "--dump", str(not_a_dump)])
        self.assertEqual(code, 2)
        self.assertIn("无法解析 dump 文件", err)
        self.assertNotIn("Traceback", err)

    def test_providers_command(self):
        code, out, err = run_cli(["providers", "--json"])
        self.assertEqual(code, 0, err)
        rows = json.loads(out)
        self.assertEqual([r["provider"] for r in rows], ["zhipu", "deepseek", "moonshot", "custom"])
        self.assertFalse(any(r["configured"] for r in rows))
        code, out, _ = run_cli(["providers"])
        self.assertEqual(code, 0)
        self.assertIn("未配置", out)
        self.assertIn("glm-4.7-flash", out)
        self.assertIn("deepseek-v4-pro", out)
        self.assertIn("kimi-k3.1-pro", out)
        self.assertIn("api.moonshot.cn", out)
        code, out, _ = run_cli(["providers", "--json"], env_extra={"ZHIPU_API_KEY": "zk-secret-value"})
        self.assertNotIn("zk-secret-value", out)
        rows = {r["provider"]: r for r in json.loads(out)}
        self.assertTrue(rows["zhipu"]["configured"])

    # ---------- review / compare ----------
    def test_review_offline_exports(self):
        j, h, m = self.tmpdir / "r.json", self.tmpdir / "r.html", self.tmpdir / "r.md"
        code, out, err = run_cli(["review", "--provider", "offline", "--json", str(j), "--html", str(h), "--md", str(m)])
        self.assertEqual(code, 0, err)
        self.assertIn("模式=offline", out)
        self.assertIn("离线规则评审", out)
        data = json.loads(j.read_text(encoding="utf-8"))
        self.assertEqual(data["review"]["mode"], "offline")
        self.assertEqual(data["evidence"]["summary"]["verdict"], "PASS_WITH_WARNINGS")
        self.assertNotIn("zk", json.dumps(data["review"]))  # 不含任何密钥
        html = h.read_text(encoding="utf-8")
        self.assertTrue(html.startswith("<!DOCTYPE html>"))
        self.assertIn("BoardLens 评审报告", html)
        self.assertIn("drc.netlist", html)
        self.assertIn("<svg", html)
        md = m.read_text(encoding="utf-8")
        self.assertTrue(md.startswith("# dump10.json · BoardLens 评审报告"))
        self.assertIn("## 本地检查项", md)
        self.assertIn("## 模型评审（模式：offline）", md)
        self.assertEqual(self.mock.requests, [])

    def test_review_requires_key_for_explicit_provider(self):
        code, out, err = run_cli(["review", "--provider", "zhipu"])
        self.assertEqual(code, 2)
        self.assertIn("配置错误", err)
        self.assertIn("ZHIPU_API_KEY", err)
        self.assertEqual(self.mock.requests, [])

    def test_compare_multi_model_with_mock(self):
        def responder(body, path):
            model = body.get("model", "")
            risk = "medium" if "glm" in model else "low"
            content = review_json(risk=risk)
            return 200, chat_payload(content=content, model=model, reasoning="思考过程" if "glm" in model else None)
        self.mock.default_callable = responder
        j = self.tmpdir / "cmp.json"
        code, out, err = run_cli(["compare", "--json", str(j)], env_extra=self.env_both)
        self.assertEqual(code, 0, err + out)
        self.assertIn("模式=multi", out)
        self.assertIn("zhipu / glm-4.7-flash", out)
        self.assertIn("deepseek / deepseek-v4-pro", out)
        self.assertIn("2 个模型参与评审", out)
        data = json.loads(j.read_text(encoding="utf-8"))
        rv = data["review"]
        self.assertEqual(rv["mode"], "multi")
        self.assertEqual([r["provider"] for r in rv["results"]], ["zhipu", "deepseek"])
        self.assertEqual(rv["consensus"]["models"], 2)
        self.assertEqual(rv["consensus"]["shared_categories"], ["consistency", "dfm"])
        self.assertEqual(rv["consensus"]["agreement_ratio"], 1.0)
        self.assertEqual(len(self.mock.requests), 2)
        self.assertEqual(self.mock.requests[0]["headers"]["authorization"], "Bearer zk")
        self.assertEqual(self.mock.requests[1]["headers"]["authorization"], "Bearer dk")

    def test_compare_single_configured(self):
        env = {"DEEPSEEK_API_KEY": "dk", "DEEPSEEK_BASE_URL": self.mock.url()}
        j = self.tmpdir / "cmp1.json"
        code, out, err = run_cli(["compare", "--json", str(j)], env_extra=env)
        self.assertEqual(code, 0, err)
        rv = json.loads(j.read_text(encoding="utf-8"))["review"]
        self.assertEqual(rv["mode"], "single")
        self.assertEqual(rv["results"][0]["provider"], "deepseek")
        self.assertEqual(self.mock.requests[-1]["body"]["model"], "deepseek-v4-pro")

    def test_partial_failure_exit_zero(self):
        def responder(body, path):
            if "deepseek" in body.get("model", ""):
                return 402, {"error": {"message": "Insufficient Balance", "type": "unknown_error"}}
            return 200, chat_payload(content=review_json(risk="medium"), model=body.get("model", ""))
        self.mock.default_callable = responder
        j = self.tmpdir / "partial.json"
        code, out, err = run_cli(["review", "--provider", "all", "--json", str(j)], env_extra=self.env_both)
        self.assertEqual(code, 0, err)
        self.assertIn("余额不足", out)
        rv = json.loads(j.read_text(encoding="utf-8"))["review"]
        self.assertEqual([r["provider"] for r in rv["results"]], ["zhipu"])
        self.assertEqual(rv["errors"][0]["status"], 402)

    def test_all_models_failed_exit_three(self):
        self.mock.default_callable = lambda body, path: (402, {"error": {"message": "Insufficient Balance"}})
        j = self.tmpdir / "failed.json"
        code, out, err = run_cli(["review", "--provider", "all", "--json", str(j)], env_extra=self.env_both)
        self.assertEqual(code, 3, out + err)
        self.assertIn("余额不足", out)
        rv = json.loads(j.read_text(encoding="utf-8"))["review"]
        self.assertEqual(len(rv["errors"]), 2)
        self.assertEqual([r["provider"] for r in rv["results"]], ["offline"])

    def test_offline_env_override(self):
        env = dict(self.env_both, BOARDLENS_OFFLINE="1")
        j = self.tmpdir / "forced_offline.json"
        code, out, err = run_cli(["review", "--provider", "zhipu", "--json", str(j)], env_extra=env)
        self.assertEqual(code, 0, err)
        self.assertIn("模式=offline", out)
        self.assertEqual(json.loads(j.read_text(encoding="utf-8"))["review"]["mode"], "offline")
        self.assertEqual(self.mock.requests, [])

    def test_model_override_flag(self):
        self.mock.default_callable = lambda body, path: (200, chat_payload(content=review_json(), model=body.get("model", "")))
        code, out, err = run_cli(["review", "--provider", "zhipu", "--model", "glm-5.2", "--max-tokens", "3000",
                                  "--no-context"], env_extra=self.env_both)
        self.assertEqual(code, 0, err)
        self.assertEqual(self.mock.requests[-1]["body"]["model"], "glm-5.2")
        self.assertEqual(self.mock.requests[-1]["body"]["max_tokens"], 3000)
        self.assertNotIn("项目文档摘录", self.mock.requests[-1]["body"]["messages"][1]["content"])

    # ---------- ask ----------
    def test_ask_env_offline(self):
        env = dict(self.env_both, BOARDLENS_OFFLINE="1")
        code, out, err = run_cli(["ask", "为什么 U2 要反装？", "--provider", "zhipu"], env_extra=env)
        self.assertEqual(code, 0, out + err)
        self.assertIn("离线检索", out)
        self.assertIn("出处:", out)
        self.assertEqual(self.mock.requests, [])

    def test_ask_offline(self):
        j = self.tmpdir / "ask.json"
        code, out, err = run_cli(["ask", "为什么 U2 要反装？", "--offline", "--json", str(j)])
        self.assertEqual(code, 0, err)
        self.assertIn("离线检索", out)
        self.assertIn("README.md", out)
        data = json.loads(j.read_text(encoding="utf-8"))
        self.assertEqual(data["mode"], "offline")
        self.assertGreater(data["retrieved"], 0)

    def test_ask_online_with_mock(self):
        self.mock.script.append((200, chat_payload(content="U2 反装是为了让天线朝向板边 [1]。", model="glm-4.7-flash")))
        code, out, err = run_cli(["ask", "为什么 U2 要反装？", "--provider", "zhipu"], env_extra=self.env_both)
        self.assertEqual(code, 0, err)
        self.assertIn("在线 · 智谱 BigModel (GLM) / glm-4.7-flash", out)
        self.assertIn("U2 反装是为了让天线朝向板边 [1]。", out)
        self.assertIn("出处:", out)
        # 模型失败时降级为检索结果，退出码 3
        self.mock.script.append((402, {"error": {"message": "Insufficient Balance"}}))
        code, out, err = run_cli(["ask", "为什么 U2 要反装？", "--provider", "deepseek"], env_extra=self.env_both)
        self.assertEqual(code, 3)
        self.assertIn("余额不足", out)
        self.assertIn("离线检索模式", out)

    def test_ask_provider_without_key(self):
        code, out, err = run_cli(["ask", "测试", "--provider", "deepseek"])
        self.assertEqual(code, 2)
        self.assertIn("配置错误", err)

    # ---------- selftest ----------
    def test_selftest(self):
        code, out, err = run_cli(["selftest"])
        self.assertEqual(code, 0, out + err)
        self.assertIn("合计：11/11 通过", out)
        self.assertIn("改板差异对比", out)
        self.assertNotIn("[FAIL]", out)
        code, out, _ = run_cli(["selftest", "--dump", str(self.tmpdir / "missing.json")])
        self.assertEqual(code, 1)
        self.assertIn("[FAIL]", out)
        self.assertNotIn("[PASS]", out)


if __name__ == "__main__":
    unittest.main(verbosity=2)

# -*- coding: utf-8 -*-
"""BoardLens 多模型评审测试（本地 Mock，覆盖智谱 + DeepSeek 兼容路径、共识、降级与容错）。"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
TESTS = Path(__file__).resolve().parent
for p in (str(REPO), str(TESTS)):
    if p not in sys.path:
        sys.path.insert(0, p)

from boardlens.core.audit import audit, load_dump  # noqa: E402
from boardlens.llm.config import ConfigError  # noqa: E402
from boardlens.llm.review import (  # noqa: E402
    ask, build_consensus, extract_json_object, normalize_review, offline_review,
    parse_review, run_review,
)
from mock_llm_server import MockLLM, chat_payload, review_json  # noqa: E402

ACTIONS = ["同步原理图/BOM 中 U2 型号后重新导入并复验", "回货后按上电顺序完成实测"]
ZHIPU_FINDINGS = [
    {"severity": "warning", "category": "consistency", "title": "Netlist Error 1 条",
     "evidence": "drcTotal=1，Netlist Error=1", "suggestion": "同步原理图"},
    {"severity": "info", "category": "dfm", "title": "单焊盘网络 4 个", "evidence": "SPK_L+ 等", "suggestion": "确认端子连接"},
]
DEEPSEEK_FINDINGS = [
    {"severity": "info", "category": "consistency", "title": "原理图与 PCB 可能不同步",
     "evidence": "Netlist Error=1", "suggestion": "同步 U2 型号"},
    {"severity": "info", "category": "process", "title": "最小线宽余量充足", "evidence": "0.250 mm ≥ 0.127 mm", "suggestion": "保持"},
]


def zhipu_responder(body, path):
    model = body.get("model", "")
    content = "```json\n" + review_json(summary="智谱：可制造，需同步原理图。", risk="medium",
                                      findings=ZHIPU_FINDINGS, actions=ACTIONS) + "\n```"
    return 200, chat_payload(content=content, reasoning="先读证据包，再核对 DRC 与工艺……", model=model,
                             usage={"prompt_tokens": 1200, "completion_tokens": 180, "total_tokens": 1380})


def deepseek_responder(body, path):
    model = body.get("model", "")
    content = "评审结果如下：\n" + review_json(
        summary="DeepSeek：设计与工艺数据一致，但原理图未同步。", risk="low",
        findings=DEEPSEEK_FINDINGS, actions=["同步原理图/BOM 中 U2 型号后重新导入并复验", "补充温度循环测试"]) + "\n以上。"
    return 200, chat_payload(content=content, model=model,
                             usage={"prompt_tokens": 1100, "completion_tokens": 150, "total_tokens": 1250})


def dispatch(body, path):
    model = body.get("model", "")
    return zhipu_responder(body, path) if "glm" in model or "zhipu" in model else deepseek_responder(body, path)


class TestJsonExtraction(unittest.TestCase):
    def test_extract_variants(self):
        self.assertEqual(extract_json_object('```json\n{"a": 1}\n```'), {"a": 1})
        self.assertEqual(extract_json_object('```\n{"a": 2}\n```'), {"a": 2})
        self.assertEqual(extract_json_object('前缀 {"a": "含 } 与 { 的字符串", "b": [1, {"c": 2}]} 后缀'),
                         {"a": "含 } 与 { 的字符串", "b": [1, {"c": 2}]})
        self.assertEqual(extract_json_object('转义 \\" 引号：{"a": "x\\"}"} 尾'), {"a": 'x"}'})
        self.assertEqual(extract_json_object('先 {"first": 1} 再 {"second": 2}'), {"first": 1})
        self.assertEqual(extract_json_object('坏对象 {"broken": } 好对象 {"ok": true}'), {"ok": True})
        self.assertIsNone(extract_json_object("没有任何 JSON"))
        self.assertIsNone(extract_json_object("[1, 2, 3]"))
        self.assertIsNone(extract_json_object(""))
        self.assertIsNone(extract_json_object(None))
        self.assertIsNone(extract_json_object("{未闭合"))

    def test_normalize_defaults(self):
        n = normalize_review({"risk_level": "SEVERE", "findings": [
            {"severity": "info", "category": "dfm", "title": "低"},
            {"severity": "fatal", "category": "weird", "title": "高", "evidence": ["e1", "e2"]},
            "not-a-dict", {}, None,
        ], "next_actions": "第一条\n第二条\n", "summary": None})
        self.assertEqual(n["risk_level"], "medium")
        self.assertEqual([f["title"] for f in n["findings"]], ["低", "高"])  # 非法 severity 归为 info，同级保持原顺序
        self.assertEqual([f["severity"] for f in n["findings"]], ["info", "info"])
        self.assertEqual(n["findings"][1]["category"], "other")
        self.assertEqual(n["findings"][1]["evidence"], "e1；e2")
        self.assertEqual(n["next_actions"], ["第一条", "第二条"])
        self.assertEqual(n["summary"], "")
        n2 = normalize_review(None)
        self.assertEqual((n2["risk_level"], n2["findings"], n2["next_actions"]), ("medium", [], []))
        n3 = normalize_review({"findings": [{"severity": "error", "category": "drc", "title": "e"},
                                            {"severity": "warning", "category": "drc", "title": "w"}]})
        self.assertEqual([f["severity"] for f in n3["findings"]], ["error", "warning"])

    def test_parse_review_failure_keeps_raw(self):
        r = parse_review("模型开始胡说八道，没有 JSON", provider="zhipu", model="glm-4.7-flash")
        self.assertTrue(r["parse_error"])
        self.assertEqual(r["raw_text"], "模型开始胡说八道，没有 JSON")
        self.assertEqual(r["risk_level"], "unknown")
        self.assertEqual((r["provider"], r["model"]), ("zhipu", "glm-4.7-flash"))
        ok = parse_review('```json\n{"summary": "s", "risk_level": "high", "findings": [], "next_actions": []}\n```',
                          provider="deepseek", model="deepseek-v4-pro")
        self.assertFalse(ok["parse_error"])
        self.assertEqual((ok["summary"], ok["risk_level"]), ("s", "high"))


class TestConsensusUnit(unittest.TestCase):
    @staticmethod
    def _res(provider, risk, findings, actions=()):
        return {"provider": provider, "label": provider, "model": provider + "-m", "ok": True,
                "risk_level": risk, "findings": findings, "next_actions": list(actions),
                "usage": {"total_tokens": 10}, "latency_ms": 5, "parse_error": False}

    def test_two_models_agree_and_merge_actions(self):
        a = self._res("zhipu", "medium", [
            {"severity": "warning", "category": "consistency", "title": "a"},
            {"severity": "info", "category": "dfm", "title": "b"}], ["同步 原理图", "  "])
        b = self._res("deepseek", "low", [
            {"severity": "info", "category": "consistency", "title": "c"},
            {"severity": "warning", "category": "drc", "title": "d"}], ["同步原理图", "复验 DRC"])
        cons = build_consensus([a, b])
        self.assertEqual(cons["models"], 2)
        self.assertEqual(cons["shared_categories"], ["consistency"])
        self.assertAlmostEqual(cons["agreement_ratio"], 0.33, places=2)  # 3 个类别中 1 个一致，取两位小数
        self.assertEqual(cons["risk_level"], "medium")
        cats = {c["category"]: c for c in cons["categories"]}
        self.assertTrue(cats["consistency"]["agreed"])
        self.assertEqual(cats["consistency"]["providers"], ["zhipu", "deepseek"])
        self.assertEqual(cats["consistency"]["max_severity"], "warning")
        self.assertFalse(cats["dfm"]["agreed"])
        self.assertEqual(cats["drc"]["max_severity"], "warning")
        self.assertEqual(cons["consensus_actions"][0]["text"], "同步 原理图")
        self.assertEqual(cons["consensus_actions"][0]["count"], 2)
        self.assertEqual(cons["consensus_actions"][1]["providers"], ["deepseek"])
        self.assertIn("2 个模型参与评审", cons["summary"])
        self.assertEqual(len(cons["comparison"]), 2)

    def test_same_category_twice_counts_once_per_provider(self):
        a = self._res("zhipu", "high", [
            {"severity": "info", "category": "dfm", "title": "1"},
            {"severity": "error", "category": "dfm", "title": "2"}])
        b = self._res("deepseek", "low", [{"severity": "info", "category": "dfm", "title": "3"}])
        cons = build_consensus([a, b])
        cat = cons["categories"][0]
        self.assertEqual(cat["providers"], ["zhipu", "deepseek"])
        self.assertEqual(cat["counts"], {"zhipu": 2, "deepseek": 1})
        self.assertEqual(cat["max_severity"], "error")
        self.assertEqual(cons["consensus_actions"], [])
        self.assertEqual(cons["risk_level"], "high")

    def test_single_and_parse_error_summary(self):
        only = self._res("zhipu", "unknown", [])
        only["parse_error"] = True
        cons = build_consensus([only])
        self.assertIsNone(cons["agreement_ratio"])
        self.assertIn("单模型评审", cons["summary"])
        self.assertTrue(cons["any_parse_error"])
        empty = build_consensus([])
        self.assertEqual(empty["models"], 0)
        self.assertIn("没有可用", empty["summary"])
        off = offline_review({"summary": {"errors": 0, "warnings": 0, "score": 100, "verdict": "PASS"},
                              "issues": []})
        self.assertEqual(off["risk_level"], "low")
        self.assertEqual(off["provider"], "offline")


class TestRunReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mock = MockLLM().start()
        d, meta = load_dump(REPO / "data" / "dump10.json")
        cls.evidence = audit(d, meta["name"], meta)
        cls.tmp = tempfile.TemporaryDirectory()
        cls.empty_root = Path(cls.tmp.name)  # 空目录：不加载项目文档，专注模型路径
        cls.env_both = {
            "ZHIPU_API_KEY": "zk-test", "ZHIPU_BASE_URL": cls.mock.url(), "ZHIPU_MODEL": "glm-4.7-flash",
            "DEEPSEEK_API_KEY": "dk-test", "DEEPSEEK_BASE_URL": cls.mock.url(), "DEEPSEEK_MODEL": "deepseek-v4-pro",
        }

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()
        cls.mock.stop()

    def setUp(self):
        self.mock.requests.clear()
        self.mock.script.clear()
        self.mock.default_callable = dispatch

    def _review(self, provider="auto", env=None, **kw):
        kw.setdefault("root", self.empty_root)
        kw.setdefault("load_dotenv", False)
        kw.setdefault("include_context", False)
        return run_review(self.evidence, provider=provider, environ=self.env_both if env is None else env, **kw)

    # ---------- 离线 / 自动降级 ----------
    def test_offline_mode_sends_no_request(self):
        b = self._review("offline")
        self.assertEqual(b["mode"], "offline")
        self.assertEqual(b["errors"], [])
        self.assertEqual(b["results"][0]["provider"], "offline")
        self.assertEqual(b["consensus"]["models"], 1)
        self.assertEqual(self.mock.requests, [])

    def test_auto_without_keys_falls_back_to_offline(self):
        b = self._review("auto", env={})
        self.assertEqual(b["mode"], "offline(auto)")
        self.assertEqual(b["results"][0]["provider"], "offline")
        self.assertEqual(self.mock.requests, [])

    def test_offline_review_matches_evidence(self):
        r = offline_review(self.evidence)
        self.assertEqual(r["risk_level"], "medium")
        self.assertEqual(len(r["findings"]), 3)
        self.assertEqual(r["findings"][0]["severity"], "warning")
        self.assertEqual(r["findings"][0]["category"], "consistency")
        self.assertLessEqual(len(r["next_actions"]), 5)
        self.assertEqual(len(r["next_actions"]), len(set(r["next_actions"])))
        bad = {"summary": {"errors": 2, "warnings": 0, "score": 40, "verdict": "FAIL"},
               "issues": [{"severity": "error", "category": "connectivity", "title": "OPEN",
                           "detail": "d", "suggestion": "补线"}]}
        self.assertEqual(offline_review(bad)["risk_level"], "high")

    # ---------- 单模型 ----------
    def test_single_zhipu(self):
        b = self._review("zhipu")
        self.assertEqual(b["mode"], "single")
        self.assertEqual(b["errors"], [])
        r = b["results"][0]
        self.assertEqual((r["provider"], r["model"], r["label"]), ("zhipu", "glm-4.7-flash", "智谱 BigModel (GLM)"))
        self.assertFalse(r["parse_error"])
        self.assertEqual(r["risk_level"], "medium")
        self.assertEqual(len(r["findings"]), 2)
        self.assertGreater(r["reasoning_chars"], 0)
        self.assertEqual(r["usage"]["total_tokens"], 1380)
        self.assertEqual(b["consensus"]["models"], 1)
        # 校验请求内容
        req = self.mock.requests[-1]
        self.assertEqual(req["headers"]["authorization"], "Bearer zk-test")
        self.assertEqual(req["body"]["model"], "glm-4.7-flash")
        self.assertEqual(req["body"]["max_tokens"], 8192)
        self.assertFalse(req["body"]["stream"])
        sys_msg, user_msg = req["body"]["messages"]
        self.assertEqual(sys_msg["role"], "system")
        self.assertIn("PCB 设计评审专家", sys_msg["content"])
        self.assertIn("BoardLens 本地审计证据", user_msg["content"])
        self.assertIn("Netlist Error", user_msg["content"])
        self.assertNotIn("项目文档摘录", user_msg["content"])

    def test_model_override_and_max_tokens(self):
        b = self._review("zhipu", model="glm-4.6", max_tokens=2048)
        self.assertEqual(self.mock.requests[-1]["body"]["model"], "glm-4.6")
        self.assertEqual(self.mock.requests[-1]["body"]["max_tokens"], 2048)
        self.assertEqual(b["results"][0]["model"], "glm-4.6")

    def test_single_without_key_raises_config_error(self):
        with self.assertRaises(ConfigError) as cm:
            self._review("zhipu", env={})
        self.assertIn("ZHIPU_API_KEY", str(cm.exception))
        self.assertEqual(self.mock.requests, [])

    def test_context_excerpts_included_when_enabled(self):
        b = run_review(self.evidence, provider="zhipu", environ=self.env_both, root=REPO,
                       load_dotenv=False, include_context=True)
        self.assertEqual(b["mode"], "single")
        user_msg = self.mock.requests[-1]["body"]["messages"][1]["content"]
        self.assertIn("项目文档摘录", user_msg)
        self.assertIn("README.md", user_msg)

    # ---------- 多模型 ----------
    def test_multi_model_auto_consensus(self):
        b = self._review("auto")
        self.assertEqual(b["mode"], "multi")
        self.assertEqual([r["provider"] for r in b["results"]], ["zhipu", "deepseek"])
        self.assertEqual(b["results"][1]["model"], "deepseek-v4-pro")
        self.assertEqual(self.mock.requests[0]["headers"]["authorization"], "Bearer zk-test")
        self.assertEqual(self.mock.requests[1]["headers"]["authorization"], "Bearer dk-test")
        cons = b["consensus"]
        self.assertEqual(cons["models"], 2)
        self.assertEqual([m["provider"] for m in cons["model_list"]], ["zhipu", "deepseek"])
        self.assertEqual(cons["shared_categories"], ["consistency"])
        self.assertAlmostEqual(cons["agreement_ratio"], 0.33, places=2)  # 3 个类别：consistency / dfm / process
        self.assertEqual(cons["risk_level"], "medium")
        top = cons["consensus_actions"][0]
        self.assertEqual(top["count"], 2)
        self.assertEqual(top["providers"], ["zhipu", "deepseek"])
        self.assertIn("同步原理图/BOM 中 U2 型号后重新导入并复验", top["text"])
        self.assertIn("2 个模型参与评审", cons["summary"])
        self.assertEqual([c["provider"] for c in cons["comparison"]], ["zhipu", "deepseek"])
        self.assertEqual(cons["comparison"][1]["total_tokens"], 1250)

    def test_multi_model_explicit_list_with_missing_key(self):
        env = dict(self.env_both)
        env.pop("DEEPSEEK_API_KEY")
        b = self._review("zhipu,deepseek", env=env)
        self.assertEqual(b["mode"], "single")
        self.assertEqual([r["provider"] for r in b["results"]], ["zhipu"])
        self.assertEqual(len(b["errors"]), 1)
        self.assertEqual(b["errors"][0]["provider"], "deepseek")
        self.assertIn("未配置", b["errors"][0]["message"])
        self.assertIn("DEEPSEEK_API_KEY", b["errors"][0]["message"])
        self.assertEqual(len(self.mock.requests), 1)

    def test_all_only_configured(self):
        env = {"DEEPSEEK_API_KEY": "dk-test", "DEEPSEEK_BASE_URL": self.mock.url()}
        b = self._review("all", env=env)
        self.assertEqual(b["mode"], "single")
        self.assertEqual([r["provider"] for r in b["results"]], ["deepseek"])
        self.assertEqual(self.mock.requests[-1]["body"]["model"], "deepseek-v4-pro")

    def test_one_model_garbage_reply(self):
        def responder(body, path):
            if "glm" in body.get("model", ""):
                return 200, chat_payload(content="抱歉，我无法输出 JSON。", model=body["model"])
            return deepseek_responder(body, path)
        self.mock.default_callable = responder
        b = self._review("all")
        self.assertEqual(b["mode"], "multi")
        bad = [r for r in b["results"] if r["provider"] == "zhipu"][0]
        self.assertTrue(bad["parse_error"])
        self.assertEqual(bad["raw_text"], "抱歉，我无法输出 JSON。")
        self.assertTrue(b["consensus"]["any_parse_error"])
        self.assertIn("未解析", b["consensus"]["summary"])
        self.assertEqual(b["consensus"]["models"], 2)

    def test_one_model_402_other_succeeds(self):
        def responder(body, path):
            if "deepseek" in body.get("model", ""):
                return 402, {"error": {"message": "Insufficient Balance", "type": "unknown_error"}}
            return zhipu_responder(body, path)
        self.mock.default_callable = responder
        b = self._review("all")
        self.assertEqual(b["mode"], "multi")
        self.assertEqual([r["provider"] for r in b["results"]], ["zhipu"])
        self.assertEqual(len(b["errors"]), 1)
        self.assertEqual(b["errors"][0]["status"], 402)
        self.assertIn("余额不足", b["errors"][0]["message"])
        self.assertEqual(len(self.mock.requests), 2)  # 402 不重试

    def test_all_models_fail_returns_offline_fallback(self):
        self.mock.default_callable = lambda body, path: (402, {"error": {"message": "Insufficient Balance"}})
        b = self._review("all")
        self.assertEqual(len(b["errors"]), 2)
        self.assertEqual([r["provider"] for r in b["results"]], ["offline"])
        self.assertEqual(b["consensus"]["models"], 1)
        self.assertIn("离线规则评审", b["consensus"]["summary"])

    def test_custom_provider_via_env(self):
        env = {"BOARDLENS_API_KEY": "ck", "BOARDLENS_BASE_URL": self.mock.url(), "BOARDLENS_MODEL": "qwen-local"}
        self.mock.default_callable = zhipu_responder
        b = self._review("auto", env=env)
        self.assertEqual(b["mode"], "single")
        self.assertEqual(b["results"][0]["provider"], "custom")
        self.assertEqual(self.mock.requests[-1]["body"]["model"], "qwen-local")
        self.assertEqual(self.mock.requests[-1]["headers"]["authorization"], "Bearer ck")
        self.assertEqual(b["results"][0]["label"], "自定义 OpenAI 兼容端点")
        self.assertEqual(self.mock.requests[-1]["body"]["temperature"], 0.2)

    def test_moonshot_provider_uses_temperature_one(self):
        # Kimi K3 系列只接受 temperature=1：moonshot 内置默认即 1.0，无需调用方显式指定
        env = {"MOONSHOT_API_KEY": "mk-test", "MOONSHOT_BASE_URL": self.mock.url(),
               "MOONSHOT_MODEL": "kimi-k3.1-pro"}
        b = self._review("moonshot", env=env)
        self.assertEqual(b["mode"], "single")
        self.assertEqual(b["errors"], [])
        r = b["results"][0]
        self.assertEqual((r["provider"], r["model"], r["label"]), ("moonshot", "kimi-k3.1-pro", "月之暗面 Kimi (Moonshot)"))
        self.assertEqual(r["risk_level"], "low")
        req = self.mock.requests[-1]
        self.assertEqual(req["body"]["temperature"], 1.0)
        self.assertEqual(req["body"]["model"], "kimi-k3.1-pro")
        self.assertEqual(req["headers"]["authorization"], "Bearer mk-test")

    def test_truncated_reply_is_reported_with_hint(self):
        # finish_reason=length：推理模型思考过程耗尽 max_tokens，正文被截断 → 明确提示调大 --max-tokens
        self.mock.script.append((200, chat_payload(content='{"summary": "写到一半被截断',
                                                   model="deepseek-v4-pro", finish_reason="length")))
        b = self._review("deepseek")
        r = b["results"][0]
        self.assertTrue(r["parse_error"])
        self.assertTrue(r.get("truncated"))
        self.assertIn("max_tokens", r["summary"])
        self.assertIn("截断", r["summary"])

    def test_review_default_max_tokens_is_8192(self):
        # 默认 8192：DeepSeek v4 / Kimi K3 的思考 token 计入 max_tokens，4096 会被截断
        self._review("zhipu")
        self.assertEqual(self.mock.requests[-1]["body"]["max_tokens"], 8192)

    def test_moonshot_temperature_env_override(self):
        env = {"MOONSHOT_API_KEY": "mk-test", "MOONSHOT_BASE_URL": self.mock.url(),
               "MOONSHOT_TEMPERATURE": "0.6"}
        self._review("moonshot", env=env)
        self.assertEqual(self.mock.requests[-1]["body"]["temperature"], 0.6)

    def test_three_model_consensus_with_moonshot(self):
        # zhipu + deepseek + moonshot 三模型同时配置时，auto / all 均按固定顺序参与并生成三方共识
        env = dict(self.env_both)
        env.update({"MOONSHOT_API_KEY": "mk-test", "MOONSHOT_BASE_URL": self.mock.url(),
                    "MOONSHOT_MODEL": "kimi-k3.1-pro"})
        b = self._review("auto", env=env)
        self.assertEqual(b["mode"], "multi")
        self.assertEqual([r["provider"] for r in b["results"]], ["zhipu", "deepseek", "moonshot"])
        self.assertEqual(len(b["errors"]), 0)
        cons = b["consensus"]
        self.assertEqual(cons["models"], 3)
        self.assertEqual([m["provider"] for m in cons["model_list"]], ["zhipu", "deepseek", "moonshot"])
        temps = {req["body"]["model"]: req["body"]["temperature"] for req in self.mock.requests}
        self.assertEqual(temps["kimi-k3.1-pro"], 1.0)
        self.assertEqual(temps["glm-4.7-flash"], 0.2)
        self.assertEqual(temps["deepseek-v4-pro"], 0.2)
        # moonshot 在 mock 里走 deepseek 响应（consistency + process），与另两家在 consistency 上达成一致
        self.assertIn("consistency", cons["shared_categories"])
        self.assertEqual(cons["categories"][0]["agree_count"], 3)
        self.assertEqual(cons["categories"][0]["providers"], ["zhipu", "deepseek", "moonshot"])


class TestAsk(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mock = MockLLM().start()
        cls.tmp = tempfile.TemporaryDirectory()

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()
        cls.mock.stop()

    def setUp(self):
        self.mock.requests.clear()
        self.mock.script.clear()

    def test_offline_retrieval(self):
        r = ask("为什么 U2 要反装", provider="offline", root=REPO)
        self.assertEqual(r["mode"], "offline")
        self.assertIn("离线检索模式", r["answer"])
        self.assertGreater(r["retrieved"], 0)
        self.assertTrue(r["sources"])
        for s in r["sources"]:
            self.assertTrue({"n", "source", "title", "score", "snippet"} <= set(s))

    def test_auto_without_keys_is_offline(self):
        r = ask("MONO 走线与 +5V 间距", provider="auto", root=REPO, environ={}, load_dotenv=False)
        self.assertEqual(r["mode"], "offline(auto)")
        self.assertEqual(r["provider"], "offline")
        self.assertGreater(r["retrieved"], 0)

    def test_online_with_mock_model(self):
        self.mock.script.append((200, chat_payload(content="U2 反装是为了让天线朝外，减少遮挡 [1][2]。",
                                                   model="glm-4.7-flash",
                                                   usage={"prompt_tokens": 500, "completion_tokens": 30, "total_tokens": 530})))
        env = {"ZHIPU_API_KEY": "zk", "ZHIPU_BASE_URL": self.mock.url()}
        r = ask("为什么 U2 要反装？", provider="zhipu", root=REPO, environ=env, load_dotenv=False)
        self.assertEqual(r["mode"], "online")
        self.assertEqual(r["model"], "glm-4.7-flash")
        self.assertIn("[1]", r["answer"])
        self.assertEqual(r["usage"]["total_tokens"], 530)
        self.assertEqual(r["retrieved"], len(r["sources"]))
        sys_msg, user_msg = self.mock.requests[-1]["body"]["messages"]
        self.assertIn("项目文档问答助手", sys_msg["content"])
        self.assertIn("[1] 来源：", user_msg["content"])
        self.assertIn("为什么 U2 要反装？", user_msg["content"])
        self.assertLessEqual(self.mock.requests[-1]["body"]["max_tokens"], 2048)

    def test_online_moonshot_uses_temperature_one(self):
        self.mock.script.append((200, chat_payload(content="依据文档 [1]，U2 反装是为了天线朝外。",
                                                   model="kimi-k3.1-pro")))
        env = {"MOONSHOT_API_KEY": "mk", "MOONSHOT_BASE_URL": self.mock.url(),
               "MOONSHOT_MODEL": "kimi-k3.1-pro"}
        r = ask("为什么 U2 要反装？", provider="moonshot", root=REPO, environ=env, load_dotenv=False)
        self.assertEqual(r["mode"], "online")
        self.assertEqual(r["model"], "kimi-k3.1-pro")
        self.assertEqual(self.mock.requests[-1]["body"]["temperature"], 1.0)
        self.assertEqual(self.mock.requests[-1]["body"]["model"], "kimi-k3.1-pro")

    def test_online_failure_falls_back_to_retrieval(self):
        self.mock.script.append((402, {"error": {"message": "Insufficient Balance"}}))
        env = {"DEEPSEEK_API_KEY": "dk", "DEEPSEEK_BASE_URL": self.mock.url()}
        r = ask("高阻走线优化了多少", provider="deepseek", root=REPO, environ=env, load_dotenv=False)
        self.assertEqual(r["mode"], "error")
        self.assertEqual(r["status"], 402)
        self.assertIn("余额不足", r["error"])
        self.assertIn("离线检索模式", r["answer"])
        self.assertGreater(r["retrieved"], 0)

    def test_unconfigured_provider_raises(self):
        with self.assertRaises(ConfigError):
            ask("x", provider="deepseek", root=REPO, environ={}, load_dotenv=False)


if __name__ == "__main__":
    unittest.main(verbosity=2)

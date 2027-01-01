# -*- coding: utf-8 -*-
"""BoardLens Web 工作台测试：真实启动 http.server（127.0.0.1 随机端口），走 HTTP 接口。

模型调用使用本地 MockLLM；断言不依赖外网、不消耗额度。
"""
import json
import os
import sys
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[1]
TESTS = Path(__file__).resolve().parent
for p in (str(REPO), str(TESTS)):
    if p not in sys.path:
        sys.path.insert(0, p)

from boardlens.web.server import make_server  # noqa: E402
from mock_llm_server import MockLLM, chat_payload, review_json  # noqa: E402

DUMP10 = REPO / "data" / "dump10.json"
NO_KEYS = {"ZHIPU_API_KEY", "DEEPSEEK_API_KEY", "MOONSHOT_API_KEY", "BOARDLENS_API_KEY",
           "ZHIPU_TEMPERATURE", "DEEPSEEK_TEMPERATURE", "MOONSHOT_TEMPERATURE", "BOARDLENS_TEMPERATURE"}


def clean_env(**extra):
    env = {k: v for k, v in os.environ.items() if k not in NO_KEYS}
    env.update(extra)
    return env


class TestWebServer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.httpd = make_server("127.0.0.1", 0, dump_path=str(DUMP10), root=str(REPO), title="WindTune C3")
        cls.port = cls.httpd.server_address[1]
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()
        cls.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        cls.mock = MockLLM().start()

    @classmethod
    def tearDownClass(cls):
        cls.mock.stop()
        cls.httpd.shutdown()
        cls.httpd.server_close()
        cls.thread.join(timeout=5)

    def setUp(self):
        self.mock.requests.clear()
        self.mock.script.clear()
        self.mock.default_callable = None

    def request(self, method, path, body=None, raw=None, headers=None):
        url = "http://127.0.0.1:%d%s" % (self.port, path)
        data = raw
        hdrs = dict(headers or {})
        if body is not None:
            data = json.dumps(body).encode("utf-8")
            hdrs.setdefault("Content-Type", "application/json")
        req = urllib.request.Request(url, data=data, headers=hdrs, method=method)
        try:
            with self.opener.open(req, timeout=60) as r:
                return r.status, dict(r.headers), r.read()
        except urllib.error.HTTPError as e:
            return e.code, dict(e.headers), e.read()

    def json_req(self, method, path, body=None, **kw):
        status, headers, raw = self.request(method, path, body=body, **kw)
        return status, headers, json.loads(raw.decode("utf-8"))

    # ---------- 页面与静态 ----------
    def test_index_page(self):
        status, headers, raw = self.request("GET", "/")
        self.assertEqual(status, 200)
        self.assertIn("text/html", headers["Content-Type"])
        html = raw.decode("utf-8")
        for key in ("BoardLens", "板鉴", "AI 评审 &amp; 多模型共识", "项目文档问答", "/api/review", "/api/ask"):
            self.assertIn(key, html)
        self.assertNotIn("<script src=", html)  # 不引用外部脚本
        self.assertEqual(self.request("GET", "/index.html")[0], 200)

    def test_health_and_404(self):
        status, _, j = self.json_req("GET", "/api/health")
        self.assertEqual((status, j), (200, {"ok": True, "tool": "BoardLens"}))
        status, _, j = self.json_req("GET", "/nope")
        self.assertEqual(status, 404)
        self.assertFalse(j["ok"])
        self.assertIn("not found", j["error"])
        status, _, _ = self.request("POST", "/nope", body={})
        self.assertEqual(status, 404)

    # ---------- /api/board ----------
    def test_board_api(self):
        status, _, j = self.json_req("GET", "/api/board")
        self.assertEqual(status, 200)
        self.assertTrue(j["ok"])
        self.assertEqual(j["title"], "WindTune C3")
        self.assertEqual(j["dump"], "dump10.json")
        ev = j["evidence"]
        self.assertEqual(ev["summary"], {"verdict": "PASS_WITH_WARNINGS", "score": 97,
                                         "errors": 0, "warnings": 1, "infos": 2})
        self.assertEqual(ev["connectivity"]["open_count"], 0)
        self.assertEqual(ev["stats"]["comps"], 40)
        self.assertEqual(len(ev["checks"]), 12)
        self.assertEqual(len(ev["issues"]), 3)
        self.assertTrue(j["svg"].startswith("<svg"))
        self.assertIn("BoardLens", j["svg"])
        # 第二次请求命中缓存（返回同一对象内容）
        _, _, j2 = self.json_req("GET", "/api/board")
        self.assertEqual(j2["evidence"]["generated_at"], ev["generated_at"])
        self.assertIsNotNone(self.httpd.app._cache)

    # ---------- /api/providers ----------
    def test_providers_without_keys(self):
        with mock.patch.dict(os.environ, clean_env(), clear=True):
            status, _, j = self.json_req("GET", "/api/providers")
        self.assertEqual(status, 200)
        rows = {r["provider"]: r for r in j["providers"]}
        self.assertEqual(set(rows), {"zhipu", "deepseek", "moonshot", "custom"})
        self.assertFalse(any(r["configured"] for r in rows.values()))
        self.assertEqual(rows["zhipu"]["base_url"], "https://open.bigmodel.cn/api/paas/v4")
        self.assertEqual(rows["deepseek"]["base_url"], "https://api.deepseek.com")
        self.assertEqual(rows["moonshot"]["base_url"], "https://api.moonshot.cn/v1")
        self.assertEqual(rows["moonshot"]["temperature"], 1.0)

    def test_providers_never_expose_keys(self):
        env = clean_env(ZHIPU_API_KEY="zk-very-secret", DEEPSEEK_API_KEY="dk-very-secret")
        with mock.patch.dict(os.environ, env, clear=True):
            status, _, raw = self.request("GET", "/api/providers")
        text = raw.decode("utf-8")
        self.assertEqual(status, 200)
        self.assertNotIn("very-secret", text)
        self.assertNotIn("api_key", text)
        rows = {r["provider"]: r for r in json.loads(text)["providers"]}
        self.assertTrue(rows["zhipu"]["configured"])
        self.assertTrue(rows["deepseek"]["configured"])
        self.assertFalse(rows["custom"]["configured"])

    # ---------- /api/review ----------
    def test_review_offline(self):
        status, _, j = self.json_req("POST", "/api/review", {"provider": "offline"})
        self.assertEqual(status, 200)
        rv = j["review"]
        self.assertEqual(rv["mode"], "offline")
        self.assertEqual(rv["results"][0]["provider"], "offline")
        self.assertEqual(rv["consensus"]["risk_level"], "medium")
        self.assertEqual(self.mock.requests, [])

    def test_review_validation_errors(self):
        status, _, j = self.json_req("POST", "/api/review", {"provider": "nope"})
        self.assertEqual(status, 400)
        self.assertIn("未知 provider", j["error"])
        status, _, j = self.json_req("POST", "/api/review", raw=b"{not json")
        self.assertEqual(status, 400)
        self.assertIn("合法 JSON", j["error"])
        status, _, j = self.json_req("POST", "/api/review", raw=b"[1,2,3]")
        self.assertEqual(status, 400)
        self.assertIn("JSON 对象", j["error"])
        with mock.patch.dict(os.environ, clean_env(), clear=True):
            status, _, j = self.json_req("POST", "/api/review", {"provider": "zhipu"})
        self.assertEqual(status, 400)
        self.assertIn("ZHIPU_API_KEY", j["error"])
        self.assertEqual(self.mock.requests, [])

    def test_review_online_single_and_clamp_max_tokens(self):
        def responder(body, path):
            return 200, chat_payload(content=review_json(risk="medium"), model=body.get("model", ""))
        self.mock.default_callable = responder
        env = clean_env(ZHIPU_API_KEY="zk", ZHIPU_BASE_URL=self.mock.url())
        with mock.patch.dict(os.environ, env, clear=True):
            status, _, j = self.json_req("POST", "/api/review",
                                         {"provider": "zhipu", "model": "glm-4.6", "max_tokens": 999999})
        self.assertEqual(status, 200, j)
        rv = j["review"]
        self.assertEqual(rv["mode"], "single")
        self.assertEqual(rv["results"][0]["provider"], "zhipu")
        self.assertEqual(rv["results"][0]["model"], "glm-4.6")
        self.assertFalse(rv["results"][0]["parse_error"])
        body = self.mock.requests[-1]["body"]
        self.assertEqual(body["model"], "glm-4.6")
        self.assertEqual(body["max_tokens"], 16000)

        with mock.patch.dict(os.environ, env, clear=True):
            status, _, j = self.json_req("POST", "/api/review", {"provider": "zhipu", "max_tokens": 1})
        self.assertEqual(status, 200)
        self.assertEqual(self.mock.requests[-1]["body"]["max_tokens"], 256)

        # 不传 max_tokens 时默认 8192（推理模型思考 token 也计入上限）
        with mock.patch.dict(os.environ, env, clear=True):
            status, _, j = self.json_req("POST", "/api/review", {"provider": "zhipu"})
        self.assertEqual(status, 200)
        self.assertEqual(self.mock.requests[-1]["body"]["max_tokens"], 8192)

    def test_review_online_multi_consensus(self):
        def responder(body, path):
            return 200, chat_payload(content=review_json(risk="medium"), model=body.get("model", ""))
        self.mock.default_callable = responder
        env = clean_env(ZHIPU_API_KEY="zk", ZHIPU_BASE_URL=self.mock.url(),
                        DEEPSEEK_API_KEY="dk", DEEPSEEK_BASE_URL=self.mock.url())
        with mock.patch.dict(os.environ, env, clear=True):
            status, _, j = self.json_req("POST", "/api/review", {"provider": "zhipu,deepseek"})
        self.assertEqual(status, 200, j)
        rv = j["review"]
        self.assertEqual(rv["mode"], "multi")
        self.assertEqual([r["provider"] for r in rv["results"]], ["zhipu", "deepseek"])
        cons = rv["consensus"]
        self.assertEqual(cons["models"], 2)
        self.assertEqual(cons["shared_categories"], ["consistency", "dfm"])  # 两个模型给出相同的两类发现
        self.assertEqual(cons["agreement_ratio"], 1.0)
        self.assertEqual(cons["consensus_actions"][0]["count"], 2)
        self.assertEqual(self.mock.requests[0]["headers"]["authorization"], "Bearer zk")
        self.assertEqual(self.mock.requests[1]["headers"]["authorization"], "Bearer dk")

    # ---------- /api/ask ----------
    def test_ask_offline_and_online(self):
        with mock.patch.dict(os.environ, clean_env(), clear=True):
            status, _, j = self.json_req("POST", "/api/ask", {"question": "为什么 U2 要反装？"})
        self.assertEqual(status, 200)
        res = j["result"]
        self.assertEqual(res["mode"], "offline(auto)")
        self.assertIn("离线检索模式", res["answer"])
        self.assertGreater(res["retrieved"], 0)
        self.assertTrue(res["sources"])

        self.mock.script.append((200, chat_payload(content="U2 反装是为了让天线朝外 [1]。", model="glm-4.7-flash")))
        env = clean_env(ZHIPU_API_KEY="zk", ZHIPU_BASE_URL=self.mock.url())
        with mock.patch.dict(os.environ, env, clear=True):
            status, _, j = self.json_req("POST", "/api/ask", {"question": "为什么 U2 要反装？", "provider": "zhipu"})
        self.assertEqual(status, 200)
        res = j["result"]
        self.assertEqual(res["mode"], "online")
        self.assertIn("[1]", res["answer"])
        self.assertEqual(self.mock.requests[-1]["body"]["model"], "glm-4.7-flash")
        self.assertIn("[1] 来源：", self.mock.requests[-1]["body"]["messages"][1]["content"])

    def test_ask_validation(self):
        status, _, j = self.json_req("POST", "/api/ask", {"question": "   "})
        self.assertEqual(status, 400)
        self.assertIn("问题不能为空", j["error"])
        status, _, j = self.json_req("POST", "/api/ask", raw=b"oops")
        self.assertEqual(status, 400)

    # ---------- /api/report ----------
    def test_report_export_offline(self):
        status, headers, raw = self.request("GET", "/api/report?provider=offline")
        self.assertEqual(status, 200)
        self.assertIn("text/html", headers["Content-Type"])
        self.assertIn("attachment", headers["Content-Disposition"])
        self.assertIn("boardlens_report.html", headers["Content-Disposition"])
        html = raw.decode("utf-8")
        self.assertTrue(html.startswith("<!DOCTYPE html>"))
        for key in ("BoardLens", "WindTune C3", "本地审计检查项", "离线规则评审", "<svg", "Netlist Error",
                    "PASS · 带警告通过", "drc.netlist"):
            self.assertIn(key, html)
        self.assertNotIn("http://", html.replace("http://www.w3.org/2000/svg", ""))
        self.assertNotIn("<script", html)

    def test_report_export_online(self):
        def responder(body, path):
            return 200, chat_payload(content=review_json(risk="medium"), model=body.get("model", ""),
                                     usage={"prompt_tokens": 1500, "completion_tokens": 200, "total_tokens": 1700})
        self.mock.default_callable = responder
        env = clean_env(ZHIPU_API_KEY="zk", ZHIPU_BASE_URL=self.mock.url(),
                        DEEPSEEK_API_KEY="dk", DEEPSEEK_BASE_URL=self.mock.url())
        with mock.patch.dict(os.environ, env, clear=True):
            status, _, raw = self.request("GET", "/api/report?provider=zhipu,deepseek")
        self.assertEqual(status, 200)
        html = raw.decode("utf-8")
        self.assertIn("多模型评审", html)
        self.assertIn("智谱 BigModel (GLM)", html)
        self.assertIn("DeepSeek", html)
        self.assertIn("zhipu", html)
        self.assertNotIn("very-secret", html)

    # ---------- 并发 ----------
    def test_concurrent_requests(self):
        results = []

        def worker(i):
            if i % 2:
                st, _, j = self.json_req("GET", "/api/board")
                results.append(st == 200 and j["ok"])
            else:
                st, _, j = self.json_req("POST", "/api/review", {"provider": "offline"})
                results.append(st == 200 and j["ok"])
        threads = [threading.Thread(target=worker, args=(i,)) for i in range(6)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=30)
        self.assertEqual(results, [True] * 6)


if __name__ == "__main__":
    unittest.main(verbosity=2)

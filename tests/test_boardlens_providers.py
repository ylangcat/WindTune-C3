# -*- coding: utf-8 -*-
"""BoardLens 模型层测试：provider 配置解析 + OpenAI 兼容客户端（全部走本地 Mock，不联网、不耗额度）。

覆盖：
  * zhipu / deepseek / moonshot / custom 的默认端点与模型、默认温度、配置优先级（显式 > 环境变量 > .env > 默认值）
  * 请求格式（路径、Bearer 头、messages、max_tokens、stream=false）
  * 智谱推理模型响应（reasoning_content + content）、DeepSeek 普通响应（content）
  * 402 余额不足 / 401 无效 Key（不重试）、429 / 500（有限重试）、非 JSON、超时、缺 Key
  * GET /models 列表
"""
import json
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[1]
TESTS = Path(__file__).resolve().parent
for p in (str(REPO), str(TESTS)):
    if p not in sys.path:
        sys.path.insert(0, p)

from boardlens.llm.client import LLMError, chat_completion, list_models  # noqa: E402
from boardlens.llm.config import (  # noqa: E402
    PROVIDERS, ConfigError, ProviderConfig, all_configs, resolve_config,
    select_providers, provider_table, _parse_env_file,
)
from mock_llm_server import MockLLM, chat_payload  # noqa: E402


def cfg_for(mock_srv, provider="custom", **kw):
    base = dict(provider=provider, label="Mock " + provider, base_url=mock_srv.url(),
                model="mock-review-model", api_key="test-key-123", max_retries=0, retry_backoff_s=0.0)
    base.update(kw)
    return ProviderConfig(**base)


class TestConfig(unittest.TestCase):
    def test_builtin_providers(self):
        self.assertEqual(set(PROVIDERS), {"zhipu", "deepseek", "moonshot", "custom"})
        self.assertEqual(PROVIDERS["zhipu"]["base_url"], "https://open.bigmodel.cn/api/paas/v4")
        self.assertEqual(PROVIDERS["zhipu"]["default_model"], "glm-4.7-flash")
        self.assertEqual(PROVIDERS["deepseek"]["base_url"], "https://api.deepseek.com")
        self.assertEqual(PROVIDERS["deepseek"]["default_model"], "deepseek-v4-pro")
        self.assertEqual(PROVIDERS["moonshot"]["base_url"], "https://api.moonshot.cn/v1")
        self.assertEqual(PROVIDERS["moonshot"]["default_model"], "kimi-k3.1-pro")
        self.assertEqual(PROVIDERS["zhipu"]["env_key"], "ZHIPU_API_KEY")
        self.assertEqual(PROVIDERS["deepseek"]["env_key"], "DEEPSEEK_API_KEY")
        self.assertEqual(PROVIDERS["moonshot"]["env_key"], "MOONSHOT_API_KEY")

    def test_default_temperature_per_provider(self):
        # Kimi K3 系列只接受 temperature=1；其余内置 provider 默认 0.2
        self.assertEqual(resolve_config("moonshot", environ={}, load_dotenv=False).temperature, 1.0)
        self.assertEqual(resolve_config("zhipu", environ={}, load_dotenv=False).temperature, 0.2)
        self.assertEqual(resolve_config("deepseek", environ={}, load_dotenv=False).temperature, 0.2)
        self.assertEqual(resolve_config("custom", environ={}, load_dotenv=False).temperature, 0.2)
        # 环境变量可覆盖
        c = resolve_config("moonshot", environ={"MOONSHOT_TEMPERATURE": "0.6"}, load_dotenv=False)
        self.assertEqual(c.temperature, 0.6)
        c = resolve_config("custom", environ={"BOARDLENS_TEMPERATURE": "0.7"}, load_dotenv=False)
        self.assertEqual(c.temperature, 0.7)
        # 非法值给出明确配置错误
        with self.assertRaises(ConfigError):
            resolve_config("moonshot", environ={"MOONSHOT_TEMPERATURE": "hot"}, load_dotenv=False)
        # provider 状态表带温度且不泄露 Key
        rows = provider_table(environ={"MOONSHOT_API_KEY": "sk-secret-kimi"}, load_dotenv=False)
        by = {r["provider"]: r for r in rows}
        self.assertEqual(by["moonshot"]["temperature"], 1.0)
        self.assertNotIn("sk-secret-kimi", json.dumps(rows, ensure_ascii=False))

    def test_priority_explicit_env_dotenv_default(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / ".env").write_text(
                "# comment\n"
                "export ZHIPU_API_KEY='dotenv-key'\n"
                "ZHIPU_BASE_URL=\"https://dotenv.example/v4\"  # inline comment\n"
                "ZHIPU_MODEL=glm-from-dotenv\n", encoding="utf-8")
            # 1) 只有 .env
            c = resolve_config("zhipu", environ={}, root=root)
            self.assertEqual((c.api_key, c.base_url, c.model), ("dotenv-key", "https://dotenv.example/v4", "glm-from-dotenv"))
            self.assertEqual(c.key_source, "环境变量 ZHIPU_API_KEY")
            self.assertTrue(c.configured)
            # 2) 环境变量覆盖 .env
            c = resolve_config("zhipu", environ={"ZHIPU_API_KEY": "env-key", "ZHIPU_MODEL": "glm-env"}, root=root)
            self.assertEqual((c.api_key, c.model), ("env-key", "glm-env"))
            self.assertEqual(c.base_url, "https://dotenv.example/v4")
            # 3) 显式参数覆盖环境变量
            c = resolve_config("zhipu", model="glm-arg", api_key="arg-key", base_url="https://arg.example/",
                               environ={"ZHIPU_API_KEY": "env-key"}, root=root)
            self.assertEqual((c.api_key, c.base_url, c.model, c.key_source),
                             ("arg-key", "https://arg.example", "glm-arg", "显式参数"))
            # 4) 不读 .env 时回落到内置默认
            c = resolve_config("zhipu", environ={}, root=root, load_dotenv=False)
            self.assertEqual((c.api_key, c.base_url, c.model, c.configured),
                             ("", "https://open.bigmodel.cn/api/paas/v4", "glm-4.7-flash", False))
            self.assertEqual(c.key_source, "")

    def test_dotenv_parser_edge_cases(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / ".env"
            p.write_text("\n# c\nFOO=bar\nQUOTED=\"a b c\"\nSINGLE='x=y'\nINLINE=hello # tail\nBAD_LINE\nEMPTY=\n",
                         encoding="utf-8")
            env = _parse_env_file(p)
            self.assertEqual(env, {"FOO": "bar", "QUOTED": "a b c", "SINGLE": "x=y", "INLINE": "hello", "EMPTY": ""})
            self.assertEqual(_parse_env_file(Path(td) / "missing.env"), {})

    def test_unknown_provider(self):
        with self.assertRaises(ConfigError):
            resolve_config("openai", environ={}, load_dotenv=False)

    def test_custom_requires_base_and_model(self):
        c = resolve_config("custom", environ={"BOARDLENS_API_KEY": "k"}, load_dotenv=False)
        self.assertFalse(c.configured)
        c = resolve_config("custom", environ={"BOARDLENS_API_KEY": "k", "BOARDLENS_BASE_URL": "http://127.0.0.1:1/v1",
                                              "BOARDLENS_MODEL": "local"}, load_dotenv=False)
        self.assertTrue(c.configured)

    def test_provider_table_never_leaks_key(self):
        env = {"ZHIPU_API_KEY": "sk-super-secret-zhipu", "DEEPSEEK_API_KEY": "sk-super-secret-deepseek"}
        rows = provider_table(environ=env, load_dotenv=False)
        blob = json.dumps(rows, ensure_ascii=False)
        self.assertNotIn("sk-super-secret", blob)
        self.assertNotIn("api_key", blob)
        by = {r["provider"]: r for r in rows}
        self.assertTrue(by["zhipu"]["configured"])
        self.assertTrue(by["deepseek"]["configured"])
        self.assertFalse(by["custom"]["configured"])
        self.assertEqual(by["deepseek"]["model"], "deepseek-v4-pro")
        # dataclass repr 也不应泄露 key
        cfg = resolve_config("zhipu", environ=env, load_dotenv=False)
        self.assertNotIn("sk-super-secret", repr(cfg))

    def test_select_providers(self):
        env = {"ZHIPU_API_KEY": "k1"}
        configs = all_configs(environ=env, load_dotenv=False, model_overrides={"zhipu": "glm-4.6"})
        self.assertEqual(configs["zhipu"].model, "glm-4.6")
        sel, missing = select_providers("all", configs=configs)
        self.assertEqual([c.provider for c in sel], ["zhipu"])
        self.assertEqual(missing, [])
        sel, missing = select_providers("zhipu,deepseek", configs=configs)
        self.assertEqual([c.provider for c in sel], ["zhipu"])
        self.assertEqual([c.provider for c in missing], ["deepseek"])
        sel, missing = select_providers("zhipu，deepseek", configs=configs)  # 中文逗号也支持
        self.assertEqual(len(sel), 1)
        sel, missing = select_providers(None, configs=configs)
        self.assertEqual([c.provider for c in sel], ["zhipu"])
        with self.assertRaises(ConfigError):
            select_providers("nope", configs=configs)
        # 'all' 按固定顺序 zhipu → deepseek → moonshot → custom 排列已配置项
        env2 = {"ZHIPU_API_KEY": "k1", "MOONSHOT_API_KEY": "k3", "BOARDLENS_API_KEY": "k4",
                "BOARDLENS_BASE_URL": "http://127.0.0.1:1/v1", "BOARDLENS_MODEL": "local"}
        configs2 = all_configs(environ=env2, load_dotenv=False)
        sel, missing = select_providers("all", configs=configs2)
        self.assertEqual([c.provider for c in sel], ["zhipu", "moonshot", "custom"])
        self.assertEqual(missing, [])


class TestClient(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mock = MockLLM().start()

    @classmethod
    def tearDownClass(cls):
        cls.mock.stop()

    def setUp(self):
        self.mock.requests.clear()
        self.mock.script.clear()
        self.mock.default_callable = None

    # ---------- 正常路径 ----------
    def test_request_shape_and_zhipu_reasoning_response(self):
        self.mock.script.append((200, chat_payload(
            content='{"summary":"ok"}', reasoning="先看连通性，再看 DRC……", model="glm-4.7-flash",
            finish_reason="stop")))
        cfg = cfg_for(self.mock, "zhipu", model="glm-4.7-flash")
        r = chat_completion(cfg, [{"role": "system", "content": "sys"}, {"role": "user", "content": "hi"}],
                            temperature=0.2, max_tokens=2048)
        req = self.mock.requests[-1]
        self.assertEqual(req["method"], "POST")
        self.assertEqual(req["path"], "/chat/completions")
        self.assertEqual(req["headers"]["authorization"], "Bearer test-key-123")
        self.assertIn("application/json", req["headers"]["content-type"])
        self.assertEqual(req["body"], {
            "model": "glm-4.7-flash", "max_tokens": 2048, "temperature": 0.2, "stream": False,
            "messages": [{"role": "system", "content": "sys"}, {"role": "user", "content": "hi"}],
        })
        self.assertEqual(r["text"], '{"summary":"ok"}')
        self.assertEqual(r["reasoning"], "先看连通性，再看 DRC……")
        self.assertEqual(r["model"], "glm-4.7-flash")
        self.assertEqual(r["finish_reason"], "stop")
        self.assertEqual(r["usage"]["total_tokens"], 120)
        self.assertEqual(r["status"], 200)
        self.assertIsInstance(r["latency_ms"], int)

    def test_reasoning_model_with_empty_content(self):
        """智谱推理模型在 max_tokens 偏小时 content 为空、全被 reasoning 占用：不应报错，字段原样返回。"""
        self.mock.script.append((200, chat_payload(content="", reasoning="思考被截断……", finish_reason="length")))
        r = chat_completion(cfg_for(self.mock, "zhipu"), [{"role": "user", "content": "x"}], max_tokens=20)
        self.assertEqual(r["text"], "")
        self.assertEqual(r["reasoning"], "思考被截断……")
        self.assertEqual(r["finish_reason"], "length")

    def test_deepseek_plain_content_and_base_path_join(self):
        self.mock.script.append((200, chat_payload(content='{"summary":"deepseek"}', model="deepseek-v4-pro")))
        cfg = cfg_for(self.mock, "deepseek", base_url=self.mock.url() + "/")
        r = chat_completion(cfg, [{"role": "user", "content": "x"}])
        self.assertEqual(self.mock.requests[-1]["path"], "/chat/completions")
        self.assertEqual(r["text"], '{"summary":"deepseek"}')
        self.assertEqual(r["reasoning"], "")

    def test_list_message_content_and_extra_payload(self):
        payload = chat_payload(content="", model="m")
        payload["choices"][0]["message"]["content"] = [{"type": "text", "text": "分"}, {"type": "text", "text": "段"}]
        self.mock.script.append((200, payload))
        r = chat_completion(cfg_for(self.mock), [{"role": "user", "content": "x"}], extra={"top_p": 0.9})
        self.assertEqual(r["text"], "分段")
        self.assertEqual(self.mock.requests[-1]["body"]["top_p"], 0.9)

    # ---------- 错误与重试 ----------
    def test_402_insufficient_balance_not_retried(self):
        self.mock.script.append((402, {"error": {"message": "Insufficient Balance", "type": "unknown_error"}}))
        cfg = cfg_for(self.mock, "deepseek", max_retries=2, retry_backoff_s=0.0)
        t0 = time.time()
        with self.assertRaises(LLMError) as cm:
            chat_completion(cfg, [{"role": "user", "content": "x"}])
        e = cm.exception
        self.assertEqual(e.status, 402)
        self.assertFalse(e.retryable)
        self.assertIn("余额不足", str(e))
        self.assertIn("Insufficient Balance", str(e))
        self.assertLess(time.time() - t0, 1.0)
        self.assertEqual(len(self.mock.requests), 1)  # 不重试
        d = e.to_dict()
        self.assertEqual((d["provider"], d["status"]), ("deepseek", 402))

    def test_401_not_retried(self):
        self.mock.script.append((401, {"error": {"message": "invalid api key"}}))
        with self.assertRaises(LLMError) as cm:
            chat_completion(cfg_for(self.mock, "zhipu", max_retries=3), [{"role": "user", "content": "x"}])
        self.assertEqual(cm.exception.status, 401)
        self.assertIn("API Key 无效", str(cm.exception))
        self.assertEqual(len(self.mock.requests), 1)

    def test_500_retried_then_succeeds(self):
        self.mock.script += [(500, {"error": {"message": "boom"}}), (502, "bad gateway"),
                             (200, chat_payload(content="third time lucky"))]
        cfg = cfg_for(self.mock, "zhipu", max_retries=2, retry_backoff_s=0.01)
        t0 = time.time()
        r = chat_completion(cfg, [{"role": "user", "content": "x"}])
        self.assertEqual(r["text"], "third time lucky")
        self.assertEqual(len(self.mock.requests), 3)
        self.assertGreaterEqual(time.time() - t0, 0.03)  # 0.01 + 0.02 退避

    def test_429_exhausts_retries(self):
        self.mock.script += [(429, {"error": {"message": "rate limit"}})] * 2
        cfg = cfg_for(self.mock, "zhipu", max_retries=1, retry_backoff_s=0.0)
        with self.assertRaises(LLMError) as cm:
            chat_completion(cfg, [{"role": "user", "content": "x"}])
        self.assertEqual(cm.exception.status, 429)
        self.assertTrue(cm.exception.retryable)
        self.assertIn("限流", str(cm.exception))
        self.assertEqual(len(self.mock.requests), 2)

    def test_non_json_body(self):
        self.mock.script.append((200, "<html>gateway error</html>"))
        with self.assertRaises(LLMError) as cm:
            chat_completion(cfg_for(self.mock), [{"role": "user", "content": "x"}])
        self.assertEqual(cm.exception.status, 200)  # HTTP 成功但 body 不是 JSON
        self.assertFalse(cm.exception.retryable)
        self.assertIn("合法 JSON", str(cm.exception))
        self.assertIn("gateway error", cm.exception.body)

    def test_missing_choices(self):
        self.mock.script.append((200, {"id": "x", "object": "chat.completion"}))
        with self.assertRaises(LLMError) as cm:
            chat_completion(cfg_for(self.mock), [{"role": "user", "content": "x"}])
        self.assertIn("choices", str(cm.exception))

    def test_missing_key_fails_before_request(self):
        cfg = cfg_for(self.mock, "zhipu", api_key="")
        with self.assertRaises(LLMError) as cm:
            chat_completion(cfg, [{"role": "user", "content": "x"}])
        self.assertIn("API Key", str(cm.exception))
        self.assertEqual(self.mock.requests, [])

    def test_timeout(self):
        def slow(body, headers):
            time.sleep(0.6)
            return 200, chat_payload(content="late")
        self.mock.default_callable = slow
        cfg = cfg_for(self.mock, max_retries=0)
        with self.assertRaises(LLMError) as cm:
            chat_completion(cfg, [{"role": "user", "content": "x"}], timeout=0.15)
        self.assertIsNone(cm.exception.status)
        self.assertIn("网络错误", str(cm.exception))

    def test_connection_refused(self):
        cfg = ProviderConfig(provider="custom", label="dead", base_url="http://127.0.0.1:1", model="m",
                             api_key="k", max_retries=0)
        t0 = time.time()
        with self.assertRaises(LLMError) as cm:
            chat_completion(cfg, [{"role": "user", "content": "x"}], timeout=2)
        self.assertIn("网络错误", str(cm.exception))
        self.assertLess(time.time() - t0, 5)

    # ---------- /models ----------
    def test_list_models(self):
        cfg = cfg_for(self.mock, "zhipu")
        models = list_models(cfg)
        self.assertEqual(models, ["deepseek-chat", "glm-4.7-flash"])
        self.assertEqual(self.mock.requests[-1]["method"], "GET")
        self.assertEqual(self.mock.requests[-1]["path"], "/models")
        self.assertEqual(self.mock.requests[-1]["headers"]["authorization"], "Bearer test-key-123")

    def test_list_models_error(self):
        self.mock.script.append((401, {"error": {"message": "bad key"}}))
        with self.assertRaises(LLMError) as cm:
            list_models(cfg_for(self.mock), retries=0)
        self.assertEqual(cm.exception.status, 401)

    def test_client_ignores_broken_proxy_env(self):
        """系统代理环境变量指向不存在的端口时，客户端仍应直连成功（避免本机失效代理干扰）。"""
        self.mock.script.append((200, chat_payload(content="direct")))
        with mock.patch.dict(os.environ, {"HTTP_PROXY": "http://127.0.0.1:9", "HTTPS_PROXY": "http://127.0.0.1:9",
                                          "http_proxy": "http://127.0.0.1:9", "https_proxy": "http://127.0.0.1:9"}):
            r = chat_completion(cfg_for(self.mock), [{"role": "user", "content": "x"}])
        self.assertEqual(r["text"], "direct")


if __name__ == "__main__":
    unittest.main(verbosity=2)

# -*- coding: utf-8 -*-
"""OpenAI 兼容 HTTP 客户端（仅标准库 urllib）。

对智谱 BigModel（/api/paas/v4/chat/completions）与 DeepSeek（/chat/completions）通用；
也适用于任何 OpenAI 兼容网关。默认**不读取系统代理环境变量**，避免本机失效代理干扰；
如确需走代理，请设置 HTTPS_PROXY 并自行确认可用（本客户端统一直连）。
"""
import json
import socket
import time
import urllib.error
import urllib.request

from .config import ProviderConfig

USER_AGENT = "BoardLens/1.0 (+https://github.com/ylangcat/WindTune-C3)"
RETRYABLE_STATUS = {408, 409, 425, 429, 500, 502, 503, 504}


class LLMError(Exception):
    """模型调用失败。status 为 HTTP 状态码或 None（网络/解析错误）。"""

    def __init__(self, message, provider="", model="", status=None, body="", retryable=False):
        super().__init__(message)
        self.provider = provider
        self.model = model
        self.status = status
        self.body = body
        self.retryable = retryable

    def to_dict(self):
        return {"provider": self.provider, "model": self.model, "status": self.status,
                "message": str(self), "retryable": self.retryable}


def _opener():
    # 显式禁用环境代理：本工具默认直连模型端点
    return urllib.request.build_opener(urllib.request.ProxyHandler({}))


def _endpoint(base_url, path):
    base = (base_url or "").rstrip("/")
    if not base:
        raise LLMError("base_url 为空，请检查 provider 配置")
    return base + path


def _friendly_http_message(status, detail):
    hints = {
        400: "请求格式或参数有误",
        401: "API Key 无效或已过期",
        402: "账户余额不足，请充值后重试",
        403: "无权访问该模型/接口",
        404: "模型名或接口路径不存在",
        429: "请求过于频繁或触发限流",
    }
    hint = hints.get(status, "服务端错误" if status and status >= 500 else "请求失败")
    msg = "HTTP %s：%s" % (status, hint)
    if detail:
        msg += "（%s）" % detail[:300]
    return msg


def _extract_error(body_bytes):
    text = body_bytes.decode("utf-8", "replace") if body_bytes else ""
    try:
        j = json.loads(text)
        err = j.get("error") if isinstance(j, dict) else None
        if isinstance(err, dict):
            return str(err.get("message") or err.get("code") or text)[:500]
        if isinstance(err, str):
            return err[:500]
        if isinstance(j, dict) and j.get("message"):
            return str(j["message"])[:500]
    except Exception:
        pass
    return text.strip()[:500]


def _chat_url(cfg):
    return _endpoint(cfg.base_url, "/chat/completions")


def _models_url(cfg):
    return _endpoint(cfg.base_url, "/models")


def chat_completion(cfg, messages, temperature=0.2, max_tokens=4096, timeout=None,
                    retries=None, backoff=None, extra=None):
    """发送一次对话补全请求。

    返回 dict: text / reasoning / model / usage / finish_reason / latency_ms / status。
    失败抛 LLMError（重试耗尽后）。
    """
    if not cfg.api_key:
        raise LLMError("未配置 %s 的 API Key（环境变量 %s）" % (cfg.label, cfg.provider.upper() + "_API_KEY"),
                       provider=cfg.provider, model=cfg.model)
    if not cfg.model:
        raise LLMError("未配置模型名（--model 或环境变量）", provider=cfg.provider)
    timeout = cfg.timeout_s if timeout is None else timeout
    retries = cfg.max_retries if retries is None else retries
    backoff = cfg.retry_backoff_s if backoff is None else backoff

    payload = {
        "model": cfg.model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": int(max_tokens),
        "stream": False,
    }
    if extra:
        payload.update(extra)
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    headers = {
        "Authorization": "Bearer " + cfg.api_key,
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": USER_AGENT,
    }
    url = _chat_url(cfg)
    opener = _opener()
    last_err = None
    attempts = max(1, int(retries) + 1)
    for attempt in range(attempts):
        t0 = time.time()
        req = urllib.request.Request(url, data=data, headers=headers, method="POST")
        try:
            with opener.open(req, timeout=timeout) as resp:
                raw = resp.read()
                status = resp.status
            elapsed = int((time.time() - t0) * 1000)
            try:
                j = json.loads(raw.decode("utf-8", "replace"))
            except Exception as e:
                raise LLMError("响应不是合法 JSON：%s" % e, provider=cfg.provider, model=cfg.model,
                               status=status, body=raw[:500].decode("utf-8", "replace"))
            choices = j.get("choices") or []
            if not choices:
                raise LLMError("响应中没有 choices：%s" % json.dumps(j, ensure_ascii=False)[:300],
                               provider=cfg.provider, model=cfg.model, status=status)
            msg = choices[0].get("message") or {}
            text = msg.get("content") or ""
            reasoning = msg.get("reasoning_content") or msg.get("reasoning") or ""
            if isinstance(text, list):  # 某些网关返回分段 content
                text = "".join(p.get("text", "") for p in text if isinstance(p, dict))
            return {
                "text": text,
                "reasoning": reasoning,
                "model": j.get("model") or cfg.model,
                "usage": j.get("usage") or {},
                "finish_reason": choices[0].get("finish_reason"),
                "latency_ms": elapsed,
                "status": status,
                "response_id": j.get("id", ""),
            }
        except urllib.error.HTTPError as e:
            body = e.read() if hasattr(e, "read") else b""
            detail = _extract_error(body)
            retryable = e.code in RETRYABLE_STATUS
            last_err = LLMError(_friendly_http_message(e.code, detail), provider=cfg.provider,
                                model=cfg.model, status=e.code, body=detail, retryable=retryable)
            if not retryable or attempt >= attempts - 1:
                raise last_err
        except (urllib.error.URLError, socket.timeout, TimeoutError, ConnectionError, OSError) as e:
            reason = getattr(e, "reason", e)
            last_err = LLMError("网络错误：%s（endpoint=%s）" % (reason, url), provider=cfg.provider,
                                model=cfg.model, status=None, retryable=True)
            if attempt >= attempts - 1:
                raise last_err
        if backoff:
            time.sleep(backoff * (attempt + 1))
    raise last_err or LLMError("未知错误", provider=cfg.provider, model=cfg.model)


def list_models(cfg, timeout=20.0, retries=1):
    """GET /models 列出端点可用模型；返回模型 id 列表。"""
    headers = {"Authorization": "Bearer " + cfg.api_key, "Accept": "application/json",
               "User-Agent": USER_AGENT}
    req = urllib.request.Request(_models_url(cfg), headers=headers, method="GET")
    opener = _opener()
    last = None
    for attempt in range(max(1, retries + 1)):
        try:
            with opener.open(req, timeout=timeout) as resp:
                j = json.loads(resp.read().decode("utf-8", "replace"))
            data = j.get("data") if isinstance(j, dict) else None
            if not isinstance(data, list):
                raise LLMError("响应中没有 data 列表", provider=cfg.provider, model=cfg.model)
            return sorted(str(m.get("id")) for m in data if isinstance(m, dict) and m.get("id"))
        except urllib.error.HTTPError as e:
            detail = _extract_error(e.read() if hasattr(e, "read") else b"")
            last = LLMError(_friendly_http_message(e.code, detail), provider=cfg.provider,
                            model=cfg.model, status=e.code, body=detail,
                            retryable=e.code in RETRYABLE_STATUS)
            if not last.retryable or attempt >= retries:
                raise last
        except (urllib.error.URLError, socket.timeout, TimeoutError, OSError) as e:
            last = LLMError("网络错误：%s" % getattr(e, "reason", e), provider=cfg.provider,
                            model=cfg.model, retryable=True)
            if attempt >= retries:
                raise last
    raise last or LLMError("未知错误", provider=cfg.provider, model=cfg.model)

# -*- coding: utf-8 -*-
"""测试辅助：本地 Mock OpenAI 兼容服务（只监听 127.0.0.1 随机端口，不联网）。

BoardLens 的模型客户端只依赖 OpenAI 兼容的 /chat/completions 与 /models，
因此用这个假服务即可在完全离线、零额度消耗的情况下验证：
  * 请求路径、Authorization 头、payload（model / messages / max_tokens / stream）；
  * 智谱风格（content + reasoning_content）与 DeepSeek 风格（content）响应；
  * 错误码（401/402/429/500）、重试退避、非 JSON 回复、超时等异常路径。
"""
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def chat_payload(content="", reasoning=None, model="mock-model", finish_reason="stop",
                 usage=None):
    """构造一条标准 OpenAI 兼容 chat/completions 响应体。"""
    msg = {"role": "assistant", "content": content}
    if reasoning is not None:
        msg["reasoning_content"] = reasoning
    return {
        "id": "chatcmpl-mock",
        "object": "chat.completion",
        "model": model,
        "choices": [{"index": 0, "message": msg, "finish_reason": finish_reason}],
        "usage": usage or {"prompt_tokens": 100, "completion_tokens": 20, "total_tokens": 120},
    }


def review_json(summary="总体可制造，但有遗留项需确认。", risk="medium", findings=None,
                actions=None):
    """一段符合 BoardLens 约定结构的模型回复文本。"""
    obj = {
        "summary": summary,
        "risk_level": risk,
        "findings": findings if findings is not None else [
            {"severity": "warning", "category": "consistency",
             "title": "原理图与 PCB 未同步", "evidence": "Netlist Error 1 条，drcTotal=1",
             "suggestion": "同步原理图/BOM 中 U2 型号后重新导入并复验"},
            {"severity": "info", "category": "dfm",
             "title": "单焊盘网络属设计选择", "evidence": "SPK_L+, SPK_L-, SPK_R+, SPK_R-",
             "suggestion": "装配时按网表确认喇叭端子连接"},
        ],
        "next_actions": actions if actions is not None else ["同步原理图后复验 DRC", "回货后按上电顺序实测"],
    }
    return json.dumps(obj, ensure_ascii=False)


class MockLLM:
    """带脚本队列的 Mock 服务。

    用法：
        with MockLLM() as m:
            m.script.append((200, chat_payload(content=review_json(), model="glm-4.7-flash")))
            ...

    script 里的每一项可以是：
      * (status:int, payload:dict|str) —— 依次弹出响应；
      * callable(body, headers) -> (status, payload)。
    script 为空时使用 default_callable(body, path)（缺省返回 200 + 回显模型名）。
    """

    def __init__(self):
        self.requests = []          # [{method, path, headers, body}]
        self.script = []
        self.default_callable = None
        self._lock = threading.Lock()
        outer = self

        class Handler(BaseHTTPRequestHandler):
            server_version = "MockLLM/1.0"

            def log_message(self, fmt, *args):
                return

            def _record(self, method):
                n = int(self.headers.get("Content-Length") or 0)
                raw = self.rfile.read(n) if n else b""
                body = None
                if raw:
                    try:
                        body = json.loads(raw.decode("utf-8"))
                    except Exception:
                        body = raw.decode("utf-8", "replace")
                rec = {"method": method, "path": self.path,
                       "headers": {k.lower(): v for k, v in self.headers.items()}, "body": body}
                with outer._lock:
                    outer.requests.append(rec)
                return rec

            def _reply(self, status, payload):
                if isinstance(payload, (dict, list)):
                    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
                    ctype = "application/json; charset=utf-8"
                elif isinstance(payload, bytes):
                    data, ctype = payload, "text/plain; charset=utf-8"
                else:
                    data, ctype = str(payload).encode("utf-8"), "text/plain; charset=utf-8"
                self.send_response(status)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                # 客户端可能提前断开（如超时测试），忽略写入错误
                try:
                    self.wfile.write(data)
                except (BrokenPipeError, ConnectionResetError):
                    pass

            def do_GET(self):
                rec = self._record("GET")
                with outer._lock:
                    item = outer.script.pop(0) if outer.script else None
                if item is not None:
                    if callable(item):
                        status, payload = item(rec["body"], rec["headers"])
                    else:
                        status, payload = item
                    return self._reply(status, payload)
                if rec["path"].rstrip("/") == "/models":
                    return self._reply(200, {"object": "list", "data": [
                        {"id": "glm-4.7-flash", "object": "model"},
                        {"id": "deepseek-chat", "object": "model"},
                    ]})
                return self._reply(404, {"error": {"message": "not found"}})

            def do_POST(self):
                rec = self._record("POST")
                with outer._lock:
                    item = outer.script.pop(0) if outer.script else None
                if item is None and outer.default_callable is not None:
                    status, payload = outer.default_callable(rec["body"] or {}, self.path)
                    return self._reply(status, payload)
                if item is None:
                    body = rec["body"] if isinstance(rec["body"], dict) else {}
                    content = review_json(risk="low", findings=[], actions=["保持现状并完成实物验证"])
                    return self._reply(200, chat_payload(content=content, model=body.get("model", "mock")))
                if callable(item):
                    status, payload = item(rec["body"], rec["headers"])
                else:
                    status, payload = item
                return self._reply(status, payload)

        self._httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self._httpd.daemon_threads = True
        self.port = self._httpd.server_address[1]
        self._thread = None

    # ---- 生命周期 ----
    def start(self):
        self._thread = threading.Thread(target=self._httpd.serve_forever, daemon=True)
        self._thread.start()
        return self

    def stop(self):
        try:
            self._httpd.shutdown()
        finally:
            self._httpd.server_close()
        if self._thread:
            self._thread.join(timeout=5)

    def __enter__(self):
        return self.start()

    def __exit__(self, *exc):
        self.stop()
        return False

    def url(self, path=""):
        return "http://127.0.0.1:%d%s" % (self.port, path)

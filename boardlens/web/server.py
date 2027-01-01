# -*- coding: utf-8 -*-
"""本地 Web 工作台（标准库 http.server，仅监听 127.0.0.1）。

启动: python -m boardlens web [--port 8765] [--dump data/dump10.json] [--open]
接口:
  GET  /                 单页工作台
  GET  /api/board        本地审计证据 + SVG 版图
  GET  /api/providers    模型提供方配置状态（不含密钥）
  POST /api/review       {provider, model?, max_tokens?} → 评审结果 bundle
  POST /api/ask          {question, provider} → 带出处的回答
  GET  /api/report?provider=...  导出完整 HTML 报告（附件下载）
"""
import json
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from ..core.audit import audit, load_dump
from ..core.render import render_svg
from ..llm.config import ConfigError, provider_table
from ..llm.review import ask as ask_question, run_review
from ..report import render_report_html

STATIC = Path(__file__).resolve().parent / "static"
MAX_BODY = 1 << 20  # 1 MB


class BoardApp:
    """持有 dump 路径与审计缓存；线程安全。"""

    def __init__(self, dump_path, root=None, title="WindTune C3", board_size=None):
        self.root = Path(root).resolve() if root else Path(__file__).resolve().parents[2]
        self.dump_path = Path(dump_path) if dump_path else self.root / "data" / "dump10.json"
        if not self.dump_path.is_absolute():
            self.dump_path = (self.root / self.dump_path).resolve()
        self.title = title
        self.board_size = board_size
        self._lock = threading.Lock()
        self._cache = None

    def board(self):
        with self._lock:
            if self._cache is None:
                d, meta = load_dump(self.dump_path)
                ev = audit(d, meta["name"], meta, board_size=self.board_size)
                svg = render_svg(d, ev["board"].get("width_mm"), ev["board"].get("height_mm"))
                self._cache = {"evidence": ev, "svg": svg, "title": self.title,
                               "dump": str(self.dump_path.name)}
            return self._cache


def make_handler(app):
    class Handler(BaseHTTPRequestHandler):
        server_version = "BoardLens/1.0"

        # ---------- 工具方法 ----------
        def _send(self, status, body, ctype="application/json; charset=utf-8", extra_headers=None):
            if isinstance(body, str):
                body = body.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            for k, v in (extra_headers or {}).items():
                self.send_header(k, v)
            self.end_headers()
            try:
                self.wfile.write(body)
            except (BrokenPipeError, ConnectionResetError):
                pass

        def _json(self, status, obj):
            self._send(status, json.dumps(obj, ensure_ascii=False))

        def _error(self, status, message):
            self._json(status, {"ok": False, "error": message})

        def _read_json(self):
            try:
                n = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                raise ValueError("Content-Length 非法")
            if n < 0 or n > MAX_BODY:
                raise ValueError("请求体过大（上限 1 MB）")
            raw = self.rfile.read(n) if n else b"{}"
            try:
                data = json.loads(raw.decode("utf-8") or "{}")
            except Exception:
                raise ValueError("请求体不是合法 JSON")
            if not isinstance(data, dict):
                raise ValueError("请求体必须是 JSON 对象")
            return data

        def log_message(self, fmt, *args):  # 静默访问日志，避免刷屏
            return

        # ---------- 路由 ----------
        def do_GET(self):
            parsed = urllib.parse.urlparse(self.path)
            path = parsed.path
            qs = urllib.parse.parse_qs(parsed.query)
            try:
                if path in ("/", "/index.html"):
                    html = (STATIC / "index.html").read_text(encoding="utf-8")
                    return self._send(200, html, "text/html; charset=utf-8")
                if path == "/api/board":
                    b = app.board()
                    return self._json(200, {"ok": True, **b})
                if path == "/api/providers":
                    return self._json(200, {"ok": True, "providers": provider_table(root=app.root)})
                if path == "/api/report":
                    provider = (qs.get("provider") or ["auto"])[0]
                    model = (qs.get("model") or [""])[0] or None
                    b = app.board()
                    bundle = run_review(b["evidence"], provider=provider, model=model,
                                        root=app.root, include_context=True)
                    html = render_report_html(b["evidence"], bundle, b["svg"],
                                              title="%s · BoardLens 评审报告" % b["title"])
                    fname = "boardlens_report.html"
                    return self._send(200, html, "text/html; charset=utf-8",
                                      {"Content-Disposition": 'attachment; filename="%s"' % fname})
                if path == "/api/health":
                    return self._json(200, {"ok": True, "tool": "BoardLens"})
                return self._error(404, "not found: %s" % path)
            except ConfigError as e:
                return self._error(400, str(e))
            except Exception as e:  # noqa: BLE001
                return self._error(500, "服务端错误：%s" % e)

        def do_POST(self):
            path = urllib.parse.urlparse(self.path).path
            try:
                if path == "/api/review":
                    data = self._read_json()
                    provider = str(data.get("provider") or "auto").strip() or "auto"
                    model = (str(data.get("model") or "").strip() or None)
                    try:
                        max_tokens = int(data.get("max_tokens") or 8192)  # 推理模型需 ≥ 8192，4096 易被思考过程截断
                    except (TypeError, ValueError):
                        max_tokens = 8192
                    max_tokens = max(256, min(16000, max_tokens))
                    b = app.board()
                    bundle = run_review(b["evidence"], provider=provider, model=model,
                                        root=app.root, include_context=True,
                                        max_tokens=max_tokens)
                    return self._json(200, {"ok": True, "review": bundle})
                if path == "/api/ask":
                    data = self._read_json()
                    question = str(data.get("question") or "").strip()
                    if not question:
                        return self._error(400, "问题不能为空")
                    provider = str(data.get("provider") or "auto").strip() or "auto"
                    model = (str(data.get("model") or "").strip() or None)
                    res = ask_question(question, provider=provider, model=model, root=app.root,
                                       top_k=5, max_tokens=2048)
                    return self._json(200, {"ok": True, "result": res})
                return self._error(404, "not found: %s" % path)
            except ConfigError as e:
                return self._error(400, str(e))
            except ValueError as e:
                return self._error(400, str(e))
            except Exception as e:  # noqa: BLE001
                return self._error(500, "服务端错误：%s" % e)

    return Handler


def make_server(host="127.0.0.1", port=8765, dump_path=None, root=None,
                title="WindTune C3", board_size=None):
    app = BoardApp(dump_path=dump_path, root=root, title=title, board_size=board_size)
    httpd = ThreadingHTTPServer((host, int(port)), make_handler(app))
    httpd.daemon_threads = True
    httpd.app = app
    return httpd


def serve(host="127.0.0.1", port=8765, dump_path=None, root=None, title="WindTune C3",
          board_size=None, open_browser=False):
    httpd = make_server(host, port, dump_path, root, title, board_size)
    url = "http://%s:%d/" % (host, httpd.server_address[1])
    print("BoardLens 工作台已启动：%s" % url)
    print("按 Ctrl+C 停止。")
    if open_browser:
        try:
            import webbrowser
            webbrowser.open(url)
        except Exception:
            pass
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n已停止。")
    finally:
        httpd.server_close()
    return 0

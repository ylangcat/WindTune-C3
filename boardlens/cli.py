# -*- coding: utf-8 -*-
"""BoardLens 命令行入口：`python -m boardlens <command>`。

命令：
  audit      本地确定性审计（不联网）→ 文本 / JSON / SVG
  diff       对比两份 dump（改板前后差异与回归判断）→ 文本 / JSON / Markdown
  review     AI 评审（单模型 / 多模型 / 离线规则），可导出 HTML / Markdown / JSON
  compare    直接用 zhipu + deepseek（所有已配置模型）做多模型共识对比
  ask        检索项目文档并带出处回答
  providers  查看模型提供方配置状态（绝不显示 Key）
  web        启动本地 Web 工作台
  selftest   自检（离线全链路 + 可选 --live 真实模型连通性）
"""
import argparse
import copy
import json
import os
import sys
import time
from pathlib import Path

from . import __version__
from .core.audit import audit, evidence_digest, load_dump
from .core.diff import diff_dumps, render_diff_markdown
from .core.knowledge import KnowledgeBase
from .core.render import render_svg
from .llm.client import LLMError, chat_completion, list_models
from .llm.config import ConfigError, all_configs, provider_table, select_providers
from .llm.review import ask as ask_question, build_consensus, extract_json_object, offline_review, run_review
from .report import render_bundle_json, render_report_html, render_report_markdown

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DUMP = ROOT / "data" / "dump10.json"


# --------------------------------------------------------------------------
# 基础工具
# --------------------------------------------------------------------------
def _utf8_stdio():
    """让中文输出在管道/重定向下也保持 UTF-8（Windows 控制台不受影响）。"""
    for name in ("stdout", "stderr"):
        stream = getattr(sys, name, None)
        if stream is not None and hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def _out(text=""):
    print(text)


def _write_file(path, text):
    p = Path(path)
    if p.parent and not p.parent.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
    # 不用 Path.write_text(newline=...)：该参数 Python 3.10 才加入，3.9 会 TypeError
    with open(str(p), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    return p


def _parse_board_size(s):
    if not s:
        return None
    try:
        w, h = s.lower().replace("×", "x").split("x")
        return float(w), float(h)
    except Exception:
        raise argparse.ArgumentTypeError("板框尺寸格式应为 宽x高（mm），例如 100x70")


def _dump_from_args(args):
    path = Path(args.dump) if args.dump else DEFAULT_DUMP
    if not path.exists():
        raise ConfigError("找不到 dump 文件：%s（用 --dump 指定嘉立创 EDA 导出的 PCB dump JSON）" % path)
    try:
        return load_dump(path)
    except (ValueError, OSError) as e:
        raise ConfigError("无法解析 dump 文件 %s：%s" % (path, e))


def _load_evidence(args):
    d, meta = _dump_from_args(args)
    return d, meta, audit(d, meta["name"], meta, board_size=_parse_board_size(getattr(args, "board_size", None)))


def _print_audit(ev):
    s = ev["summary"]
    st = ev["stats"]
    _out("BoardLens 本地审计 · %s" % ev.get("source", {}).get("name", "?"))
    _out("  判定: %s | 评分: %d/100 | error=%d warning=%d info=%d" % (
        s["verdict"], s["score"], s["errors"], s["warnings"], s["infos"]))
    _out("  板框: %s × %s mm (%s)" % (ev["board"].get("width_mm"), ev["board"].get("height_mm"),
                                    ev["board"].get("source")))
    _out("  规模: 元件 %d / 焊盘 %d / 走线 %d / 过孔 %d / 网络 %d(非GND %d) / 铺铜 %d / 丝印 %d / 彩印 %d" % (
        st["comps"], st["pads"], st["lines"], st["vias"], st["nets"], st["non_gnd_nets"],
        st["pours"], st["silkscreen_strings"], st["art_objects"]))
    _out("  检查项:")
    for c in ev["checks"]:
        _out("    [%-4s] %s：%s" % (c["status"], c["title"], c["detail"]))
    _out("  问题清单:")
    if not ev["issues"]:
        _out("    （无）")
    for i in ev["issues"]:
        _out("    [%s/%s] %s" % (i["severity"], i["category"], i["title"]))
        _out("        建议：%s" % i["suggestion"])


# --------------------------------------------------------------------------
# 命令实现
# --------------------------------------------------------------------------
def cmd_audit(args):
    d, meta, ev = _load_evidence(args)
    if args.json:
        _write_file(args.json, json.dumps(ev, ensure_ascii=False, indent=2) + "\n")
    if args.svg:
        _write_file(args.svg, render_svg(d, ev["board"].get("width_mm"), ev["board"].get("height_mm")))
    if args.digest:
        _write_file(args.digest, evidence_digest(ev) + "\n")
    if not args.quiet:
        _print_audit(ev)
        if args.json:
            _out("  JSON 已写入: %s" % args.json)
        if args.svg:
            _out("  SVG 已写入: %s" % args.svg)
    return 1 if ev["summary"]["verdict"] == "FAIL" else 0


def _print_diff(df):
    _out("BoardLens 改板差异 · %s → %s" % (df["old"]["name"], df["new"]["name"]))
    _out("  结论: %s（%s）" % (df["verdict"], df["verdict_label"]))
    _out("  摘要: %s" % df["summary"])
    _out("  评分: %d → %d（%+d）| 审计判定: %s → %s" % (
        df["score"]["old"], df["score"]["new"], df["score"]["delta"],
        df["audit_verdict"]["old"], df["audit_verdict"]["new"]))
    if df["stats"]["delta"]:
        _out("  规模变化: " + "，".join("%s %+d" % (k, v["delta"]) for k, v in df["stats"]["delta"].items()))
    else:
        _out("  规模变化: 无")
    comps = df["components"]
    _out("  元件: 新增 %d / 删除 %d / 修改 %d" % (len(comps["added"]), len(comps["removed"]), len(comps["changed"])))
    for c in comps["added"]:
        _out("      + %s (value: %s; device: %s)" % (c["designator"], c.get("value") or "—", c.get("device") or "—"))
    for c in comps["removed"]:
        _out("      - %s (value: %s; device: %s)" % (c["designator"], c.get("value") or "—", c.get("device") or "—"))
    for c in comps["changed"]:
        _out("      ~ %s %s: %s → %s" % (c["designator"], c["field"], c.get("old") or "（空）", c.get("new") or "（空）"))
    nets = df["nets"]
    if nets["newly_open"]:
        _out("  新增 OPEN: %s" % ", ".join(nets["newly_open"]))
    if nets["fixed"]:
        _out("  已修复 OPEN: %s" % ", ".join(nets["fixed"]))
    if nets["added"] or nets["removed"]:
        _out("  网络增减: +%s -%s" % (", ".join(nets["added"]) or "无", ", ".join(nets["removed"]) or "无"))
    drc = df["drc"]
    if drc["groups_changed"]:
        _out("  DRC 分组变化: " + "，".join("%s %d→%d" % (k, v["old"], v["new"]) for k, v in drc["groups_changed"].items()))
    if df["process"]["values"]:
        _out("  工艺指标变化: " + "，".join(
            "%s %s→%s" % (v["label"], v["old"], v["new"]) for v in df["process"]["values"].values()))
    if df["issues"]["added"]:
        _out("  新增问题（%d）:" % len(df["issues"]["added"]))
        for i in df["issues"]["added"]:
            _out("      + [%s/%s] %s" % (i.get("severity"), i.get("category"), i.get("title")))
    if df["issues"]["resolved"]:
        _out("  已解决问题（%d）:" % len(df["issues"]["resolved"]))
        for i in df["issues"]["resolved"]:
            _out("      - [%s/%s] %s" % (i.get("severity"), i.get("category"), i.get("title")))


def cmd_diff(args):
    for label, p in (("旧版", args.old), ("新版", args.new)):
        if not Path(p).is_file():
            raise ConfigError("找不到%s dump 文件：%s" % (label, p))
    try:
        old_d, old_meta = load_dump(args.old)
        new_d, new_meta = load_dump(args.new)
    except (ValueError, OSError) as e:
        raise ConfigError("无法解析 dump 文件：%s" % e)
    df = diff_dumps(old_d, new_d, old_meta, new_meta)
    if args.json:
        _write_file(args.json, json.dumps(df, ensure_ascii=False, indent=2) + "\n")
    if args.md:
        _write_file(args.md, render_diff_markdown(df))
    if not args.quiet:
        _print_diff(df)
        if args.json:
            _out("  JSON 已写入: %s" % args.json)
        if args.md:
            _out("  Markdown 已写入: %s" % args.md)
    return 1 if df["regressions"] else 0


def cmd_providers(args):
    rows = provider_table(root=ROOT)
    if args.json:
        _out(json.dumps(rows, ensure_ascii=False, indent=2))
        return 0
    _out("BoardLens 模型提供方状态（Key 不显示、不落盘）")
    for r in rows:
        state = "已配置" if r["configured"] else "未配置"
        _out("  ● %-8s %s  [%s]" % (r["provider"], r["label"], state))
        _out("      端点: %s" % (r["base_url"] or "（需设置 %s）" % r["env_key"].replace("_API_KEY", "_BASE_URL")))
        _out("      默认模型: %s" % (r["model"] or "（需设置 BOARDLENS_MODEL）"))
        _out("      默认 temperature: %s（可用 %s 覆盖）" % (r.get("temperature", ""), r["env_key"].replace("_API_KEY", "_TEMPERATURE")))
        _out("      Key 环境变量: %s | 来源: %s" % (r["env_key"], r["key_source"]))
        _out("      说明: %s" % r["note"])
    _out("配置方式：设置环境变量，或在仓库根目录创建 .env（参见 .env.example）。")
    return 0


def _review_common(parser, provider_default="auto"):
    parser.add_argument("--dump", help="PCB dump JSON 路径（默认 data/dump10.json）")
    parser.add_argument("--board-size", help="板框 宽x高（mm），例如 100x70；缺省自动从版图推算")
    parser.add_argument("--provider", default=provider_default,
                        help="模型提供方：auto(默认) / zhipu / deepseek / moonshot / custom / all / 逗号分隔组合 / offline")
    parser.add_argument("--model", help="覆盖所选提供方的模型名")
    parser.add_argument("--max-tokens", type=int, default=8192,
                        help="模型最大输出 tokens（默认 8192；DeepSeek v4 / Kimi K3 等推理模型的思考过程也计入该上限，设过小会被截断）")
    parser.add_argument("--no-context", action="store_true", help="不附带项目文档摘录")
    parser.add_argument("--offline", action="store_true", help="强制离线规则评审（不调用任何模型）")
    parser.add_argument("--json", help="把 证据+评审 完整 JSON 写入该路径")
    parser.add_argument("--html", help="把自包含 HTML 评审报告写入该路径")
    parser.add_argument("--md", help="把 Markdown 评审摘要写入该路径")
    parser.add_argument("--quiet", action="store_true", help="不打印文本摘要")


def _run_review_cmd(args):
    # 允许通过环境变量 BOARDLENS_OFFLINE=1 全局强制离线（测试/演示用）
    offline = args.offline or os.environ.get("BOARDLENS_OFFLINE") == "1"
    d, meta, ev = _load_evidence(args)
    provider = "offline" if offline else args.provider
    t0 = time.time()
    bundle = run_review(ev, provider=provider, model=args.model, root=ROOT,
                        offline=offline, max_tokens=args.max_tokens,
                        include_context=not args.no_context)
    elapsed = time.time() - t0
    ev["source"]["sha256"] = meta.get("sha256", "")

    all_failed = bool(bundle["errors"]) and all(r.get("provider") == "offline" for r in bundle["results"])
    if not args.quiet:
        cons = bundle["consensus"]
        _out("BoardLens AI 评审 · %s · 模式=%s · 用时 %.1fs" % (
            meta["name"], bundle["mode"], elapsed))
        _out("  " + cons["summary"])
        for r in bundle["results"]:
            _out("  - %s / %s | 风险 %s | findings %d | %s ms | tokens %s" % (
                r.get("provider"), r.get("model", ""), r.get("risk_level", "?"),
                len(r.get("findings", [])), r.get("latency_ms", 0),
                (r.get("usage") or {}).get("total_tokens", "—")))
            for f in r.get("findings", []):
                _out("      [%s] %s" % (f["severity"], f["title"]))
            if r.get("parse_error"):
                _out("      ⚠ 模型回复未解析为 JSON，已保留原文（见 --json 输出的 raw_text）")
        for e in bundle["errors"]:
            _out("  ✗ %s(%s): %s" % (e.get("provider"), e.get("model", ""), e.get("message")))
        if offline or provider == "offline":
            _out("  （离线规则评审：未发起任何网络请求）")

    if args.json:
        _write_file(args.json, render_bundle_json(ev, bundle) + "\n")
        if not args.quiet:
            _out("  JSON 已写入: %s" % args.json)
    if args.html:
        svg = render_svg(d, ev["board"].get("width_mm"), ev["board"].get("height_mm"))
        title = "%s · BoardLens 评审报告" % Path(meta["name"]).stem
        _write_file(args.html, render_report_html(ev, bundle, svg, title=title))
        if not args.quiet:
            _out("  HTML 已写入: %s" % args.html)
    if args.md:
        _write_file(args.md, render_report_markdown(ev, bundle))
        if not args.quiet:
            _out("  Markdown 已写入: %s" % args.md)
    return 3 if all_failed else 0


def cmd_review(args):
    return _run_review_cmd(args)


def cmd_compare(args):
    if not args.offline and args.provider in (None, "auto"):
        args.provider = "all"
    return _run_review_cmd(args)


def cmd_ask(args):
    question = " ".join(args.question).strip()
    if not question:
        _out("请提供问题，例如：python -m boardlens ask \"为什么 U2 要反装？\"")
        return 2
    offline = args.offline or os.environ.get("BOARDLENS_OFFLINE") == "1"
    res = ask_question(question, provider="offline" if offline else args.provider,
                       top_k=args.top_k, root=ROOT, model=args.model, offline=offline)
    if args.json:
        _write_file(args.json, json.dumps(res, ensure_ascii=False, indent=2) + "\n")
    if not args.quiet:
        mode = {"online": "在线 · %s / %s" % (res.get("label", res.get("provider")), res.get("model")),
                "offline": "离线检索", "offline(auto)": "未配置模型 → 离线检索",
                "error": "模型调用失败 → 降级为检索结果"}.get(res["mode"], res["mode"])
        _out("问答 · %s · 命中 %d 个片段" % (mode, res.get("retrieved", 0)))
        _out("")
        _out(res["answer"])
        if res.get("sources"):
            _out("")
            _out("出处:")
            for s in res["sources"]:
                _out("  [%d] %s  (score %.3f)" % (s["n"], s["source"], s["score"]))
        if res.get("error"):
            _out("")
            _out("错误: %s" % res["error"])
    return 3 if res["mode"] == "error" else 0


def cmd_web(args):
    from .web.server import serve
    return serve(host=args.host, port=args.port, dump_path=args.dump, root=ROOT,
                 title=args.title, board_size=_parse_board_size(args.board_size),
                 open_browser=args.open)


# --------------------------------------------------------------------------
# selftest
# --------------------------------------------------------------------------
class _Check:
    def __init__(self):
        self.rows = []

    def run(self, name, fn):
        t0 = time.time()
        try:
            detail = fn() or ""
            self.rows.append((True, name, detail, time.time() - t0))
        except Exception as e:  # noqa: BLE001
            self.rows.append((False, name, "%s: %s" % (type(e).__name__, e), time.time() - t0))

    def report(self, title):
        _out(title)
        for ok, name, detail, dt in self.rows:
            _out("  [%s] %-34s %.2fs  %s" % ("PASS" if ok else "FAIL", name, dt, detail))
        passed = sum(1 for r in self.rows if r[0])
        _out("  合计：%d/%d 通过" % (passed, len(self.rows)))
        return passed == len(self.rows)


def cmd_selftest(args):
    c = _Check()
    dump_path = Path(args.dump) if args.dump else DEFAULT_DUMP
    state = {}

    def t_dump():
        d, meta = load_dump(dump_path)
        state["d"], state["meta"] = d, meta
        return "%s (%d bytes, sha256 %s…)" % (meta["name"], meta["bytes"], meta["sha256"][:12])

    def t_audit():
        ev = audit(state["d"], state["meta"]["name"], state["meta"], board_size=_parse_board_size(args.board_size))
        state["ev"] = ev
        s, st = ev["summary"], ev["stats"]
        assert st["nets"] == ev["connectivity"]["net_count"]
        assert ev["drc"]["sum"] == ev["drc"]["total"], "DRC 分组之和应等于 drcTotal"
        assert s["verdict"] in ("PASS", "PASS_WITH_WARNINGS", "FAIL")
        assert ev["connectivity"]["open_count"] == len(ev["connectivity"]["open_nets"])
        return "verdict=%s score=%d comps=%d pads=%d lines=%d vias=%d nets=%d open=%d" % (
            s["verdict"], s["score"], st["comps"], st["pads"], st["lines"], st["vias"],
            st["nets"], ev["connectivity"]["open_count"])

    def t_digest():
        txt = evidence_digest(state["ev"])
        assert "BoardLens 本地审计证据" in txt and "问题清单" in txt
        return "%d chars" % len(txt)

    def t_svg():
        svg = render_svg(state["d"], state["ev"]["board"].get("width_mm"), state["ev"]["board"].get("height_mm"))
        assert svg.startswith("<svg") and svg.endswith("</svg>") and "<line" in svg
        state["svg"] = svg
        return "%d chars" % len(svg)

    def t_offline_review():
        r = offline_review(state["ev"])
        assert r["ok"] and r["provider"] == "offline" and isinstance(r["findings"], list)
        state["offline"] = r
        return "risk=%s findings=%d" % (r["risk_level"], len(r["findings"]))

    def t_json_extract():
        a = extract_json_object('前缀文字 ```json\n{"summary":"x","findings":[]}\n``` 后缀')
        assert a and a["summary"] == "x", a
        b = extract_json_object('noise {"summary": "含 } 与 { 的字符串", "next_actions": ["a"]} tail')
        assert b and b["next_actions"] == ["a"], b
        assert extract_json_object("完全不是 JSON") is None
        return "fenced / prose / invalid 三种情况均正确"

    def t_consensus():
        a = {"provider": "zhipu", "ok": True, "risk_level": "medium", "findings": [
            {"severity": "warning", "category": "consistency", "title": "x"}], "next_actions": ["同步原理图", "复验 DRC"], "usage": {}}
        b = {"provider": "deepseek", "ok": True, "risk_level": "low", "findings": [
            {"severity": "info", "category": "consistency", "title": "y"},
            {"severity": "info", "category": "dfm", "title": "z"}], "next_actions": ["同步原理图"], "usage": {}}
        cons = build_consensus([a, b])
        assert cons["shared_categories"] == ["consistency"], cons["shared_categories"]
        assert cons["consensus_actions"][0]["text"] == "同步原理图" and cons["consensus_actions"][0]["count"] == 2
        return "一致类别=%s 一致率=%s 最高风险=%s" % (cons["shared_categories"], cons["agreement_ratio"], cons["risk_level"])

    def t_diff():
        same = diff_dumps(state["d"], copy.deepcopy(state["d"]), state["meta"], state["meta"])
        assert same["verdict"] == "UNCHANGED", same["verdict"]
        tiny = {"comps": [], "pads": [], "lines": [], "vias": [], "pours": 0, "strs": [], "objs": [],
                "drcTotal": 0, "groups": []}
        tiny["pads"] = [
            {"id": "p1", "n": "1", "net": "NET_A", "x": 0, "y": 0, "rot": 0, "pad": ["RECT", 40, 40, 0], "layer": 1},
            {"id": "p2", "n": "2", "net": "NET_A", "x": 400, "y": 0, "rot": 0, "pad": ["RECT", 40, 40, 0], "layer": 1},
        ]
        tiny["lines"] = [{"id": "l1", "net": "NET_A", "layer": 1, "x1": 0, "y1": 0, "x2": 400, "y2": 0, "w": 10}]
        broken = copy.deepcopy(tiny)
        broken["lines"] = []
        df = diff_dumps(tiny, broken)
        assert df["verdict"] == "REGRESSED" and "NET_A" in df["nets"]["newly_open"], df["summary"]
        return "自比 UNCHANGED；删走线 → REGRESSED（NET_A 新增 OPEN）"

    def t_knowledge():
        kb = KnowledgeBase(ROOT).load()
        st = kb.stats()
        assert st["chunks"] > 0, "没有加载到任何文档"
        hits = kb.search("为什么 U2 要反装", top_k=3)
        assert hits, "检索无结果"
        return "%d 文件 / %d 块 / 词项 %d；示例命中 %s" % (st["sources"], st["chunks"], st["terms"], hits[0]["source"])

    def t_report():
        bundle = {"mode": "offline", "requested": ["offline"], "results": [state["offline"]],
                  "errors": [], "consensus": build_consensus([state["offline"]])}
        html = render_report_html(state["ev"], bundle, state["svg"], title="selftest")
        assert html.startswith("<!DOCTYPE html>") and "BoardLens" in html and "<svg" in html
        md = render_report_markdown(state["ev"], bundle)
        assert md.startswith("# ") and "本地检查项" in md
        return "html %d chars / md %d chars" % (len(html), len(md))

    def t_web():
        import threading
        import urllib.request
        from .web.server import make_server
        httpd = make_server("127.0.0.1", 0, dump_path=dump_path, root=ROOT, title="selftest")
        th = threading.Thread(target=httpd.serve_forever, daemon=True)
        th.start()
        try:
            base = "http://127.0.0.1:%d" % httpd.server_address[1]
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            with opener.open(base + "/api/health", timeout=10) as r:
                assert json.loads(r.read().decode("utf-8"))["ok"]
            req = urllib.request.Request(base + "/api/review", data=json.dumps({"provider": "offline"}).encode("utf-8"),
                                         headers={"Content-Type": "application/json"}, method="POST")
            with opener.open(req, timeout=30) as r:
                j = json.loads(r.read().decode("utf-8"))
            assert j["ok"] and j["review"]["mode"] == "offline"
            return "health + 离线评审接口 OK"
        finally:
            httpd.shutdown()
            httpd.server_close()

    c.run("读取 dump", t_dump)
    if state.get("d"):
        c.run("本地确定性审计", t_audit)
        c.run("证据摘要（模型输入）", t_digest)
        c.run("SVG 版图渲染", t_svg)
        c.run("离线规则评审", t_offline_review)
        c.run("改板差异对比", t_diff)
        c.run("模型 JSON 提取与容错", t_json_extract)
        c.run("多模型共识合并", t_consensus)
        c.run("文档检索（BM25）", t_knowledge)
        c.run("HTML / Markdown 报告", t_report)
        c.run("Web 工作台接口", t_web)
    ok = c.report("BoardLens 自检（离线部分）")

    if args.live:
        _out("")
        _out("实时模型连通性检查（会发起真实网络请求并消耗少量额度）")
        configs = all_configs(root=ROOT)
        any_live = False
        for cfg in configs.values():
            if not cfg.configured:
                continue
            any_live = True
            t0 = time.time()
            try:
                models = list_models(cfg, timeout=20)
                resp = chat_completion(cfg, [{"role": "user", "content": "请只回复两个字符：通过"}],
                                       temperature=cfg.temperature, max_tokens=args.live_max_tokens, timeout=90, retries=0)
                text = (resp["text"] or resp["reasoning"] or "").strip()
                dt = time.time() - t0
                used = "content" if resp["text"] else "reasoning_content"
                _out("  [PASS] %-8s %-28s %.1fs  models=%d  finish=%s  %s=%r" % (
                    cfg.provider, cfg.model, dt, len(models), resp["finish_reason"], used, text[:60]))
            except LLMError as e:
                _out("  [FAIL] %-8s %-28s %.1fs  %s" % (cfg.provider, cfg.model, time.time() - t0, e))
                ok = False
        if not any_live:
            _out("  [SKIP] 未检测到任何已配置的模型 API Key（ZHIPU_API_KEY / DEEPSEEK_API_KEY / MOONSHOT_API_KEY / BOARDLENS_API_KEY）")
    return 0 if ok else 1


# --------------------------------------------------------------------------
# 参数解析
# --------------------------------------------------------------------------
def build_parser():
    p = argparse.ArgumentParser(
        prog="boardlens",
        description="BoardLens · 板鉴 —— 面向嘉立创 EDA 专业版的本地审计 + 多模型 AI PCB 评审工作台（纯标准库）",
        epilog="示例：python -m boardlens audit ｜ python -m boardlens compare --html report.html ｜ python -m boardlens web --open",
    )
    p.add_argument("--version", action="version", version="BoardLens " + __version__)
    sub = p.add_subparsers(dest="command", metavar="command")

    sp = sub.add_parser("audit", help="本地确定性审计（不联网）")
    sp.add_argument("--dump", help="PCB dump JSON 路径（默认 data/dump10.json）")
    sp.add_argument("--board-size", help="板框 宽x高（mm），缺省自动推算")
    sp.add_argument("--json", help="输出证据包 JSON 到该路径")
    sp.add_argument("--svg", help="输出版图 SVG 到该路径")
    sp.add_argument("--digest", help="输出给模型看的压缩证据文本到该路径")
    sp.add_argument("--quiet", action="store_true", help="不打印文本摘要")
    sp.set_defaults(func=cmd_audit)

    sp = sub.add_parser("diff", help="对比两份 dump：改板前后差异与回归判断（不联网）")
    sp.add_argument("old", help="旧版 dump JSON 路径")
    sp.add_argument("new", help="新版 dump JSON 路径")
    sp.add_argument("--json", help="把差异 JSON 写入该路径")
    sp.add_argument("--md", help="把差异 Markdown 报告写入该路径")
    sp.add_argument("--quiet", action="store_true", help="不打印文本摘要")
    sp.set_defaults(func=cmd_diff)

    sp = sub.add_parser("providers", help="查看模型提供方配置状态（不显示 Key）")
    sp.add_argument("--json", action="store_true", help="以 JSON 输出")
    sp.set_defaults(func=cmd_providers)

    sp = sub.add_parser("review", help="AI 评审（单模型 / 多模型 / 离线）并导出报告")
    _review_common(sp, provider_default="auto")
    sp.set_defaults(func=cmd_review)

    sp = sub.add_parser("compare", help="多模型共识对比（默认全部已配置模型）")
    _review_common(sp, provider_default="auto")
    sp.set_defaults(func=cmd_compare)

    sp = sub.add_parser("ask", help="检索项目文档并带出处回答")
    sp.add_argument("question", nargs="+", help="问题文本（可加引号）")
    sp.add_argument("--provider", default="auto", help="auto / zhipu / deepseek / moonshot / custom / offline")
    sp.add_argument("--model", help="覆盖模型名")
    sp.add_argument("--top-k", type=int, default=5, help="检索片段数（默认 5）")
    sp.add_argument("--offline", action="store_true", help="仅检索，不调用模型")
    sp.add_argument("--json", help="把结果 JSON 写入该路径")
    sp.add_argument("--quiet", action="store_true", help="不打印答案")
    sp.set_defaults(func=cmd_ask)

    sp = sub.add_parser("web", help="启动本地 Web 工作台（默认 http://127.0.0.1:8765/）")
    sp.add_argument("--host", default="127.0.0.1", help="监听地址（默认仅本机）")
    sp.add_argument("--port", type=int, default=8765, help="端口（默认 8765）")
    sp.add_argument("--dump", help="PCB dump JSON 路径（默认 data/dump10.json）")
    sp.add_argument("--board-size", help="板框 宽x高（mm），缺省自动推算")
    sp.add_argument("--title", default="WindTune C3", help="工作台标题")
    sp.add_argument("--open", action="store_true", help="启动后自动打开浏览器")
    sp.set_defaults(func=cmd_web)

    sp = sub.add_parser("selftest", help="自检：离线全链路 + 可选 --live 真实模型检查")
    sp.add_argument("--dump", help="PCB dump JSON 路径（默认 data/dump10.json）")
    sp.add_argument("--board-size", help="板框 宽x高（mm）")
    sp.add_argument("--live", action="store_true", help="额外对所有已配置模型发起真实请求（会消耗少量额度）")
    sp.add_argument("--live-max-tokens", type=int, default=1024, help="live 检查的 max_tokens（默认 1024）")
    sp.set_defaults(func=cmd_selftest)
    return p


def main(argv=None):
    _utf8_stdio()
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "func", None):
        parser.print_help()
        return 0
    try:
        return int(args.func(args) or 0)
    except ConfigError as e:
        print("配置错误：%s" % e, file=sys.stderr)
        return 2
    except LLMError as e:
        print("模型调用失败：%s" % e, file=sys.stderr)
        return 3
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())

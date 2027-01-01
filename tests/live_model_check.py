# -*- coding: utf-8 -*-
"""真实模型连通性与端到端验证脚本（需要你自备 API Key，会消耗少量额度）。

与 tests/test_boardlens_*.py 不同，本脚本会**真实访问**模型端点，因此默认不随 unittest 自动运行。
未配置任何 Key 时自动跳过（退出码 0），可安全放进 CI 定时任务。

用法（PowerShell）：
    $env:ZHIPU_API_KEY = "你的智谱 Key"
    $env:DEEPSEEK_API_KEY = "你的 DeepSeek Key"
    python tests/live_model_check.py --provider all --out docs/validation

每个已配置的提供方依次执行：
    1. GET /models              —— 列出账户可用模型，核对默认模型是否在列表中
    2. 单模型 PCB 评审           —— 用真实 dump 证据包调用 Agent，要求严格 JSON 输出
    3. 文档问答                  —— 追问项目文档，检查是否带 [编号] 引用
结果（不含任何 Key）写入 --out 目录：<provider>_<model>.json 与 summary.md
"""
import argparse
import json
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from boardlens import __version__  # noqa: E402
from boardlens.core.audit import audit, load_dump  # noqa: E402
from boardlens.llm.client import LLMError, list_models  # noqa: E402
from boardlens.llm.config import all_configs, resolve_config  # noqa: E402
from boardlens.llm.review import (  # noqa: E402
    _context_excerpts, ask, build_consensus, review_with_config,
)

ASK_QUESTION = "为什么 U2 要反装？现在项目还有哪些没做？"


def _utf8_stdio():
    for name in ("stdout", "stderr"):
        s = getattr(sys, name, None)
        if s is not None and hasattr(s, "reconfigure"):
            try:
                s.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def check_one(cfg, evidence, question, max_tokens, timeout):
    rec = {"provider": cfg.provider, "label": cfg.label, "base_url": cfg.base_url, "model": cfg.model,
           "started_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "ok": False}
    t0 = time.time()
    # 1) /models
    try:
        models = list_models(cfg, timeout=min(timeout, 30), retries=0)
        rec["models_endpoint"] = {"ok": True, "count": len(models), "models": models,
                                  "default_model_in_list": cfg.model in models}
    except LLMError as e:
        rec["models_endpoint"] = {"ok": False, "status": e.status, "error": str(e)}
    # 2) 单模型评审（带项目文档摘录）
    try:
        ctx = _context_excerpts(root=REPO)
        r = review_with_config(evidence, cfg, context=ctx, max_tokens=max_tokens, timeout=timeout)
        r["provider"] = cfg.provider
        r["label"] = cfg.label
        rec["review"] = r
        rec["ok"] = not r.get("parse_error")
        if r.get("parse_error"):
            rec["error"] = "模型回复未能解析为 JSON（可能 max_tokens 被推理过程耗尽，可调大 --max-tokens）"
    except LLMError as e:
        rec["review_error"] = e.to_dict()
        rec["error"] = str(e)
    # 3) 文档问答
    try:
        a = ask(question, provider=cfg.provider, model=None, root=REPO, max_tokens=min(max_tokens, 2048),
                timeout=timeout)
        rec["ask"] = {k: a.get(k) for k in ("mode", "provider", "model", "answer", "retrieved", "usage",
                                             "latency_ms", "error", "status")}
        rec["ask"]["sources"] = [s["source"] for s in a.get("sources", [])]
    except Exception as e:  # noqa: BLE001
        rec["ask"] = {"mode": "error", "error": "%s: %s" % (type(e).__name__, e)}
    rec["elapsed_s"] = round(time.time() - t0, 1)
    return rec


def _write_text(path, text):
    """以 LF 写文件；不用 Path.write_text(newline=...)，该参数 Python 3.10 才加入。"""
    with open(str(path), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def _md_escape(s):
    return str(s or "").replace("|", "\\|").replace("\n", " ")


def write_summary(out_dir, records, evidence):
    st = evidence["stats"]
    s = evidence["summary"]
    lines = [
        "# BoardLens 真实模型验证记录",
        "",
        "- 工具版本：BoardLens v%s" % __version__,
        "- 生成时间：%s" % time.strftime("%Y-%m-%d %H:%M:%S %z"),
        "- 验证对象：`data/dump10.json`（WindTune C3，%d 元件 / %d 焊盘 / %d 走线 / %d 过孔 / %d 网络；"
        "本地审计判定 %s，评分 %d/100）" % (st["comps"], st["pads"], st["lines"], st["vias"], st["nets"],
                                     s["verdict"], s["score"]),
        "- 说明：以下为脚本 `tests/live_model_check.py` 自动生成的真实调用记录；API Key 仅从环境变量读取，不写入任何文件。",
        "",
        "| Provider | 模型 | /models | 评审解析 | 风险等级 | 发现数 | 评审耗时 | tokens | 问答模式 | 结果 |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for rec in records:
        rv = rec.get("review") or {}
        u = rv.get("usage") or {}
        me = rec.get("models_endpoint") or {}
        ask_mode = (rec.get("ask") or {}).get("mode", "—")
        me_txt = ("%d 个模型%s" % (me.get("count", 0), "" if me.get("default_model_in_list", True) else "（默认模型不在列表）")
                  if me.get("ok") else "失败：%s" % _md_escape(me.get("error", ""))[:60])
        parse_txt = "成功" if rec.get("ok") else "失败：%s" % _md_escape(rec.get("error", ""))[:60]
        lines.append("| %s | `%s` | %s | %s | %s | %s | %s ms | %s | %s | %s |" % (
            rec["provider"], rec["model"], me_txt, parse_txt, rv.get("risk_level", "—"),
            len(rv.get("findings", [])) if rv else "—", rv.get("latency_ms", "—"),
            u.get("total_tokens", "—"), ask_mode, "PASS" if rec.get("ok") else "FAIL"))
    lines.append("")
    for rec in records:
        rv = rec.get("review")
        lines.append("## %s / `%s`" % (rec["provider"], rec["model"]))
        lines.append("")
        if not rv:
            lines.append("- 评审调用失败：%s" % rec.get("error", "未知错误"))
        else:
            lines.append("- 端到端耗时：%s s；评审延迟：%s ms；finish_reason=`%s`；reasoning 字符数：%s" % (
                rec.get("elapsed_s"), rv.get("latency_ms"), rv.get("finish_reason"), rv.get("reasoning_chars")))
            lines.append("- usage：`%s`" % json.dumps(rv.get("usage") or {}, ensure_ascii=False))
            lines.append("- 总体结论：%s" % rv.get("summary", ""))
            lines.append("- 风险等级：**%s**" % rv.get("risk_level", "?"))
            lines.append("")
            lines.append("| 级别 | 类别 | 发现 | 证据 | 建议 |")
            lines.append("|---|---|---|---|---|")
            for f in rv.get("findings", []):
                lines.append("| %s | %s | %s | %s | %s |" % (
                    f["severity"], f["category"], _md_escape(f["title"]), _md_escape(f["evidence"]),
                    _md_escape(f["suggestion"])))
            lines.append("")
            lines.append("下一步：")
            for a in rv.get("next_actions", []):
                lines.append("- %s" % a)
            if rv.get("parse_error"):
                lines.append("")
                lines.append("原始回复（未能解析为 JSON）：")
                lines.append("")
                lines.append("```")
                lines.append(rv.get("raw_text", "")[:2000])
                lines.append("```")
        ask_res = rec.get("ask") or {}
        lines.append("")
        lines.append("文档问答（%s）：%s" % (ask_res.get("mode", "—"), _md_escape(ask_res.get("answer", ""))[:500]))
        lines.append("")
    _write_text(out_dir / "summary.md", "\n".join(lines) + "\n")


def main(argv=None):
    _utf8_stdio()
    ap = argparse.ArgumentParser(description="BoardLens 真实模型验证（需要 ZHIPU_API_KEY / DEEPSEEK_API_KEY）")
    ap.add_argument("--provider", default="all", help="zhipu / deepseek / moonshot / custom / all / 逗号分隔")
    ap.add_argument("--model", help="覆盖模型名（只对单个 provider 有意义）")
    ap.add_argument("--dump", default=str(REPO / "data" / "dump10.json"))
    ap.add_argument("--out", default=str(REPO / "docs" / "validation"), help="结果输出目录")
    ap.add_argument("--max-tokens", type=int, default=8192, help="评审 max_tokens（推理模型建议 ≥ 4096）")
    ap.add_argument("--timeout", type=float, default=180.0, help="单次请求超时秒数")
    ap.add_argument("--question", default=ASK_QUESTION)
    ap.add_argument("--no-write", action="store_true", help="只打印，不写文件")
    args = ap.parse_args(argv)

    names = [n.strip().lower() for n in args.provider.replace("，", ",").split(",") if n.strip()]
    configs = all_configs(root=REPO)
    if "all" in names or not names:
        selected = [c for c in configs.values() if c.configured]
    else:
        selected = []
        for n in names:
            if n not in configs:
                print("未知 provider：%s" % n)
                return 2
            if not configs[n].configured:
                print("[SKIP] %s 未配置 API Key（%s）" % (n, configs[n].public()["env_key"]))
                continue
            selected.append(configs[n])
    if not selected:
        print("未检测到任何已配置的模型 API Key，跳过真实模型验证。")
        print("请设置 ZHIPU_API_KEY / DEEPSEEK_API_KEY（或在仓库根目录 .env 写入）后重试。")
        return 0
    if args.model:
        if len(selected) != 1:
            print("--model 只能与单个 provider 一起使用")
            return 2
        selected[0].model = args.model
        selected[0].timeout_s = args.timeout

    d, meta = load_dump(args.dump)
    evidence = audit(d, meta["name"], meta)
    out_dir = Path(args.out)
    records = []
    for cfg in selected:
        print("== 正在验证 %s / %s ..." % (cfg.provider, cfg.model))
        rec = check_one(cfg, evidence, args.question, args.max_tokens, args.timeout)
        records.append(rec)
        rv = rec.get("review") or {}
        if rec.get("ok"):
            print("   [PASS] 评审解析成功：risk=%s findings=%d latency=%s ms tokens=%s" % (
                rv.get("risk_level"), len(rv.get("findings", [])), rv.get("latency_ms"),
                (rv.get("usage") or {}).get("total_tokens")))
        else:
            print("   [FAIL] %s" % rec.get("error"))
            if rv.get("raw_text"):
                print("   原始回复片段：%r" % rv["raw_text"][:200])
        if not args.no_write:
            out_dir.mkdir(parents=True, exist_ok=True)
            safe = "".join(c if c.isalnum() or c in "-_." else "_" for c in cfg.model)
            _write_text(out_dir / ("%s_%s.json" % (cfg.provider, safe)),
                        json.dumps(rec, ensure_ascii=False, indent=2) + "\n")
    if not args.no_write:
        write_summary(out_dir, records, evidence)
        print("结果已写入：%s" % out_dir)
    return 0 if all(r.get("ok") for r in records) else 3


if __name__ == "__main__":
    sys.exit(main())

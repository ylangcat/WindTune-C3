# -*- coding: utf-8 -*-
"""AI 评审编排：单模型评审、离线规则评审、多模型共识对比、文档问答。"""
import json
import re

from ..core.audit import evidence_digest
from .client import LLMError, chat_completion
from .config import (ORDERED_PROVIDERS, ConfigError, all_configs, resolve_config, select_providers)
from .prompts import build_ask_messages, build_review_messages

SEVERITIES = ("info", "warning", "error")
CATEGORIES = ("connectivity", "drc", "process", "dfm", "consistency", "other")
RISK_LEVELS = ("low", "medium", "high")
CATEGORY_LABELS = {
    "connectivity": "连通性", "drc": "DRC / 规则", "process": "工艺能力",
    "dfm": "DFM / 可制造性", "consistency": "原理图 / 一致性", "other": "其他",
}
RISK_RANK = {"unknown": 0, "low": 1, "medium": 2, "high": 3}
SEV_RANK = {"info": 0, "warning": 1, "error": 2}


# --------------------------------------------------------------------------
# JSON 提取与规范化
# --------------------------------------------------------------------------
def _iter_json_objects(text):
    """从文本中依次找出大括号配平的 JSON 对象片段（处理字符串内的括号与转义）。"""
    n = len(text)
    i = 0
    while i < n:
        if text[i] != "{":
            i += 1
            continue
        depth, in_str, esc, j = 0, False, False, i
        while j < n:
            ch = text[j]
            if in_str:
                if esc:
                    esc = False
                elif ch == "\\":
                    esc = True
                elif ch == '"':
                    in_str = False
            else:
                if ch == '"':
                    in_str = True
                elif ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
                    if depth == 0:
                        yield text[i:j + 1]
                        break
            j += 1
        i += 1


def extract_json_object(text):
    """从模型回复中提取第一个可解析的 JSON 对象；失败返回 None。"""
    if not text or not isinstance(text, str):
        return None
    t = text.strip()
    fenced = re.match(r"^```[a-zA-Z0-9_-]*\s*\n?([\s\S]*?)\n?```\s*$", t)
    if fenced:
        t = fenced.group(1).strip()
    try:
        obj = json.loads(t)
        if isinstance(obj, dict):
            return obj
    except Exception:
        pass
    for cand in list(_iter_json_objects(t))[:8]:
        try:
            obj = json.loads(cand)
            if isinstance(obj, dict):
                return obj
        except Exception:
            continue
    return None


def _as_str(x, limit=2000):
    if x is None:
        return ""
    if isinstance(x, (list, tuple)):
        return "；".join(_as_str(i, 300) for i in x)[:limit]
    return str(x).strip()[:limit]


def normalize_review(j):
    """把任意 dict 规范成统一结构（字段缺失/取值非法时给安全默认值）。"""
    if not isinstance(j, dict):
        j = {}
    risk = str(j.get("risk_level", "")).strip().lower()
    if risk not in RISK_LEVELS:
        risk = "medium"
    findings = []
    raw_findings = j.get("findings")
    if isinstance(raw_findings, list):
        for f in raw_findings:
            if not isinstance(f, dict):
                continue
            sev = str(f.get("severity", "")).strip().lower()
            if sev not in SEVERITIES:
                sev = "info"
            cat = str(f.get("category", "")).strip().lower()
            if cat not in CATEGORIES:
                cat = "other"
            title = _as_str(f.get("title"), 200)
            if not title and not f.get("evidence") and not f.get("suggestion"):
                continue
            findings.append({
                "severity": sev, "category": cat, "title": title or "（未命名发现）",
                "evidence": _as_str(f.get("evidence"), 800),
                "suggestion": _as_str(f.get("suggestion"), 800),
            })
    findings.sort(key=lambda f: -SEV_RANK.get(f["severity"], 0))
    actions = []
    raw_actions = j.get("next_actions")
    if isinstance(raw_actions, list):
        for a in raw_actions:
            s = _as_str(a, 300)
            if s:
                actions.append(s)
    elif isinstance(raw_actions, str):
        actions = [s.strip() for s in raw_actions.splitlines() if s.strip()][:5]
    summary = _as_str(j.get("summary"), 600)
    return {"summary": summary, "risk_level": risk, "findings": findings[:12],
            "next_actions": actions[:6]}


def parse_review(text, provider="", model=""):
    """解析模型回复文本；失败时返回带 parse_error 的降级结构（不抛异常）。"""
    obj = extract_json_object(text)
    if obj is None:
        return {
            "summary": "模型回复未能解析为 JSON（已保留原文，可供人工查看）。",
            "risk_level": "unknown", "findings": [], "next_actions": [],
            "parse_error": True, "raw_text": (text or "")[:3000],
            "provider": provider, "model": model,
        }
    norm = normalize_review(obj)
    norm.update({"parse_error": False, "raw_text": "", "provider": provider, "model": model})
    return norm


# --------------------------------------------------------------------------
# 离线规则评审（不调用任何模型，用于无 Key / 断网环境）
# --------------------------------------------------------------------------
def offline_review(evidence):
    """把确定性问题清单映射成评审结构：结果完全可复现。"""
    findings = []
    for it in evidence.get("issues", []):
        cat = it.get("category", "other")
        if cat not in CATEGORIES:
            cat = "other"
        sev = it.get("severity", "info")
        if sev not in SEVERITIES:
            sev = "info"
        findings.append({
            "severity": sev, "category": cat,
            "title": "%s：%s" % (CATEGORY_LABELS[cat], it.get("title", "")),
            "evidence": it.get("detail", ""),
            "suggestion": it.get("suggestion", ""),
        })
    findings.sort(key=lambda f: -SEV_RANK.get(f["severity"], 0))
    actions = []
    for f in findings:
        s = (f["suggestion"] or "").strip()
        if s and s not in actions:
            actions.append(s)
    s = evidence["summary"]
    if s["errors"]:
        risk = "high"
        text = "离线规则评审：存在 %d 个阻断问题（错误），不建议直接投板；请先处理错误项。" % s["errors"]
    elif s["warnings"]:
        risk = "medium"
        text = "离线规则评审：无阻断性错误，但有 %d 项警告需要人工确认（评分 %d/100）；" \
               "设计数据可制造，遗留项按建议闭环。" % (s["warnings"], s["score"])
    else:
        risk = "low"
        text = "离线规则评审：全部本地检查通过（评分 %d/100）。" % s["score"]
    if not actions:
        actions = ["按上电顺序分轨验证电源，再逐项完成硬件验收。"]
    return {
        "provider": "offline", "label": "离线规则引擎", "model": "rule-engine",
        "ok": True, "summary": text, "risk_level": risk, "findings": findings[:12],
        "next_actions": actions[:5], "usage": {}, "latency_ms": 0,
        "finish_reason": "offline", "parse_error": False, "raw_text": "",
    }


# --------------------------------------------------------------------------
# 单模型 / 多模型评审
# --------------------------------------------------------------------------
def _context_excerpts(question="已知限制 待回货 固件 天线 未验证", root=None, top_k=3):
    """用本地检索给模型补充少量项目背景（失败时静默返回空串）。"""
    try:
        from ..core.knowledge import KnowledgeBase
        kb = KnowledgeBase(root).load()
        rows = kb.search(question, top_k=top_k)
        parts = []
        for i, r in enumerate(rows, 1):
            parts.append("[%d] %s：%s" % (i, r["source"], r["snippet"][:260]))
        return "\n".join(parts)
    except Exception:
        return ""


def review_with_config(evidence, cfg, context="", max_tokens=8192, timeout=None,
                       temperature=None):
    """对一个已配置的 ProviderConfig 执行评审，返回结果 dict（失败抛 LLMError）。

    temperature=None 时使用该 provider 的配置温度（ProviderConfig.temperature；
    如 Kimi K3 只接受 1，内置 moonshot 默认即 1）。
    max_tokens 默认 8192：DeepSeek v4 / Kimi K3 等推理模型的思考过程也计入该上限，
    设得过小（如 4096）会被截断（finish_reason=length）导致 JSON 不完整。
    """
    if temperature is None:
        temperature = cfg.temperature
    digest = evidence_digest(evidence)
    messages = build_review_messages(digest, context)
    resp = chat_completion(cfg, messages, temperature=temperature, max_tokens=max_tokens,
                           timeout=timeout)
    parsed = parse_review(resp["text"], provider=cfg.provider, model=resp["model"])
    if parsed.get("parse_error") and resp.get("finish_reason") == "length":
        parsed["truncated"] = True
        parsed["summary"] = ("模型输出达到 max_tokens 上限被截断（finish_reason=length），未能解析为 JSON；"
                             "请调大 --max-tokens（推理模型建议 ≥ 8192）后重试。")
    parsed.update({
        "provider": cfg.provider, "label": cfg.label, "model": resp["model"], "ok": True,
        "usage": resp["usage"], "latency_ms": resp["latency_ms"],
        "finish_reason": resp["finish_reason"], "reasoning_chars": len(resp.get("reasoning") or ""),
    })
    return parsed


def run_review(evidence, provider="auto", model=None, context="", root=None, base_dir=None,
               offline=False, max_tokens=8192, timeout=None, temperature=None,
               environ=None, load_dotenv=True, include_context=True, model_overrides=None):
    """统一评审入口。

    provider:
      "offline"           仅离线规则评审（0 网络请求）
      "zhipu" / "deepseek" / "moonshot" / "custom"  单模型
      "all" / "zhipu,deepseek"         多模型（已配置的全部参与，未配置的记入 errors）
      "auto"（默认）       使用已配置的模型；一个都没配置时自动降级为离线规则评审
    temperature=None 时各模型使用自己的配置温度（ProviderConfig.temperature）。
    返回 bundle: {mode, requested, results[], errors[], consensus{}}
    """
    context_text = context
    if include_context and not context_text and not offline:
        context_text = _context_excerpts(root=root)

    requested = [] if provider in (None, "auto") else (
        [p.strip() for p in str(provider).replace("，", ",").split(",") if p.strip()])
    want_offline = offline or provider == "offline"

    results, errors = [], []
    if want_offline:
        results.append(offline_review(evidence))
        return {"mode": "offline", "requested": ["offline"], "results": results,
                "errors": [], "consensus": build_consensus(results)}

    configs = all_configs(root=root, environ=environ, load_dotenv=load_dotenv,
                          model_overrides=model_overrides or {})
    if model:
        for cfg in configs.values():
            if cfg.provider in requested or (not requested and cfg.configured):
                cfg.model = model

    if provider in (None, "auto"):
        selected = [configs[k] for k in ORDERED_PROVIDERS if configs[k].configured]
        if not selected:
            results.append(offline_review(evidence))
            return {"mode": "offline(auto)", "requested": [], "results": results,
                    "errors": [], "consensus": build_consensus(results)}
        missing = []
    else:
        selected, missing = select_providers(requested, configs=configs)
        for cfg in missing:
            errors.append({"provider": cfg.provider, "model": cfg.model, "status": None,
                           "message": "未配置 %s 的 API Key（环境变量 %s），已跳过" % (
                               cfg.label, cfg.provider.upper() + "_API_KEY")})
        if not selected:
            raise ConfigError("指定的 provider 均未配置 API Key：%s。请设置环境变量，或改用 --provider offline / auto。" % (
                ", ".join("%s(%s_API_KEY)" % (c.provider, c.provider.upper()) for c in missing)))

    for cfg in selected:
        try:
            results.append(review_with_config(evidence, cfg, context=context_text,
                                              max_tokens=max_tokens, timeout=timeout,
                                              temperature=temperature))
        except LLMError as e:
            errors.append({"provider": cfg.provider, "model": cfg.model, "status": e.status,
                           "message": str(e)})

    if not results:
        # 全部调用失败：仍给出离线结果兜底，并把错误带回
        results.append(offline_review(evidence))

    modes = "multi" if len(selected) > 1 else "single"
    return {"mode": modes, "requested": [c.provider for c in selected] or requested,
            "results": results, "errors": errors, "consensus": build_consensus(results)}


def _norm_key(s):
    return re.sub(r"[\s\W_]+", "", (s or "").lower())


def build_consensus(results):
    """汇总多个模型结果：按类别统计一致性、合并 next_actions、给出最高风险。"""
    ok = [r for r in results if r.get("ok") and r.get("provider") != "offline"]
    if not ok:  # 只有离线结果时也做一份单模型共识
        ok = [r for r in results if r.get("ok")]
    models = [{"provider": r["provider"], "model": r.get("model", ""), "label": r.get("label", r["provider"])} for r in ok]
    cats = {}
    order = []
    for r in ok:
        for f in r.get("findings", []):
            cat = f.get("category", "other")
            if cat not in cats:
                cats[cat] = {"category": cat, "label": CATEGORY_LABELS.get(cat, cat),
                             "providers": [], "counts": {},
                             "max_severity": "info"}
                order.append(cat)
            # 同一模型在同一类别下有多条发现时，providers 只记一次、counts 记次数
            if r["provider"] not in cats[cat]["providers"]:
                cats[cat]["providers"].append(r["provider"])
            cats[cat]["counts"][r["provider"]] = cats[cat]["counts"].get(r["provider"], 0) + 1
            if SEV_RANK.get(f.get("severity"), 0) > SEV_RANK.get(cats[cat]["max_severity"], 0):
                cats[cat]["max_severity"] = f.get("severity", "info")
    n = len(ok)
    any_parse_error = any(r.get("parse_error") for r in ok)
    for cat in cats.values():
        cat["agree_count"] = len(cat["providers"])
        cat["agreed"] = cat["agree_count"] >= 2 if n >= 2 else False
    cat_list = sorted([cats[c] for c in order], key=lambda c: (-c["agree_count"], -SEV_RANK[c["max_severity"]], order.index(c["category"])))
    shared = [c["category"] for c in cat_list if c["agreed"]]

    # 合并 next_actions（按规范化文本去重）
    action_map = {}
    for r in ok:
        for a in r.get("next_actions", []):
            k = _norm_key(a)
            if not k:
                continue
            if k not in action_map:
                action_map[k] = {"text": a, "providers": [], "count": 0}
            if r["provider"] not in action_map[k]["providers"]:
                action_map[k]["providers"].append(r["provider"])
                action_map[k]["count"] += 1
    actions = sorted(action_map.values(), key=lambda x: -x["count"])

    risk = "unknown"
    for r in ok:
        if RISK_RANK.get(r.get("risk_level"), 0) > RISK_RANK.get(risk, 0):
            risk = r.get("risk_level", "unknown")
    if risk == "unknown" and any(not r.get("parse_error") for r in ok):
        risk = "medium"

    if n >= 2:
        ratio = round(len(shared) / len(cat_list), 2) if cat_list else 1.0
        if any_parse_error:
            summary = "%d 个模型参与评审（其中 %d 个回复未解析为 JSON）；共同关注类别 %d 个%s；最高风险 %s。" % (
                n, sum(1 for r in ok if r.get("parse_error")), len(shared),
                ("（%s）" % "、".join(CATEGORY_LABELS.get(c, c) for c in shared)) if shared else "",
                risk)
        else:
            summary = "%d 个模型参与评审，类别一致率 %d%%（共同关注 %d 个类别%s）；最高风险等级 %s。" % (
                n, int(ratio * 100), len(shared),
                ("：" + "、".join(CATEGORY_LABELS.get(c, c) for c in shared)) if shared else "",
                risk)
    else:
        ratio = None
        if n == 1:
            p = ok[0]
            if p["provider"] == "offline":
                summary = "离线规则评审（未调用模型）：%s" % p.get("summary", "")
            else:
                summary = "单模型评审：%s / %s；最高风险等级 %s。" % (
                    p.get("label", p["provider"]), p.get("model", ""), risk)
        else:
            summary = "没有可用的评审结果。"

    comparison = []
    for r in results:
        if not r.get("ok"):
            continue
        u = r.get("usage") or {}
        comparison.append({
            "provider": r["provider"], "label": r.get("label", r["provider"]),
            "model": r.get("model", ""), "risk_level": r.get("risk_level", "unknown"),
            "findings": len(r.get("findings", [])), "latency_ms": r.get("latency_ms", 0),
            "prompt_tokens": u.get("prompt_tokens"), "completion_tokens": u.get("completion_tokens"),
            "total_tokens": u.get("total_tokens"), "parse_error": bool(r.get("parse_error")),
        })

    return {
        "models": n, "model_list": models, "agreement_ratio": ratio,
        "shared_categories": shared, "categories": cat_list,
        "risk_level": risk, "consensus_actions": actions,
        "summary": summary, "comparison": comparison,
        "any_parse_error": bool(any_parse_error),
    }


# --------------------------------------------------------------------------
# 文档问答
# --------------------------------------------------------------------------
def ask(question, provider="auto", top_k=5, root=None, model=None, offline=False,
        max_tokens=2048, timeout=None, temperature=None, environ=None, load_dotenv=True):
    """检索项目文档并让模型带引用回答；offline / 无 Key 时返回抽取式结果。

    temperature=None 时使用该 provider 的配置温度（ProviderConfig.temperature）。
    """
    from ..core.knowledge import KnowledgeBase
    kb = KnowledgeBase(root).load()
    chunks = kb.search(question, top_k=top_k)
    sources = [{"n": i + 1, "source": c["source"], "title": c["title"],
                "score": c["score"], "snippet": c["snippet"]} for i, c in enumerate(chunks)]

    def _offline_answer():
        if not chunks:
            return "文档中没有找到相关依据。"
        lines = ["（离线检索模式：未调用模型，以下为最相关的文档片段）"]
        for i, c in enumerate(chunks[:3], 1):
            lines.append("[%d] %s：%s" % (i, c["source"], c["snippet"][:220]))
        return "\n".join(lines)

    if offline or provider == "offline":
        return {"mode": "offline", "question": question, "answer": _offline_answer(),
                "provider": "offline", "model": "retrieval", "sources": sources,
                "retrieved": len(chunks)}
    configs = all_configs(root=root, environ=environ, load_dotenv=load_dotenv)
    selected = []
    if provider in (None, "auto"):
        selected = [configs[k] for k in ORDERED_PROVIDERS if configs[k].configured]
        if not selected:
            return {"mode": "offline(auto)", "question": question, "answer": _offline_answer(),
                    "provider": "offline", "model": "retrieval", "sources": sources,
                    "retrieved": len(chunks)}
    else:
        selected, missing = select_providers(provider, configs=configs)
        if not selected:
            raise ConfigError("指定的 provider 未配置 API Key：%s" % provider)
    cfg = selected[0]
    if model:
        cfg.model = model
    if temperature is None:
        temperature = cfg.temperature
    messages = build_ask_messages(question, chunks)
    try:
        resp = chat_completion(cfg, messages, temperature=temperature, max_tokens=max_tokens,
                               timeout=timeout)
    except LLMError as e:
        return {"mode": "error", "question": question, "answer": _offline_answer(),
                "provider": cfg.provider, "model": cfg.model, "sources": sources,
                "retrieved": len(chunks), "error": str(e), "status": e.status}
    return {"mode": "online", "question": question, "answer": (resp["text"] or "").strip() or _offline_answer(),
            "provider": cfg.provider, "label": cfg.label, "model": resp["model"],
            "sources": sources, "retrieved": len(chunks), "usage": resp["usage"],
            "latency_ms": resp["latency_ms"]}

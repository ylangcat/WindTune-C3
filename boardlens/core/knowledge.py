# -*- coding: utf-8 -*-
"""项目文档检索（RAG-lite，纯标准库）。

把仓库里的 README、HTML 报告、网表切成块，使用 BM25 风格打分做中英文混合检索。
不依赖向量库、不联网；给 `ask` / Web 问答提供"带出处的上下文"。
"""
import html as _html
import math
import re
from collections import Counter
from pathlib import Path

CJK_RUN = re.compile(r"[\u3400-\u9fff]+")
ASCII_WORD = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_+.\-]{1,}")
TAG = re.compile(r"<[^>]+>")
SCRIPT_STYLE = re.compile(r"<(script|style)\b[\s\S]*?</\1>", re.I)


def strip_html(text):
    """HTML → 纯文本（保留段落换行）。"""
    text = SCRIPT_STYLE.sub(" ", text)
    text = re.sub(r"</(p|div|h[1-6]|li|tr|table|section|article|pre|br)\s*>", "\n", text, flags=re.I)
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.I)
    text = TAG.sub(" ", text)
    text = _html.unescape(text)
    text = text.replace("\xa0", " ").replace("\u3000", " ")
    lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in text.splitlines()]
    return "\n".join(ln for ln in lines if ln)


def tokenize(text):
    """中英文混合分词：ASCII 词小写 + CJK 单字 / 二元组。"""
    toks = []
    for m in ASCII_WORD.finditer(text):
        toks.append(m.group(0).lower())
    for run in CJK_RUN.findall(text):
        toks.extend(run)  # 单字，保证短查询也能命中
        toks.extend(run[i:i + 2] for i in range(len(run) - 1))  # 二元组，提升区分度
    return toks


def _decode(raw):
    for enc in ("utf-8", "gb18030", "utf-16"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", "replace")


def chunk_text(text, size=640, overlap=80):
    """按行/段落聚合切块，块间保留少量重叠。"""
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    chunks, buf, cur = [], [], 0
    for ln in lines:
        if cur and cur + len(ln) > size:
            chunk = "\n".join(buf).strip()
            if chunk:
                chunks.append(chunk)
            # 重叠：保留末尾若干行
            tail, tlen = [], 0
            for old in reversed(buf):
                if tlen + len(old) > overlap:
                    break
                tail.insert(0, old); tlen += len(old)
            buf, cur = tail, tlen
        buf.append(ln); cur += len(ln)
    if buf:
        chunk = "\n".join(buf).strip()
        if chunk:
            chunks.append(chunk)
    return chunks


class KnowledgeBase:
    """仓库文档知识库：加载 → 切块 → BM25 检索。"""

    DEFAULT_FILES = ("README.md", "hardware/NETLIST.txt", "boardlens/README.md")

    def __init__(self, root=None):
        self.root = Path(root).resolve() if root else Path(__file__).resolve().parents[2]
        self.chunks = []      # [{id, source, title, text, tf, len}]
        self._df = Counter()
        self._avg_len = 1.0
        self._n = 0

    # ---------- 加载 ----------
    def _iter_files(self):
        seen = set()
        for rel in self.DEFAULT_FILES:
            p = self.root / rel
            if p.exists() and p.is_file():
                seen.add(p.resolve())
                yield p
        docs_dir = self.root / "docs"
        if docs_dir.is_dir():
            for p in sorted(docs_dir.iterdir()):
                if p.is_file() and p.suffix.lower() in (".md", ".txt", ".html", ".htm") and p.resolve() not in seen:
                    seen.add(p.resolve())
                    yield p

    def load(self, extra_texts=None):
        """加载仓库文档；extra_texts 可传 [(source, text)] 追加。"""
        for p in self._iter_files():
            raw = p.read_bytes()
            enc = "ansi"
            if p.suffix.lower() in (".html", ".htm"):
                try:
                    raw_txt = raw.decode("utf-8")
                except UnicodeDecodeError:
                    raw_txt = raw.decode("gb18030", "replace")
                text = strip_html(raw_txt)
            else:
                text = _decode(raw)
            if text.strip():
                self.add_document(p.relative_to(self.root).as_posix(), text)
        for source, text in (extra_texts or []):
            self.add_document(source, text)
        self._finalize()
        return self

    def add_document(self, source, text):
        title = ""
        for ln in text.splitlines():
            ln = ln.strip().lstrip("#").strip()
            if ln:
                title = ln[:60]
                break
        for i, ch in enumerate(chunk_text(text)):
            self.chunks.append({
                "id": "%s#%d" % (source, i), "source": source, "title": title,
                "text": ch, "tf": Counter(tokenize(ch)), "len": 0,
            })
        return self

    def _finalize(self):
        self._df = Counter()
        self._n = len(self.chunks)
        total = 0
        for c in self.chunks:
            c["len"] = sum(c["tf"].values())
            total += c["len"]
            for t in c["tf"]:
                self._df[t] += 1
        self._avg_len = (total / self._n) if self._n else 1.0

    # ---------- 检索 ----------
    def search(self, query, top_k=5, min_score=0.0):
        if not self.chunks:
            self.load()
        q = list(dict.fromkeys(tokenize(query)))  # 去重并保持顺序
        if not q:
            return []
        # 只要查询里存在二元组或英文/数字词，就只用这些"强词项"打分，
        # 避免单字（的、不、子……）把不相关文档拉进结果；纯单字查询才退回单字匹配。
        strong = [t for t in q if len(t) >= 2]
        if strong:
            q = strong
        k1, b = 1.5, 0.75
        scored = []
        for c in self.chunks:
            score = 0.0
            for t in q:
                f = c["tf"].get(t, 0)
                if not f:
                    continue
                df = self._df.get(t, 0)
                idf = math.log(1 + (self._n - df + 0.5) / (df + 0.5))
                # 二元组/英文词权重高于单字
                w = 1.6 if (len(t) >= 2) else 0.5
                score += w * idf * (f * (k1 + 1)) / (f + k1 * (1 - b + b * c["len"] / self._avg_len))
            if score > min_score:
                scored.append((score, c))
        scored.sort(key=lambda x: (-x[0], x[1]["id"]))
        out = []
        for score, c in scored[:top_k]:
            out.append({
                "chunk_id": c["id"], "source": c["source"], "title": c["title"],
                "score": round(score, 3), "text": c["text"],
                "snippet": self._snippet(c["text"], q),
            })
        return out

    @staticmethod
    def _snippet(text, q_tokens, width=260):
        lower = text.lower()
        best = None
        for t in q_tokens:
            if len(t) < 2:
                continue
            i = lower.find(t)
            if i >= 0 and (best is None or len(t) > best[1]):
                best = (i, len(t))
        if best is None:
            return text[:width] + ("…" if len(text) > width else "")
        start = max(0, best[0] - width // 3)
        end = min(len(text), start + width)
        return ("…" if start else "") + text[start:end].replace("\n", " ") + ("…" if end < len(text) else "")

    def stats(self):
        sources = sorted({c["source"] for c in self.chunks})
        return {"chunks": len(self.chunks), "sources": len(sources), "terms": len(self._df),
                "files": sources}

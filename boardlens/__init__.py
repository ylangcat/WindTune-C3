# -*- coding: utf-8 -*-
"""BoardLens —— 面向嘉立创 EDA 专业版的 AI PCB 评审工作台。

核心能力：
  * 本地确定性审计（连通性 / DRC / 工艺 / 版图统计），零第三方依赖、离线可用；
  * 多模型 AI 评审（智谱 GLM / DeepSeek / 任意 OpenAI 兼容端点），支持多模型共识对比；
  * 项目文档检索问答（RAG-lite，BM25 风格，纯标准库）；
  * 本地 Web 工作台与自包含 HTML 评审报告。

只依赖 Python 标准库（>= 3.9）。
"""

__version__ = "1.0.0"
__all__ = ["__version__"]

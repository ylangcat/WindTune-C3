# -*- coding: utf-8 -*-
"""给模型的提示词（中文，要求严格 JSON 输出，便于程序解析与多模型对比）。"""

REVIEW_SYSTEM = """你是一名资深 PCB 设计评审专家，擅长可制造性（DFM）、电气连接、工艺流程与硬件项目风险审查。
你会收到一份由本地确定性审计引擎生成的《审计证据包》，以及（可选）项目文档摘录。

硬性要求：
1. 只依据证据包与文档摘录作判断，不得编造证据包中没有的数字、器件或结论；无法确认的内容明确写“需人工确认”。
2. 如果证据显示硬件尚未回货、未上电或未验证，不得假设它已经工作，也不得把“设计完成”说成“已点亮/已收台”。
3. findings 给 3-8 条，按严重程度从高到低排序；每条 evidence 必须引用证据包里的具体数字、检查项或问题描述。
4. 输出必须是一个严格合法的 JSON 对象，不要输出 markdown 代码块、不要输出 JSON 以外的任何文字。
5. JSON 结构固定为：
{
  "summary": "100 字以内总体结论",
  "risk_level": "low | medium | high",
  "findings": [
    {"severity": "info | warning | error",
     "category": "connectivity | drc | process | dfm | consistency | other",
     "title": "简短标题",
     "evidence": "引用证据包中的具体数字/检查项",
     "suggestion": "可执行的修改或验证动作"}
  ],
  "next_actions": ["不超过 5 条、按优先级排序的可执行下一步"]
}
6. 语言：中文（专业术语、网络名、型号可保留英文）。"""

ASK_SYSTEM = """你是 BoardLens 的项目文档问答助手。请只依据给定的文档片段回答用户问题：
1. 回答用中文，先给结论，再给依据；关键句后用 [编号] 标注出处，例如 [1]、[2]。
2. 如果文档片段不足以回答，直接说“文档中没有找到相关依据”，并说明还需要什么信息；不要编造。
3. 不要把“待回货 / 未开始 / 未验证”的事项说成已经完成或已经验证。
4. 回答控制在 400 字以内，不要复述问题。"""


def build_review_messages(evidence_text, context_text=""):
    user = "请评审下面这块 PCB 的本地审计证据，并严格按要求输出 JSON。\n\n" + evidence_text
    if context_text:
        user += "\n\n【项目文档摘录（供参考；如与证据包冲突，以证据包为准）】\n" + context_text
    user += "\n\n再次强调：只输出一个 JSON 对象，不要 markdown 代码块。"
    return [{"role": "system", "content": REVIEW_SYSTEM}, {"role": "user", "content": user}]


def build_ask_messages(question, chunks):
    ctx_lines = []
    for i, c in enumerate(chunks, 1):
        ctx_lines.append("[%d] 来源：%s\n%s" % (i, c["source"], c["text"]))
    ctx = "\n\n".join(ctx_lines) if ctx_lines else "（没有检索到相关文档片段）"
    user = "【文档片段】\n%s\n\n【用户问题】\n%s" % (ctx, question)
    return [{"role": "system", "content": ASK_SYSTEM}, {"role": "user", "content": user}]

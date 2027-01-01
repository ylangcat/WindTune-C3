# BoardLens 真实模型验证记录

- 工具版本：BoardLens v1.0.0
- 生成时间：2027-01-01 21:38:25 +0800
- 验证对象：`data/dump10.json`（WindTune C3，40 元件 / 141 焊盘 / 262 走线 / 41 过孔 / 27 网络；本地审计判定 PASS_WITH_WARNINGS，评分 97/100）
- 说明：以下为脚本 `tests/live_model_check.py` 自动生成的真实调用记录；API Key 仅从环境变量读取，不写入任何文件。

| Provider | 模型 | /models | 评审解析 | 风险等级 | 发现数 | 评审耗时 | tokens | 问答模式 | 结果 |
|---|---|---|---|---|---|---|---|---|---|
| deepseek | `deepseek-v4-pro` | 2 个模型 | 成功 | medium | 6 | 58625 ms | 7463 | online | PASS |

## deepseek / `deepseek-v4-pro`

- 端到端耗时：64.7 s；评审延迟：58625 ms；finish_reason=`stop`；reasoning 字符数：11761
- usage：`{"prompt_tokens": 2240, "completion_tokens": 5223, "total_tokens": 7463, "prompt_tokens_details": {"cached_tokens": 0}, "completion_tokens_details": {"reasoning_tokens": 4145, "safety_tokens": 0}, "prompt_cache_hit_tokens": 0, "prompt_cache_miss_tokens": 2240}`
- 总体结论：设计数据整体通过连通性与 DRC（97/100，0 制板阻断），但存在 1 条原理图/PCB Netlist Error 需同步；硬件尚未回货/上电，单焊盘网络、空焊盘及 GND 铺铜连通需人工确认。
- 风险等级：**medium**

| 级别 | 类别 | 发现 | 证据 | 建议 |
|---|---|---|---|---|
| warning | consistency | 原理图与 PCB 存在 1 条 Netlist Error，需同步器件型号 | DRC total=1, sum=1, blocking=0, netlist=1；问题清单 [warning/consistency] Netlist Error × 1（原理图未同步）；drcTotal=1 全部来自 Netlist Error，通常为器件型号/符号更换后未同步。 | 同步原理图与 BOM 器件型号并重新导入网表，确认 U2 等器件无电气差异后再投产。 |
| warning | dfm | 最小过孔钻孔 0.2997 mm 低于标称下限 0.300 mm，需与板厂确认 | 本地检查项标注 [pass] 最小过孔钻孔 = 0.2997 mm（要求 ≥ 0.300 mm）；工艺统计中过孔钻孔/外径为 0.300/0.599×18、0.300/0.610×1、0.305/0.610×22。 | 确认 Gerber 输出/钻孔补偿是否造成 0.0003 mm 偏差；与板厂确认是否按 0.3 mm 接受，必要时调整钻孔或导出精度。 |
| warning | process | 硬件尚未回货/上电，不能视为已调通或功能已验证 | 文档摘录 README.md 显示“⏳ 待回货（预计 2027-01-02 发货）：固件、实物验收”；证据包判定仅基于设计数据，无上电/功能验证记录。 | 回货后按 docs/08_post_arrival_acceptance.md 执行实物验收、上电和固件测试；在通过前避免使用“已点亮/已收台”等已验证表述。 |
| info | dfm | 4 个单焊盘网络需在装配时确认端子连接 | 单焊盘网络 4 个：SPK_L+, SPK_L-, SPK_R+, SPK_R-；这些网络只有 1 个焊盘、没有走线，常见于喇叭端子。 | 装配时按网表/丝印确认与端子排连接关系；如后续需要测试，可考虑增加测试点。 |
| info | dfm | 13 个空网络焊盘需人工逐脚确认连接关系 | 空网络焊盘 13 个（模块座 / 裸焊盘），未分配网络；证据包标注属设计选择。 | 手焊或装配时按硬件网表文件逐脚确认连接关系，并在回货验收表中记录。 |
| info | connectivity | GND 依赖 2 块铺铜连通 27 个几何岛，需验证实体连接 | GND：44 焊盘 / 76 走线 / 17 过孔；仅按走线+过孔几何分为 27 个岛，由 2 块铺铜（含缝合孔）连通，不参与单连通断言。 | 回货后对 GND 网络做通断/低阻测量，必要时增加缝合孔提高地平面连续性。 |

下一步：
- 同步原理图与 BOM 网表，消除 1 条 Netlist Error 并复验 DRC。
- 与 PCB 板厂确认 0.2997 mm 钻孔是否在 0.300 mm 制程能力内，或调整补偿后重新导出。
- 回货后按 docs/08_post_arrival_acceptance.md 执行实物验收、上电与固件测试。
- 装配时按网表逐脚确认 13 个空网络焊盘和 4 个单焊盘网络。
- 对 GND 做实体通断测试，确认铺铜/缝合孔连接有效。

文档问答（online）：文档中没有找到相关依据。  给定的片段只展示了这两个问题作为文档问答命令的示例，并未包含问题本身的答案。[1][2][5] 中的命令如 `python -m boardlens ask "为什么 U2 要反装？"` 仅说明可以这样提问，但没有给出“U2 反装”的原因；`python -m boardlens ask "现在项目还有哪些没做？" --offline` 也只是用法示例，没有列出未完成事项。  要回答这两个问题，还需要以下信息：  1. 检索范围内文档（如 `README.md`、`docs/*.md` 等）中关于 U2 设计或反装原因的原文说明； 2. 项目待办、未验证或未完成事项的清单（例如“待回货 / 未开始”等状态记录）。  建议直接运行对应的文档问答命令，或查阅完整项目文档中相关章节。


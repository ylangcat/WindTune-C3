# 评委常见疑问（FAQ）

本文件回答评审时最可能被问到的"为什么这样做 / 证据在哪 / 哪些没做"。所有回答以仓库当前内容为准；数字与状态与 [README](../README.md) 保持一致。

## 1. 赛道与定位

**Q：为什么报「AI Agent 赛道（Workflow）」而不是「工具生态」？**
A：BoardLens 不是一个 EDA 插件或 IDE 扩展，而是一条**可自动执行、可失败降级、可复现的 Agent 工作流**：`取数（dump）→ 本地确定性审计 → 证据包 → 一个或多个大模型结构化评审 → 多模型共识 → 报告 / 问答 / 改板回归判断`。它的核心主张是"先算事实，再让模型在证据约束下评审"，并且每一步都能在命令行或本地 Web 上独立运行、有退出码、有测试。它面向嘉立创 EDA 专业版的用户，但运行不依赖 EDA 客户端，因此更适合 Workflow 而非工具生态（插件）。

**Q：和嘉立创 EDA 是什么关系？有没有改 EDA 工程？**
A：输入是嘉立创 EDA 专业版导出的 PCB dump（JSON），WindTune C3 的 `data/dump10.json` 就是真实导出。BoardLens **只读**，不修改、不回写任何 EDA 工程，也不自动下单 / 投板。它不替代官方 DRC / DFM，而是做"出图后、下单前 / 改板后"的独立复查。

**Q：为什么用 WindTune C3 做验证案例？**
A：它是一块真实走完设计到下单的板（2026-12-27 下单 5 片），设计数据（dump、网表、6 份报告、改板脚本）完整公开，且存在一个典型的流程问题（1 条 Netlist Error：原理图未同步 Si4734），适合验证"确定性审计 + 多模型评审"能否发现并解释同一个事实。

## 2. 技术可信度

**Q：BoardLens 到底哪部分是自己算的，哪部分是模型说的？**
A：连通性、DRC 分组、线宽 / 过孔 / 焊环、单焊盘网络、空网络焊盘、GND 岛数量、评分与 `PASS / PASS_WITH_WARNINGS / FAIL` 判定全部由 `boardlens/core/audit.py` 本地确定性计算，输出为证据包（`evidence.json`），可单独核验。模型只拿到证据摘要 + 项目背景，被要求输出严格 JSON 并在每条 `finding.evidence` 引用证据里的数字；离线规则评审（`--provider offline`）完全不联网。报告里两者分区展示，不会把离线规则的结论标成模型结论。

**Q：怎么证明模型没有编造数字？**
A：提示词明确给出证据包、禁止编造并把"硬件待回货"标为事实；测试与真实记录里可看到三家模型的 `evidence` 字段都引用了证据包内的数字（如 `drcTotal=1`、`0.2997 mm`、`27 个岛`、`13 个空网络焊盘`）。但我们**不宣称**模型 100% 不编造——所以有 `parse_error` 降级、`raw_text` 保留，以及"模型结论仅供参考，以本地审计和实测为准"的口径。真实评审的原始输出全部留档在 `docs/validation/`，任何人可以逐条对照。

**Q：145 个离线测试都是 Mock 吧？那有什么意义？**
A：如实区分——仓库里 **145 个离线用例**（7 组）+ 3 个硬件脚本全部不联网：BoardLens 的在线路径靠 `tests/mock_llm_server.py`（127.0.0.1 上的 OpenAI 兼容假服务）覆盖，验证的是**我们自己的协议实现**：请求格式、`Authorization`、`temperature`、`max_tokens`、`reasoning_content` / `content` 解析、402/401 不重试、429/500 重试、超时、坏 JSON 容错、截断提示、全失败降级。**真实调用**由 `tests/live_model_check.py` 与 `python -m boardlens compare` 单独完成，结果在 `docs/validation/`：智谱、DeepSeek、月之暗面 Kimi 三家单模型真实验证，以及一次真实三模型同场共识（类别一致率 100%）。两类证据分开记录，绝不互相冒充。

**Q：DeepSeek 之前不是 402 吗？**
A：是。2026-12-31 首次真实验证时 `GET /models` 成功，但 `POST /chat/completions` 返回 `HTTP 402 Insufficient Balance`；当时的记录如实写为"被阻塞"，并保留在 git 历史与 README 时间线里。2027-01-01 账户恢复后复跑，`deepseek-v4-pro` 真实评审与问答通过（`finish_reason=stop`、6 条发现、风险 `medium`），已更新验收表与 `docs/validation/deepseek/`。

**Q：Kimi、GPT 呢？**
A：月之暗面 Kimi 已做成内置 provider `moonshot`（`https://api.moonshot.cn/v1`，默认 `kimi-k3.1-pro`），2027-01-01 真实评审与问答通过。真实踩到并修掉了两个兼容性坑：K3 系列只接受 `temperature=1`（因此引入按 provider 的默认温度）；推理模型思考 token 计入 `max_tokens`，4096 会被截断（默认提高到 8192，并在 `finish_reason=length` 时给出明确提示）。OpenAI 官方端点 `api.openai.com` 在验证机直连超时、本机代理未监听，**没有取得真实调用记录**，我们如实写为未验证；协议与 OpenAI 兼容端点一致，已由 `custom` provider 的 Mock 用例覆盖，任何兼容端点可用 `BOARDLENS_BASE_URL / BOARDLENS_MODEL / BOARDLENS_API_KEY` 接入。

**Q：三模型共识是什么意思？会不会是"投票即真理"？**
A：共识只做结构化汇总，不做真值判定：按类别统计各模型命中（`agree_count ≥ 2` 记为一致关注）、`agreement_ratio = 一致类别数 / 全部类别数`、`next_actions` 去重并统计提出模型数、风险取最高等级、失败隔离到 `errors[]`。2027-01-01 的真实结果：3 个模型全部解析成功、`errors=[]`、一致率 100%，三家都指向"Netlist Error 1 条（原理图未同步）"并都写明"硬件尚未回货 / 未实物验证"；同时三家都提醒 0.2997 mm 过孔钻孔处于 0.300 mm 阈值边缘，这就是把模型意见作为"待人工确认项"而非自动改板指令的例子。

**Q：没有网络 / 没有 Key 会怎样？**
A：`review` / `compare` 在 `auto` 下找不到任何已配置模型时自动降级为离线规则评审并说明原因；请求的在线模型全部失败时也回退离线（退出码 3）；部分失败只记入 `errors[]`，不影响其他模型与共识；`ask` 降级为纯检索并返回命中的文档片段；`BOARDLENS_OFFLINE=1` 可强制零网络请求。`selftest` 本身不联网，11 项全过只依赖 Python 标准库。

## 3. 复现与验收

**Q：评审怎么用最少的时间验证？**
A：见 README「评审 5 分钟导览」。最短路径：`git clone` → `python -m boardlens selftest`（预期 11/11）→ `python -m boardlens review --provider offline --html report.html --md report.md` → 直接打开 `docs/validation/consensus/three_model_report.html` 看真实三模型报告 → 看 `docs/validation/README.md` 核对真实调用的时间 / tokens / 原始结论。

**Q：没有 API Key 能跑测试吗？**
A：能。`python -m unittest discover -s tests -p "test_boardlens_*.py"` 与三个硬件脚本都不需要 Key、不联网。`tests/live_model_check.py` 在没有任何 Key 时会全部跳过并返回 0。

**Q：CI 在哪？为什么固定 Ubuntu 24.04？**
A：`.github/workflows/tests.yml` 在 push / PR / 手动触发时跑 `selftest` + 145 个离线测试 + 3 个硬件脚本，矩阵为 Python 3.9 / 3.10 / 3.11 / 3.12。`ubuntu-latest` 当前指向 Ubuntu 26.04，`actions/setup-python` 尚无该系统的 Python 3.9 构建，所以固定 `ubuntu-24.04`。启用过程、两次真实失败与修复（Python 3.9 下 `Path.write_text(newline=...)` 不存在）都记录在 `ci/README.md`，不是"一次就绿"的摆拍。

**Q：硬件做到哪一步了？会不会说"已点亮"？**
A：没有。PCB 设计、丝印、彩印、打样下单（2026-12-27，5 片 0 元）已完成；**板未回货（预计 2027-01-02 发货）**，上电、点亮、四波段收台均为待回货，**固件未开始**。README、报告、夹具与模型提示词都强制这一口径，回货后的验收 / 拍摄 / 提交步骤见 `docs/08_post_arrival_acceptance.md`。

**Q：视频和社媒发布呢？**
A：v1 视频（`media/WindTune_C3_submission_v1.mp4`）是 2026-12-20 的设计演示 + 屏幕实录素材，**不含实物上电后的最终效果**，因此不作为最终提交视频；v2 计划在回货后补拍实物实拍与 BoardLens 真实操作。发布平台与实际链接目前为"待发布后回填"（社媒活动期至 2027-01-15），README 第 11 节写明现状与计划，不虚报已发布。

## 4. 边界、隐私与许可

**Q：仓库里有没有 Key、本机路径、原始工程？**
A：没有。验证脚本只从环境变量或 `.env` 读取 Key，`.env` 被 `.gitignore` 忽略；所有验证记录（`docs/validation/`）、报告、截图均不含 Key；`work/` 脚本的本机路径已脱敏；原始嘉立创 EDA 工程（`.epro` / `.eprj3`）与封面彩印原图不在仓库中。评审可自行用关键字扫描复核。

**Q：已知限制有哪些？**
A：见 README 第 10 节。要点：本地审计是静态辅助复查，不替代官方 DRC / DFM；SVG 版图不渲染铺铜 / 丝印 / 彩印，不作为制造依据；`diff` 只比较可量化的审计事实，不做时序 / EMC / SI；Web 工作台无鉴权只监听本机；OpenAI 官方端点未取得真实调用；板未回货、固件未开始；v1 视频不是最终提交视频。

**Q：AI 在项目中参与了多少？**
A：WindTune C3 的硬件设计、脚本、报告与 BoardLens 的开发过程都有 AI（包括编码 Agent）深度参与，原始脚本、迭代记录、提交时间线与验证记录都公开可查。我们只对仓库里能复现、能核验的内容负责；无法验证的部分（如未回货的实物表现）一律标注为"待回货 / 未开始"。创作过程可参见 README 第 12 节真实时间线。

**Q：许可？能否商用？**
A：见 `LICENSE`：允许用于本次赛事评审、学习与非商业用途，商用需作者书面许可；原始嘉立创 EDA 工程与封面彩印原图不在许可范围内。引用请注明出处（ylangcat / WindTune-C3）。

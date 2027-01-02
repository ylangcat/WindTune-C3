# WindTune C3 · BoardLens（板鉴）

**`#嘉立创EDA AI生态热身赛`** · 参赛赛道：**AI Agent 赛道（Workflow）**

[![tests](https://github.com/ylangcat/WindTune-C3/actions/workflows/tests.yml/badge.svg)](https://github.com/ylangcat/WindTune-C3/actions/workflows/tests.yml)

> **BoardLens（板鉴）** —— 面向 **嘉立创 EDA 专业版** 的本地确定性审计 + 多模型 AI PCB 评审工作台。纯 Python 标准库、零第三方依赖；离线可用，联网时支持 **智谱 GLM / DeepSeek / 月之暗面 Kimi / 任意 OpenAI 兼容端点**，输出离线规则评审、多模型共识对比、文档检索问答与自包含 HTML 报告。代码在 [`boardlens/`](boardlens/README.md)。
>
> **WindTune C3** —— 用嘉立创 EDA 专业版完成、由 AI 深度协同设计的 **ESP32-C3 四波段（FM / MW / SW / LW）网络收音机 + 立体声功放主板**，带整版原创彩色丝印封面，100 × 70 mm 双层板，已完成打样下单（5 片，0 元，嘉立创彩色丝印工艺），并配有 2026-12-30 定稿的 3D 打印「画框式」外壳（[`enclosure/`](enclosure/)）。它是 BoardLens 的**真实硬件验证案例**：BoardLens 读取的 `data/dump10.json` 就是这块板的设计快照。

![WindTune C3 终版版图（2026-12-27，Silk 修正后）](media/images/board_final_2026-12-27.png)

> **状态速览（2027-01-01）**
> - **BoardLens**：v1.0.0 已可用；离线自检 11/11 通过；**145 个离线测试全部通过**；新增 `diff` 改板差异对比与 `docs/examples/` 真实产物示例；**GitHub Actions CI 已启用并通过**（`.github/workflows/tests.yml`，Ubuntu 24.04 × Python 3.9 / 3.10 / 3.11 / 3.12 四个版本全绿；CI 还抓出并修掉了一个 Python 3.9 文件写入兼容 bug）；**GitHub Release [`v1.0.0`](https://github.com/ylangcat/WindTune-C3/releases/tag/v1.0.0) 已发布**；**三家真实模型评审全部通过**（智谱 `glm-4.7-flash`、DeepSeek `deepseek-v4-pro`、月之暗面 Kimi `kimi-k3.1-pro`），并取得**三模型真实共识**（类别一致率 100%，最高风险 medium，见 [`docs/validation/`](docs/validation/README.md)）。
> - **WindTune C3**：PCB 设计、丝印、彩印、打样下单已完成；**3D 外壳设计已定稿**（2026-12-30，4 件水密 STL + 装配说明，见 [`enclosure/`](enclosure/)，**待下单打印与装配**）；**板未回货（预计 2027-01-02 发货）**，上电、点亮、四波段收台均为**待回货**状态；**固件未开始**。详见第 10 节。
>
> **说明：原始嘉立创 EDA 工程（含封面彩印原图）不公开。** 本仓库只包含可公开的源码、脚本与验证材料：`boardlens/` 软件、`work/` 下的 Python / JS 脚本、`hardware/NETLIST.txt`、`data/dump10.json`、`docs/` 报告与验证记录、`media/` 板图截图与视频素材、`tests/` 自动化测试。

### 评审 5 分钟导览

| 想核验什么 | 直接看 |
|---|---|
| 参赛软件是什么、解决什么问题、为什么是 AI Agent 赛道 | 第 1、2 节；[`boardlens/README.md`](boardlens/README.md) |
| 不装依赖、两条命令跑通 | 第 9 节：`python -m boardlens selftest`（11/11 通过）→ `python -m boardlens review --provider offline --html report.html` |
| 真实产物长什么样 | [`docs/examples/offline_report.html`](docs/examples/offline_report.html)（自包含报告，可直接打开）、[`docs/examples/diff_demo.md`](docs/examples/diff_demo.md)（模拟改板 diff） |
| 自动化测试与持续集成 | [`.github/workflows/tests.yml`](.github/workflows/tests.yml)（已启用，Ubuntu 24.04 × Python 3.9–3.12 全绿）＋第 2.5 节 7 组 145 个离线用例＋3 个硬件校验脚本 |
| 真实大模型调用证据 | [`docs/validation/README.md`](docs/validation/README.md)（验证索引）：三家单模型验证记录 + [`docs/validation/consensus/three_model_report.md`](docs/validation/consensus/three_model_report.md)（三模型真实共识：智谱 + DeepSeek + Kimi） |
| 评委常见疑问（赛道选择、Mock 与真实调用的区别、诚实边界） | [`docs/09_faq.md`](docs/09_faq.md) |
| 硬件验证案例的真实边界 | 第 3、6 节（设计数据）；第 7 节验收表（软件 / 硬件两张）；第 10 节限制与已知问题 |
| 是否满足赛事要求 | 第 7 节验收表；第 11 节视频与话题；第 12 节真实提交时间线；[`docs/08_post_arrival_acceptance.md`](docs/08_post_arrival_acceptance.md)（回货后待办） |

---

## 目录

- [1. 项目定位与赛道选择](#1-项目定位与赛道选择)
- [2. BoardLens 板鉴：参赛软件](#2-boardlens-板鉴参赛软件)
- [3. 最新硬指标](#3-最新硬指标)
- [4. 功能与 BOM 速查](#4-功能与-bom-速查)
- [5. 硬件架构与电源树](#5-硬件架构与电源树)
- [6. 设计细节与关键数据](#6-设计细节与关键数据)
- [7. 目标验收表](#7-目标验收表)
- [8. 仓库结构](#8-仓库结构)
- [9. 快速开始与复现](#9-快速开始与复现)
- [10. 现有限制与已知问题](#10-现有限制与已知问题)
- [11. 演示视频与文案](#11-演示视频与文案)
- [12. 真实开发时间线与提交批次](#12-真实开发时间线与提交批次)
- [13. 参赛说明与许可](#13-参赛说明与许可)

---

## 1. 项目定位与赛道选择

本仓库是「**嘉立创EDA AI生态热身赛**」的参赛作品，**只报一个赛道：AI Agent 赛道（Workflow）**。

| 交付物 | 角色 | 说明 |
|---|---|---|
| **BoardLens（板鉴）** `boardlens/` | 参赛软件（AI Agent Workflow） | 把嘉立创 EDA 专业版导出的 PCB dump 变成可核验的本地证据包，再由一个或多个大模型（智谱 / DeepSeek / Kimi / custom）做结构化评审，并给出多模型共识、文档问答与报告导出。形态：CLI + 本地 Web 工作台 + 可导入的 Python 库 |
| **WindTune C3** 硬件项目 | 真实验证案例 | 一块从原理图到打样下单完整走完的 ESP32-C3 四波段收音机 + 立体声功放主板；它的 `dump10.json`、网表、6 份 HTML 报告与 README 就是 BoardLens 的输入与知识库 |

为什么选 **AI Agent 赛道** 而不是工具生态赛道：

- BoardLens 的核心是一条**可复现的评审工作流**：`本地确定性工具（算事实） → 证据摘要 → 多模型评审（各出结构化 JSON） → 多模型共识 → 人工按证据复核`；模型只允许引用证据包里的数字，不允许凭空"看图评板"。
- 它做了赛事鼓励的**多模型验证**：同一份证据包同时给智谱 GLM、DeepSeek 与月之暗面 Kimi（本次已取得三家真实共识），对比类别一致率与风险等级；默认不绑定单一厂商，任何 OpenAI 兼容端点都可接入。
- 它自带**失败降级**：没有 Key、断网、某家 402/429/5xx/超时，都不影响工作流给出可用结果（自动回退离线规则评审），这符合 Agent 工作流对"工具失败时仍要可交付"的要求。

WindTune C3 的三个卖点：

- **全流程 EDA 内闭环**：原理图 → 布局布线 → 铺铜 → DRC → 丝印 → 彩色封面 → 打样下单，全部由 AI 用脚本 / 接口驱动完成，动作可追溯（脚本都在 `work/`）。
- **手焊友好的首版验证板**：整板用 0805 贴片 + 成品模块（ESP32-C3 SuperMini、Si4734 四波段模块、PAM8403 功放板、TP4056、SX1308），无需细间距芯片；能否一次上电点亮待回货后实测。
- **「作品化」设计**：1 张整版彩印封面 + 中文题字 + 规格值 / 极性 / 位号完整丝印，不是一块纯功能板。

> 诚实边界：硬件"已完成"仅指**设计 / 下单**层面；涉及实物的上电、点亮、收台、固件均为**待回货 / 未开始**。软件"已验证"与"仍待补"在下方逐项标注，不把 Mock 测试写成真实调用，不把离线规则写成大模型结论。

---

## 2. BoardLens 板鉴：参赛软件

> 完整文档：[`boardlens/README.md`](boardlens/README.md) · 操作手册：[`docs/07_boardlens_manual.md`](docs/07_boardlens_manual.md)

### 2.1 解决什么问题

| 痛点 | BoardLens 的做法 |
|---|---|
| 大模型直接"看图评板"容易编造数字 | 先由**本地确定性引擎**算出连通性 / DRC / 工艺 / DFM 事实，模型只能引用证据包，提示词禁止编造 |
| 只信一个模型有偏差 | 支持智谱、DeepSeek、Kimi（以及任意 OpenAI 兼容端点）同时评审，输出**类别一致率、共识下一步、模型对比表** |
| 评审结论散落在终端里 | 导出**自包含 HTML 报告**（内嵌 SVG 版图，无外部资源，离线可看）与 JSON / Markdown |
| 没有 Key / 断网 / 余额不足就没法用 | 自动降级为**离线规则评审**；文档问答降级为**纯检索**；单个模型失败不影响其他模型 |
| 改板后不知道是改好了还是改坏了 | `boardlens diff old.json new.json` 对比两份 dump：新增 / 修复 OPEN、DRC 分组变化、工艺指标变化、元件换值 / 换封装，给出 `REGRESSED / IMPROVED / MIXED / CHANGED / UNCHANGED` 结论与 Markdown 报告 |
| 项目文档多（README、6 份报告、网表、手册）查起来慢 | 内置 BM25 风格的中英文混合检索（RAG-lite），回答带 `[编号]` 出处 |

### 2.2 快速体验（离线，四条命令）

```powershell
# 在仓库根目录执行，仅需 Python >= 3.9，无需安装任何第三方包
python -m boardlens selftest                                        # 离线全链路自检（11 项，不联网）
python -m boardlens audit  --svg board.svg --json evidence.json     # 本地审计：摘要 + 完整证据包 + SVG 版图
python -m boardlens diff   data/dump10.json 新版dump.json --md diff.md   # 改板差异对比（可选）
python -m boardlens review --provider offline --html report.html --md report.md   # 离线规则评审 + 报告
```

预期结果（本机 2026-12-31 实测）：

- `selftest`：11/11 通过，退出码 0。逐项覆盖：dump 读取（`dump10.json`，119374 字节）、本地审计（`PASS_WITH_WARNINGS`，97 分，40 元件 / 141 焊盘 / 262 走线 / 41 过孔 / 27 网络，OPEN = 0）、证据摘要、SVG 版图、离线评审、**改板差异对比**、模型 JSON 提取容错、多模型共识、BM25 文档检索、HTML/Markdown 报告、Web 接口。
- `audit`：打印同一口径的摘要；`evidence.json` 为完整证据包，`board.svg` 为自包含板图（约 55 KB）。
- `diff OLD NEW`：分别审计两份 dump 后只比较确定性字段，给出结论与 `--md` 报告；出现新增 error/warning 问题（回归）时退出码 1。模拟示例见 [`docs/examples/diff_demo.md`](docs/examples/diff_demo.md)。
- `review --provider offline`：`risk_level=medium`、3 条发现（`drc.netlist` 警告：1 条 Netlist Error；`dfm.single_pad_nets` 提示：SPK_L+ / SPK_L− / SPK_R+ / SPK_R− 四个单焊盘网络；`dfm.empty_pads` 提示：13 个空网络焊盘）。

> 示例产物（由本工具对真实 `data/dump10.json` 生成，可直接打开）：[`docs/examples/offline_report.html`](docs/examples/offline_report.html)（自包含 HTML 报告）、[`docs/examples/offline_report.md`](docs/examples/offline_report.md)、[`docs/examples/dump10_board.svg`](docs/examples/dump10_board.svg)。`diff_demo.md` 是对 `dump10` 的内存副本删除一条 MONO 走线后的模拟输出，仅演示格式，不代表真实改板。

> 离线评审保守地给出 medium 而不是 low：DRC 仍有 1 条 Netlist Error（原理图未同步 Si4734），且硬件尚未回货实测。模型/硬件没有闭环之前不宣称低风险。

**本地审计的确定性规则**（可复跑、可审计）：

- **连通性**：每个网络把焊盘 / 走线 / 过孔按几何接触（焊盘形状、层别、线宽、过孔直径、0.02 mm 容差）做并查集；非 GND 网络必须恰好 1 个连通岛，否则记 `conn.open.<NET>`；GND 依赖铺铜，只报告几何岛数与铺铜数量，不参与单连通断言。
- **DRC**：`Clearance / Connection / Physical / Creepage / 差分对 / 拼板` 分组属于制板阻断项；`Netlist Error` 属于原理图与 PCB 同步问题，记为警告；未归类分组按阻断处理；分组之和必须等于 `drcTotal`。
- **工艺能力**（嘉立创 2 层板常规能力）：最小线宽 ≥ 0.127 mm（5 mil）、过孔钻孔 ≥ 0.30 mm、过孔外径 ≥ 0.50 mm、单边焊环 ≥ 0.10 mm。
- **评分**：100 分起，每个 OPEN 网络 −15、每个阻断 DRC 分组 −10、每个工艺检查不通过 −10、每个未归类 DRC 错误分组 −20、每个 warning −3（info 不扣分）；有 error 即 `FAIL`，仅 warning 为 `PASS_WITH_WARNINGS`。
- **改板差异 `diff`**：分别审计两份 dump 后只比较确定性字段（不比较时间戳 / 文件路径）；新增 error/warning 问题判为回归 `REGRESSED`，解决 error/warning 判为改进 `IMPROVED`，两者都有为 `MIXED`，仅有 info 或中性差异为 `CHANGED`，完全一致为 `UNCHANGED`。元件值 / 型号优先取 `attrs` 中的 `Name`，另比较 `Device`、`Footprint` 与所在层。`diff` 不做布局美观、时序、EMC / 信号完整性仿真。

### 2.3 接入大模型（智谱 / DeepSeek / 月之暗面 Kimi / 任意 OpenAI 兼容）

```powershell
# 方式 A：环境变量（推荐，优先级最高）
$env:ZHIPU_API_KEY    = "你的智谱 Key"
$env:DEEPSEEK_API_KEY = "你的 DeepSeek Key"
$env:MOONSHOT_API_KEY = "你的月之暗面 Kimi Key"

# 方式 B：把仓库根目录 .env.example 复制为 .env 并填写（.env 已被 .gitignore 忽略）
python -m boardlens providers      # 查看配置状态、默认温度与来源；只显示来源，不显示 Key
```

| provider | 默认端点 | 默认模型 | 环境变量 | 备注 |
|---|---|---|---|---|
| `zhipu` | `https://open.bigmodel.cn/api/paas/v4` | `glm-4.7-flash` | `ZHIPU_API_KEY` | 推理模型，思考过程在 `reasoning_content`，会占用 `max_tokens`（默认 8192） |
| `deepseek` | `https://api.deepseek.com` | `deepseek-v4-pro` | `DEEPSEEK_API_KEY` | `/models` 当前返回 `deepseek-flash`、`deepseek-v4-pro`；可用 `DEEPSEEK_MODEL` 覆盖 |
| `moonshot` | `https://api.moonshot.cn/v1` | `kimi-k3.1-pro` | `MOONSHOT_API_KEY` | 月之暗面 Kimi；K3 系列只接受 `temperature=1`，内置默认即 1；`/models` 当前返回 `kimi-k3`、`kimi-k3.1-pro`、`kimi-k3.2-flash` |
| `custom` | 自行设置 | 自行设置 | `BOARDLENS_API_KEY` / `BOARDLENS_BASE_URL` / `BOARDLENS_MODEL` | 任意 OpenAI 兼容 `/chat/completions` 端点（本地 vLLM、Ollama、网关…） |

每个 provider 有独立的默认采样温度（`zhipu / deepseek / custom` 为 0.2，`moonshot` 为 1.0），可用 `ZHIPU_TEMPERATURE` / `DEEPSEEK_TEMPERATURE` / `MOONSHOT_TEMPERATURE` / `BOARDLENS_TEMPERATURE` 覆盖；`python -m boardlens providers` 会显示每个 provider 的默认温度。

优先级：**命令行参数 > 环境变量 > `.env`（当前目录 → 仓库根 → `~/.boardlens/.env`）> 内置默认值**。Key 只从环境变量 / `.env` 读取，**不硬编码、不写入任何报告或日志**；客户端显式直连（忽略失效的系统代理）。

```powershell
# 单个模型评审
python -m boardlens review --provider zhipu    --html report_zhipu.html    --json review_zhipu.json
python -m boardlens review --provider deepseek --html report_deepseek.html --json review_deepseek.json
python -m boardlens review --provider moonshot --html report_moonshot.html --json review_moonshot.json

# 多模型共识对比（所有已配置的模型；失败自动降级离线）。本次真实三模型共识即由这条命令产出：
python -m boardlens compare --provider all --html three_model_report.html --md three_model_report.md --json three_model_compare.json

# 文档检索问答（带 [编号] 出处）
python -m boardlens ask "为什么 U2 要反装？"
python -m boardlens ask "现在项目还有哪些没做？" --offline
```

- `review` / `compare` 默认 `--provider auto`：按 `zhipu → deepseek → moonshot → custom` 选第一个已配置的模型；都没配则自动降级离线评审并说明原因。`compare` 等价于 `review --provider all`。
- **默认 `--max-tokens 8192`**：DeepSeek v4 / Kimi K3 等推理模型的思考 token 也计入 `max_tokens`，4096 会被截断（`finish_reason=length`）；发生截断时结果里会标记 `truncated` 并提示调大上限。
- 提示词要求模型只输出 JSON（`summary / risk_level / findings[] / next_actions[]`），每条 `evidence` 必须引用证据包里的数字或检查项；禁止把"待回货 / 未验证"说成"已点亮"。
- **JSON 容错**：整段 JSON → ```json 围栏 → 扫描配平大括号；仍失败则保留 `raw_text` 并标记 `parse_error`，不中断流程。
- **共识**：按类别汇总各模型命中情况，`agree_count ≥ 2` 记为"一致关注"；`agreement_ratio = 一致类别数 / 全部类别数`；`next_actions` 去重合并并统计提出模型数；风险取最高等级。
- **降级**：某模型 401/402/429/5xx/超时只记入 `errors[]`；请求的在线模型**全部失败**时回退离线规则评审（退出码 3）。`BOARDLENS_OFFLINE=1` 可强制零网络请求。

### 2.4 本地 Web 工作台

```powershell
python -m boardlens web --open        # 默认 http://127.0.0.1:8765/，只监听本机
```

三个标签页：**总览 & 本地审计**（评分、统计卡片、SVG 版图、12 项检查、问题清单）、**AI 评审 & 多模型共识**（勾选 provider → 运行评审 / 离线评审 / 导出 HTML）、**项目文档问答**（提问或点示例 → 带 `[编号]` 的回答与原文片段）。接口：`GET /api/health`、`/api/board`、`/api/providers`、`/api/report`，`POST /api/review`、`/api/ask`；任何接口都不返回 Key。服务无鉴权，请勿绑定到公网地址。

### 2.5 测试与真实模型验证

```powershell
# BoardLens 的 7 组离线测试（145 个用例，全部走本地 Mock / 本地回环，不联网、不耗额度）
python -m unittest tests.test_boardlens_audit tests.test_boardlens_knowledge tests.test_boardlens_providers `
                   tests.test_boardlens_consensus tests.test_boardlens_web tests.test_boardlens_cli `
                   tests.test_boardlens_diff
# 预期：Ran 145 tests in ~22s ... OK（CI 已在 Ubuntu 24.04 × Python 3.9 / 3.10 / 3.11 / 3.12 上全绿）

# 原有 3 个硬件校验（连通性 / DRC / 线宽与过孔）
python tests/test_connectivity.py
python tests/test_drc.py
python tests/test_process.py

# 真实模型端到端验证（需自备 Key，会消耗少量额度；无 Key 时自动跳过并返回 0）
python tests/live_model_check.py --provider all --out docs/validation
```

| 测试文件 | 覆盖内容 |
|---|---|
| `tests/test_boardlens_audit.py` | 真实 dump10 回归（40/141/262/41/27、OPEN=0、97 分）+ 合成板：OPEN 检测、阻断 DRC、线宽 / 过孔违规、空焊盘、SVG、digest |
| `tests/test_boardlens_knowledge.py` | HTML 清洗、中英文分词、切块、BM25、GBK 回退、仓库真实文档召回（U2 反装 / MONO 间距 / 待回货…） |
| `tests/test_boardlens_providers.py` | 配置优先级、`.env` 解析、Key 不泄露、请求格式、每 provider 默认温度（moonshot 1.0）、`*_TEMPERATURE` 覆盖与非法值报错、智谱 `reasoning_content`、DeepSeek `content`、402/401 不重试、429/500 重试、超时、`/models`、失效代理免疫 |
| `tests/test_boardlens_consensus.py` | JSON 提取容错、规范化、离线评审、单模型、双模型 / **三模型**共识（zhipu + deepseek + moonshot）、缺 Key 跳过、单模型坏回复 / 402、`finish_reason=length` 截断提示、默认 `max_tokens=8192`、全部失败降级、文档问答 |
| `tests/test_boardlens_web.py` | 真实启动 `http.server`：页面、`/api/board` 缓存、`/api/providers`、离线 / 在线评审、`max_tokens` 钳制、问答、报告导出、并发 |
| `tests/test_boardlens_cli.py` | 子进程端到端：`version/help`、`audit` 退出码（含非法 dump → 2）、`providers`、`review/compare` 单 / 多模型、部分失败 / 全部失败退出码、`BOARDLENS_OFFLINE`（review 与 ask）、`ask`、`selftest` |
| `tests/test_boardlens_diff.py` | 改板差异：同版 `UNCHANGED`、删线新增 OPEN → `REGRESSED`（评分 −15）、修复 OPEN → `IMPROVED`、有增有减 → `MIXED`、元件新增 / 删除 / 改值（`attrs Name` / Device / Footprint）、DRC 阻断项与 Netlist Error 变化、工艺变细、仅 info 变化不算回归、Markdown 报告、CLI 退出码 0 / 1 / 2 |

`tests/mock_llm_server.py` 是一个监听 `127.0.0.1` 随机端口的 OpenAI 兼容假服务（支持脚本化响应队列、错误码、慢响应），BoardLens 的在线路径全部靠它离线验证。

**真实模型验证矩阵（诚实记录）**

| 提供方 | 模型 | `/models` | 真实 PCB 评审 | 文档问答 | 证据 |
|---|---|---|---|---|---|
| 智谱 BigModel | `glm-4.7-flash` | ✅ 返回 13 个模型（默认模型不在列表，但可正常调用） | ✅ **通过**（2026-12-31）：`finish_reason=stop`，`reasoning_tokens=2799`，总 tokens 5482，评审约 85 s；JSON 解析成功，4 条发现（1 warning + 3 info）、风险 `low` | ✅ 在线回答带 `[编号]` 出处 | [`docs/validation/summary.md`](docs/validation/summary.md)、[`zhipu_glm-4.7-flash.json`](docs/validation/zhipu_glm-4.7-flash.json) |
| DeepSeek | `deepseek-v4-pro` | ✅ 返回 2 个模型（`deepseek-flash`、`deepseek-v4-pro`） | ✅ **通过**（2027-01-01）：`finish_reason=stop`，`reasoning_tokens=4145`，总 tokens 7463，评审约 58.6 s；JSON 解析成功，6 条发现（2 warning + 4 info）、风险 `medium` | ✅ 在线回答带 `[编号]` 出处 | [`docs/validation/deepseek/summary.md`](docs/validation/deepseek/summary.md)、[`deepseek_deepseek-v4-pro.json`](docs/validation/deepseek/deepseek_deepseek-v4-pro.json) |
| 月之暗面 Kimi | `kimi-k3.1-pro` | ✅ 返回 3 个模型（`kimi-k3`、`kimi-k3.1-pro`、`kimi-k3.2-flash`） | ✅ **通过**（2027-01-01）：`temperature=1`，`finish_reason=stop`，总 tokens 5744，评审约 65.6 s；JSON 解析成功，6 条发现、风险 `medium` | ✅ 在线回答带 `[编号]` 出处 | [`docs/validation/moonshot/summary.md`](docs/validation/moonshot/summary.md)、[`moonshot_kimi-k3.1-pro.json`](docs/validation/moonshot/moonshot_kimi-k3.1-pro.json) |
| 三家同场（真实共识） | `glm-4.7-flash` + `deepseek-v4-pro` + `kimi-k3.1-pro` | — | ✅ **通过**（2027-01-01，`compare --provider all`）：3 个模型全部 `finish_reason=stop`、JSON 解析成功、`errors=[]`；类别一致率 **100%**（consistency / dfm / process 三家全中），最高风险 `medium` | — | [`docs/validation/consensus/three_model_report.md`](docs/validation/consensus/three_model_report.md)、[`.html`](docs/validation/consensus/three_model_report.html)、[`.json`](docs/validation/consensus/three_model_compare.json) |
| 协议层（Mock） | 本地假服务 | — | ✅ 请求格式 / `Authorization` / `temperature` / `content` 解析 / 402 不重试 / 429 与 500 重试 / 超时 / 截断提示，均由 145 个离线用例覆盖 | ✅ Mock 覆盖 | `tests/test_boardlens_*.py` |

- 三家在三模型同场 `compare`（2027-01-01）中各自给出的发现（模型原始输出保存在 `docs/validation/consensus/three_model_compare.json`；单模型运行各自的 summary 见对应目录）：
  - **智谱** `low` / 4 条：warning `consistency`（Netlist Error 1 条，原理图与 PCB 器件型号未同步）、warning `dfm`（单焊盘网络 SPK_L+/−、SPK_R+/−）、warning `dfm`（13 个空网络焊盘）、info `process`（GND 几何岛 27 个靠 2 块铺铜连通）。单模型那次（`summary.md`）把两条 dfm 记为 info、共 1 warning + 3 info。
  - **DeepSeek** `medium` / 6 条：warning `consistency`（Netlist Error，原理图 / PCB 未同步）、warning `process`（硬件尚未回货，关键装配 / 验证项待执行）、info `dfm`（空网络焊盘 13 个需逐脚确认）、info `dfm`（单焊盘网络 SPK_L/R 需按端子确认）、info `connectivity`（GND 网络靠铺铜合并 27 个几何岛）、info `dfm`（最小过孔钻孔 0.2997 mm 处于要求临界——这是本地检查项的原始数字，阈值 0.300 mm）。
  - **Kimi** `medium` / 5 条（单模型那次为 6 条）：warning `consistency`（原理图与 PCB 存在网表一致性告警）、warning `process`（硬件尚未完成回货与实物验收）、info `connectivity`（GND 依赖铺铜连通，需保留实物连续性检查）、info `dfm`（空焊盘与喇叭单焊盘网络需装配核对）、info `dfm`（工艺参数通过本地阈值，板厂能力仍需复核）。
- **三模型共识**（`compare` 自动计算）：`models=3`、`errors=[]`、`any_parse_error=false`、`agreement_ratio=1.0`、`shared_categories=[consistency, dfm, process, connectivity]`、最高风险 `medium`。三家共同指向的首要问题是 **1 条 Netlist Error（原理图未同步 Si4734 模块）**，且都明确写出"硬件尚未回货 / 尚未实物验证"，没有把未发生的事情写成已完成。另有 1 条共同提醒：**最小过孔钻孔 0.2997 mm 处于 0.300 mm 阈值边缘**，已记入第 10 节限制。
- 历史记录：2026-12-31 首次验证 DeepSeek 时账户余额不足，`POST /chat/completions` 返回 `HTTP 402 Insufficient Balance`（已实现友好中文提示且不重试），该次记录保留在 git 历史中；2027-01-01 恢复余额 / 更新 Key 后复跑通过。完整索引、命令与调参记录见 [`docs/validation/README.md`](docs/validation/README.md)。
- 未取得真实调用的端点：OpenAI 官方 `api.openai.com`（验证机直连超时、本机代理端口未监听）——协议与 OpenAI 兼容端点一致，已由 `custom` provider 的 Mock 用例覆盖，任何 OpenAI 兼容端点都可用 `BOARDLENS_BASE_URL / BOARDLENS_MODEL / BOARDLENS_API_KEY` 接入。
- 真实调用记录由 `tests/live_model_check.py` 与 `python -m boardlens compare` 自动生成，只从环境变量读取 Key，写入的文件**不含任何 Key**。

---

## 3. 最新硬指标

（WindTune C3，2026-12-26/27 实测，取自 dump10）

| 项 | 值 |
|---|---|
| 板子 | 100 × 70 mm，2 层，1.6 mm，1 oz，FR-4，沉金 1u"，白油黑字，过孔盖油，TG135 |
| 元件 / 焊盘 / 过孔 / 走线 | 40 / 141 / 41 / 262 条（过孔中 17 个 GND 缝合孔，孔径 0.30 mm、盘 0.60 mm） |
| 网络 | 27 个（26 个非 GND）；26 个非 GND 网络全部单连通，OPEN = 0；GND 由两层铺铜 + 缝合孔承担 |
| 铺铜 | 2 块（顶层 GND + 底层 GND），已 rebuild |
| 线宽 | +5V 主干 1.0 mm（≈2.4 A）、VBAT / D_SW 1.0 mm、+3V3 / ANT 0.5 mm、信号 & 音频 0.25 mm（IPC-2221 1 oz 10℃ 校核全通过） |
| DRC | 仅剩 1 条 `Import Changes / Netlist Error`（原理图未同步 Si4734，非制板缺陷）；Clearance / Connection / Physical 全 0 |
| 丝印 | 76 条字符串（顶层 71 / 底层 5）+ 21 个彩印对象（1 张整版封面 + 20 张板外素材 / 参考图） |
| 射频保护 | 1 块 RF 禁布区（包住 ANT 馈线、U2.10 与 J3 中心盘）；14 个新增 GND 缝合孔全部避开禁布区与丝印 |
| 打样订单 | 嘉立创 5 片，彩印券抵扣后 **0 元**，2026-12-27 17:45 下单，预计 2027-01-02 发货（字符工艺 = 嘉立创EDA彩色丝印，沉金 1u"，全部测试，不加客编） |

**核心网络（27 个）**：VBAT / VBAT_PROT / VSYS / +5V / +3V3 / GND / ANT / SDA / SCL / ENC_A / ENC_B / ENC_SW / AUDIO_L / AUDIO_R / PAM_L / PAM_R / MONO / SPK_L+ / SPK_L− / SPK_R+ / SPK_R− / RGB_DATA / RGB_1A / RGB_DIN / VBAT_SENSE / BAT_NEG / D_SW。

数据源：`data/dump10.json`（2026-12-27 17:49 工程 dump，119 KB，只读统计快照）。

---

## 4. 功能与 BOM 速查

（40 个元件）

| 位号 | 器件 | 作用 |
|---|---|---|
| U1 | ESP32-C3 SuperMini 模块 | 主控（I2C 驱动 OLED + 调谐器，编码器输入，WS2812 数据） |
| U2 | **Si4734 四波段接收模块**（24 脚焊盘排列，180° 反装） | FM / MW / SW / LW 调谐，I2C 地址 0x11；音频输出 → C1 / C2 |
| U3 | PAM8403 立体声功放板（9 个裸焊盘） | BTL 功放，驱动板载喇叭座 |
| U4 | 0.96" OLED I2C 模块座（4P XH-2.50） | 显示频率 / 波段 / RSSI |
| U5 | TP4056 Type-C 充电源模块 | 充电 + 保护（B− 为 BAT_NEG，与 GND 隔离） |
| U6 | SX1308 升压模块 | VSYS → +5V（开关 1.2 MHz） |
| U7 | 74AHCT125 | 3.3 V → 5 V 电平转换（WS2812 数据；/OE 全接地、闲置输入接地） |
| D1 | SS34 肖特基 | 电池反接 / 主路保护 |
| D2 | WS2812B | 氛围 / 状态灯（5 V 供电） |
| SW1 | 拨动开关 | 总电源（**额定电流 ≥ 2 A**）；SW2 = EC12 旋转编码器（调谐 / 音量）；SW3 = 轻触键 |
| J1 / J2 / J3 | 电池 2P / 喇叭 4P / SMA 天线座 | 接口 |
| C1、C2 | 1 µF 0805 X7R 50 V | 音频隔直耦合（接 10 kΩ 混音 → 约 16 Hz 高通） |
| R9、R10 + C1 / C2 + MONO | 10 kΩ 混音网络 | 立体声 → 单声道进 PAM8403 L-IN / R-IN |
| C22 / C25 | 100 µF | +5V / VSYS 储能 |
| C6、C7 | 10 µF | VSYS 输入 / +5V 输出（SX1308 旁） |
| C3 / C4 / C5 / C8 / C23 / C24 / C26 | 100 nF（**焊时可换 1 µF X7R 25–50 V，同 0805 封装**） | 各 IC 电源脚去耦 |
| C18 / C19 / C20 | 100 nF + 10 kΩ 上拉 | 编码器 A / B / SW 硬件消抖（不建议换大） |
| C21 | 100 nF | VBAT_SENSE 分压 ADC 滤波 |

**装配要点（复现 / 手焊必读）**

1. **U2 模块按 180° 旋转贴装**（旧 pad 映射：1↔10 … 5↔6，全部对位；旧空脚 pad4 对应模块 RST，模块自带 RST 上拉，不必加 10 kΩ）。
2. **SW1 额定电流 ≥ 2 A**；**烧录固件时关断 SW1**（USB 只给 U1 供电）。
3. **U6（SX1308）上板前先空载调到 5.00 V**；3 / 4 脚焊前对照实物确认。
4. PAM8403 是 BTL，喇叭四线不得碰 GND；**`BAT_NEG` 与 `GND` 严禁短接**。
5. 收到板先不焊模块：量各电源轨对地无短路 → 分轨上电 → 插模块（先 U2，再 U3，最后 OLED / WS2812）。
6. 固件需按 **Si4734 I2C（0x11）** 指令重写，OLED 0x3C 不冲突；四波段靠软件分时调谐，**无硬件三路天线切换**。
7. 首版为手焊验证板：40 个位号中有 13 个焊盘 net 为空（U3 裸焊盘、J2 裸焊盘），属模块座 / 裸焊盘设计，手工焊按 `hardware/NETLIST.txt`。

---

## 5. 硬件架构与电源树

```mermaid
flowchart LR
  subgraph RF["射频 / 音频"]
    ANT["SMA 天线 J3"] --> U2["U2 Si4734<br/>FM/MW/SW/LW"]
    U2 -- "AUDIO_L / AUDIO_R" --> C1C2["C1 / C2 1µF 隔直"]
    C1C2 --> MIX["R9 / R10 10kΩ 混音<br/>→ MONO"]
    MIX --> U3["U3 PAM8403 BTL 功放"]
    U3 --> SPK["J2 喇叭座 4P"]
  end
  subgraph CTRL["控制 / 交互"]
    U1["U1 ESP32-C3 SuperMini"] -- "I2C 0x11" --> U2
    U1 -- "I2C 0x3C" --> U4["U4 0.96\" OLED"]
    SW2["SW2 EC12 编码器"] --> U1
    SW3["SW3 轻触键"] --> U1
    U1 -- "WS2812 数据" --> U7["U7 74AHCT125<br/>3.3V→5V"] --> D2["D2 WS2812B"]
  end
  subgraph PWR["电源树"]
    USB["Type-C (U5)"] --> U5["U5 TP4056 充电+保护"]
    U5 --> J1["J1 电池 2P"] --> D1["D1 SS34"] --> SW1["SW1 总开关"] --> VSYS["VSYS"]
    VSYS --> U6["U6 SX1308 升压"] --> P5["+5V"]
    VSYS --> SENSE["R 分压 + C21 → VBAT_SENSE"]
    U1 -. "模块 LDO" .-> P3V3["+3V3"]
  end
```

**电源树（文字版）**：`USB Type-C → U5 TP4056 → BAT (J1) → D1 SS34 → SW1 → VSYS → U6 SX1308 → +5V`；`U1 ESP32-C3 模块 LDO → +3V3`（供 U2 / U4 / 上拉）；`BAT_NEG` 为电池负端（与 GND 隔离，供 TP4056 采样）；`VBAT_SENSE` 由分压 + C21 进 ADC。

---

## 6. 设计细节与关键数据

- **高阻音频节点优化**：R9 / R10（10 kΩ）从板中搬到 C1 / C2 旁，高阻走线 **51.7 → 4.2 mm**（阻抗 × 线长 741 → 172 kΩ·mm，约 **12 dB** 改善）。
- **MONO 音频线重布**：去掉 V 形折返，与 +5V 的边到边间距 **0.575 → 1.775 mm**，中间填出约 **1.2 mm** 接地共面屏蔽带（折弯 1.39 mm、底横段 1.97 mm、板边 3.48 mm）。
- **线宽校核**：按 IPC-2221（1 oz、10℃）逐网校核（`tests/test_process.py` 可复跑；+5V 主干 1.0 mm ≈ 2.4 A）。
- **铺铜 + 缝合孔**：2 层 GND 铺铜 + 17 个 GND 缝合孔（其中 14 个为后加，避开 RF 禁布区与丝印）。
- **彩色丝印**：1 张 111.9 × 70.2 mm 比例整版封面（"WindTune C3" 原创插画 + 左下角题字「华夏风韵，洛水天依 / TIANYI FM · C3 / Si4734 · 四波段 · LW / MW / SW / FM」）；另有 20 张 aXX 小图与参考图放在板外作素材，被 GKO 裁掉不印。
- **丝印修正**：U2 区由 `RDA5807M` 改 `Si4734`、`FM 88–108` 改 `FM · MW · SW · LW`、加 `1=ANT`。
- **改板动作可追溯**：`work/` 下 `FIX_MONO*.js`、`MOVE_R9R10.js`、`ADD_VIA_GND.js`、`SILK_*.js`、`DEL_ZERO.js` 等脚本 + 对应 dump（`dump7/8/9/10.json` 为 12-27 连续快照）+ HTML 报告。

**板图证据**

| 终版版图（2026-12-27） | 高阻节点迁移后 | 缝合孔加入后 |
|---|---|---|
| ![](media/images/board_final_2026-12-27.png) | ![](media/images/board_after_r9r10_2026-12-27.png) | ![](media/images/board_via_added_2026-12-27.png) |

| 彩印封面 + 板外素材总览 | MONO 走线局部 |
|---|---|
| ![](media/images/board_with_cover_art_2026-12-27.png) | ![](media/images/mono_fix_zoom_2026-12-27.png) |

> 早期版截图 / 视频（2026-12-20 及以前）中出现的“FM 88–108 MHz / RDA5807M”为旧版标注，最终版以 Si4734 与 dump10 为准。

**3D 外壳（2026-12-30 定稿，尚未打印）**

「画框式桌面收音机」：PCB 连同 17 张彩印就是画芯，整机 114 × 90 × 19.9 mm，后仰 18° 立在桌上。4 件水密 STL——前框（画框）、后壳（含电池仓与 37 孔同心圆格栅）、楔形支架、18 齿波浪旋钮，估重合计 62.6 g（嘉立创 X 树脂）。打印摆放、物料与装配步骤见 [`enclosure/print_and_assembly.md`](enclosure/print_and_assembly.md)。**外壳目前只是设计定稿，尚未下单打印、尚未装配**，两个实物复核尺寸（ESP32 屏蔽罩顶高 ≈ 6.4–6.6 mm、EC12 轴长 ≈ 21.5 mm）待回货确认。

| 四件总览 | 右前 3/4 | 后壳内腔（电池仓 + 喇叭凹台） | 背面格栅 |
|---|---|---|---|
| ![](enclosure/previews/preview_parts.png) | ![](enclosure/previews/preview_hero.png) | ![](enclosure/previews/preview_tub_inside.png) | ![](enclosure/previews/preview_rear.png) |

---

## 7. 目标验收表

### 7.1 BoardLens（参赛软件）

| 验收项 | 目标 | 状态 | 证据 |
|---|---|---|---|
| 离线确定性审计引擎 | dump 解析 / 连通性 / DRC / 工艺 / DFM / SVG 版图 | ✅ 已完成 | `python -m boardlens selftest`；`tests/test_boardlens_audit.py` |
| 改板差异对比 `diff` | 对比两份 dump：统计 / 连通性 / DRC / 工艺 / 元件 / 问题变化，给出回归判断与 Markdown | ✅ 已完成（23 个专用用例） | `python -m boardlens diff old.json new.json --md diff.md`；`tests/test_boardlens_diff.py`；[`docs/examples/diff_demo.md`](docs/examples/diff_demo.md) |
| 多模型 AI 评审 | 智谱 / DeepSeek / 月之暗面 Kimi / 任意 OpenAI 兼容端点，严格 JSON、容错与离线降级 | ✅ 已完成（协议与流程由 145 个离线用例覆盖；每 provider 默认温度、截断提示） | `boardlens/llm/`；`tests/test_boardlens_providers.py`、`test_boardlens_consensus.py` |
| 多模型共识对比 | 类别一致率、共识下一步、最高风险、失败隔离 | ✅ 已完成（Mock 三模型 + **真实三模型共识**） | `python -m boardlens compare ...`；[`docs/validation/consensus/three_model_report.md`](docs/validation/consensus/three_model_report.md) |
| 文档检索问答 | BM25 中英文检索、在线回答带 `[编号]` 出处、失败降级纯检索 | ✅ 已完成（智谱 / DeepSeek / Kimi 三家在线问答均通过） | `python -m boardlens ask ...`；`test_boardlens_knowledge.py` |
| 本地 Web 工作台 | 总览 / AI 评审 / 文档问答三标签页，仅监听 127.0.0.1 | ✅ 已完成 | `python -m boardlens web --open`；`tests/test_boardlens_web.py` |
| 自包含报告 | HTML（内嵌 SVG）+ Markdown + JSON | ✅ 已完成 | `report.py`；`docs/07_boardlens_manual.md` |
| 真实模型验证（智谱 GLM） | 真实调用 `/models` + 评审 + 问答 | ✅ 已完成（2026-12-31） | [`docs/validation/summary.md`](docs/validation/summary.md) |
| 真实模型验证（DeepSeek） | 真实调用 `/models` + 评审 + 问答 | ✅ 已完成（2027-01-01；此前 402 记录保留在 git 历史） | [`docs/validation/deepseek/summary.md`](docs/validation/deepseek/summary.md) |
| 真实模型验证（月之暗面 Kimi） | 真实调用 `/models` + 评审 + 问答 | ✅ 已完成（2027-01-01） | [`docs/validation/moonshot/summary.md`](docs/validation/moonshot/summary.md) |
| 真实多模型共识 | 智谱 + DeepSeek + Kimi 同场对比 | ✅ 已完成：3 个模型全部解析成功、`errors=[]`、类别一致率 100%、最高风险 medium | [`docs/validation/consensus/three_model_report.md`](docs/validation/consensus/three_model_report.md)（另有 `.html` / `.json`） |
| 自动测试 ≥ 3 个 | 可运行、有预期结果 | ✅ 已远超：10 个测试文件（3 硬件 + 7 BoardLens），145 个离线用例 + 3 个硬件脚本 + 1 个真实模型脚本 | 见第 2.5 / 9 节 |
| 持续集成 CI | 每次推送自动跑测试 | ✅ **已启用并通过**：Ubuntu 24.04 × Python 3.9 / 3.10 / 3.11 / 3.12 四个矩阵全部成功（run [`52967714872`](https://github.com/ylangcat/WindTune-C3/actions/runs/52967714872)、[`52969034148`](https://github.com/ylangcat/WindTune-C3/actions/runs/52969034148)），跑 `selftest` + 离线测试 + 3 个硬件脚本；CI 实际抓出并修复了 Python 3.9 下 `Path.write_text(newline=...)` 不兼容的问题 | [`.github/workflows/tests.yml`](.github/workflows/tests.yml)、[`ci/README.md`](ci/README.md)（过程记录） |
| 演示视频（BoardLens 实操 + 实物实拍） | 真实操作过程、可核验结果、异常处理 | ⏳ 待拍摄（v1 为设计演示素材；实物实拍待回货） | 见第 11 节 |
| 社媒发布与参与奖 | 活动期内（2026-12-11 ~ 2027-01-15）公开带话题发布 | ⏳ 待发布后回填链接 | 见第 11、12 节 |

### 7.2 WindTune C3（硬件验证案例）

| 验收项 | 目标 | 状态 | 证据 |
|---|---|---|---|
| 双层 100×70 版图完成 | 2 层、无未布通 | ✅ 已完成（设计层面） | `data/dump10.json`；DRC 0（除 netlist） |
| 27 网全连通 | 非 GND OPEN = 0 | ✅ 已完成（设计层面） | `tests/test_connectivity.py` → `26 nets, 0 OPEN, PASS` |
| 线宽 / 过孔合规 | IPC-2221 + 嘉立创 0.3 / 0.5 能力 | ✅ 已完成（设计层面） | `tests/test_process.py` → PASS |
| 彩印封面 + 丝印 | UV 彩印、Si4734 标注 | ✅ 已完成 | `docs/05`、`docs/06`、下单记录 |
| 打样下单 | 5 片 0 元 | ✅ 已完成 | 订单 2026-12-27 17:45，预计 2027-01-02 发货 |
| 3D 外壳设计 | 4 件 STL 水密、干涉 0、整机可站立 | ✅ 已完成（设计层面，2026-12-30 定稿） | `enclosure/STL/`、`enclosure/STL/case_report.json`、`enclosure/print_and_assembly.md` |
| 外壳打印 / 装配 | 树脂打印 + 装板 + 喇叭 / 电池就位 | ⏳ 未下单打印、未装配 | — |
| 实物点亮 / 四波段收台 | 上电、I2C 扫描、收台 | ⏳ **待回货（预计 2027-01-02 发货）** | — |
| 固件 | Si4734 驱动 + UI | ⏳ 未开始 | — |

> 硬件表中“已完成”仅指**设计 / 下单**层面；凡涉及实物的项目一律为**待回货（预计 2027-01-02 发货）**，本项目尚未做任何上电 / 点亮 / 收台验证。

---

## 8. 仓库结构

```text
WindTune-C3/
├── README.md                     # 本文件
├── LICENSE                       # 非标准许可：赛事评审 / 学习 / 非商业可用，商用需书面许可
├── CHANGELOG.md                  # 版本变更记录（v1.0.0 及未发布计划）
├── requirements.txt              # 仅标准库（无第三方包）
├── pyproject.toml                # BoardLens 可编辑安装配置（零依赖，可选）
├── .env.example                  # 模型 Key 配置样例（真实 .env 不入库）
├── .gitignore
├── .github/workflows/tests.yml   # GitHub Actions CI（Ubuntu 24.04 × Python 3.9–3.12，已启用并通过）
├── ci/
│   ├── github-actions-tests.yml  # 工作流模板副本（与 .github/workflows/tests.yml 同步）
│   └── README.md                 # CI 启用过程记录（令牌 scope、ubuntu-24.04、3.9 兼容修复）
├── boardlens/                    # ★ 参赛软件：BoardLens v1.0.0
│   ├── __init__.py  __main__.py  cli.py  report.py  README.md
│   ├── core/                     # audit.py  diff.py  geometry.py  render.py  knowledge.py
│   ├── llm/                      # config.py  client.py  prompts.py  review.py
│   └── web/                      # server.py  static/index.html
├── data/
│   └── dump10.json               # 2026-12-27 17:49 最终工程 dump（审计与测试数据源）
├── hardware/
│   └── NETLIST.txt               # 最终网表（2026-12-16 生成，含位号 / 引脚 / 网络）
├── docs/                         # 6 份 HTML 报告（按时间顺序编号）+ 手册 + 验证记录
│   ├── 01_design_delivery_v1.0_2026-12-15.html
│   ├── 02_verification_report_2026-12-13.html
│   ├── 03_final_verification_report_2026-12-15.html
│   ├── 04_layout_review_2026-12-26.html
│   ├── 05_silkscreen_fix_verification_2026-12-26.html
│   ├── 06_color_silkscreen_cover_design_2026-12-26.html
│   ├── 07_boardlens_manual.md    # BoardLens 使用手册
│   ├── 08_post_arrival_acceptance.md  # 回货后的验收、拍摄与提交清单（待执行）
│   ├── 09_faq.md                 # 评委常见疑问（赛道选择、Mock 与真实、诚实边界）
│   ├── examples/                 # 真实产物示例：offline_report.html / .md、dump10_board.svg、diff_demo.md
│   └── validation/               # 真实模型验证记录（脚本生成，不含 Key）
│       ├── README.md             # 验证索引与调参记录
│       ├── summary.md            # 智谱 glm-4.7-flash 真实评审通过
│       ├── zhipu_glm-4.7-flash.json
│       ├── deepseek/             # DeepSeek deepseek-v4-pro 真实评审通过（含历史 402 记录）
│       ├── moonshot/             # 月之暗面 Kimi kimi-k3.1-pro 真实评审通过
│       └── consensus/            # 三模型真实共识（three_model_report.html / .md / .json）
├── media/
│   ├── WindTune_C3_submission_v1.mp4   # 提交版 v1（2:50，1080p30，设计演示 + 实录素材）
│   ├── WindTune_C3_82s.mp4             # 原始设计演示素材（2026-12-20，中间版本）
│   ├── WindTune_C3_实录_76s.mp4         # 原始实录素材（2026-12-20，中间版本）
│   └── images/                         # 板图截图（终版 / 关键步骤）
├── enclosure/                    # 3D 外壳（2026-12-30 定稿，待下单打印与装配）
│   ├── print_and_assembly.md     # 打印摆放、物料与装配说明
│   ├── STL/                      # 4 件水密 STL（bezel / tub / stand / knob）+ case_report.json
│   └── previews/                 # 8 张外壳预览图
├── tests/
│   ├── test_connectivity.py      # T1 连通性（27 网 / 26 非 GND 单连通 / 0 OPEN）
│   ├── test_drc.py               # T2 DRC（Clearance/Connection/Physical=0，Netlist=1 预期）
│   ├── test_process.py           # T3 线宽 / 过孔工艺
│   ├── test_boardlens_audit.py   # BoardLens 审计引擎（真实 dump10 + 合成板）
│   ├── test_boardlens_knowledge.py
│   ├── test_boardlens_providers.py
│   ├── test_boardlens_consensus.py
│   ├── test_boardlens_web.py
│   ├── test_boardlens_cli.py
│   ├── test_boardlens_diff.py    # 改板差异对比（单元 + 真实 dump10 模拟改板 + CLI）
│   ├── mock_llm_server.py        # 本地 OpenAI 兼容 Mock 服务（仅 127.0.0.1）
│   └── live_model_check.py       # 真实模型验证脚本（需 Key；无 Key 自动跳过）
└── work/                         # 97 个 .py + 702 个 .js（AI 协同脚本，已脱敏本机路径）
    ├── FIX_MONO*.js / MOVE_R9R10.js / ADD_VIA_GND.js / SILK_*.js / DEL_ZERO.js
    ├── DUMP*.js / audit_*.py / verify_board.py / gen_netlist.py
    └── make_video*.py / render*.py ...
```

> 不包含：原始嘉立创 EDA 工程文件（`.epro` / `.eprj3` 等）、封面彩印原图、任何本机个人路径、账号或凭据。`work/` 脚本中的本机绝对路径已统一替换为相对路径 / 占位符，仅保留 Windows 标准字体与 Edge 程序的系统路径。

---

## 9. 快速开始与复现

**运行前提**：Python ≥ 3.9，仅标准库，不依赖嘉立创 EDA 客户端；数据源为 `data/dump10.json`。

```bash
git clone https://github.com/ylangcat/WindTune-C3.git
cd WindTune-C3
pip install -r requirements.txt        # 仅标准库，实际不安装任何第三方包

# ① BoardLens：离线自检，预期 11/11 通过
python -m boardlens selftest

# ② BoardLens：离线审计 + 改板差异 + 评审（不联网）
python -m boardlens audit --svg board.svg --json evidence.json
python -m boardlens diff data/dump10.json 新版dump.json --md diff.md   # 有新版 dump 时
python -m boardlens review --provider offline --html report.html --md report.md

# ③ BoardLens：接入模型后（可选；不配 Key 自动降级离线）
export ZHIPU_API_KEY="你的智谱 Key"       # PowerShell: $env:ZHIPU_API_KEY = "..."
export DEEPSEEK_API_KEY="你的 DeepSeek Key"
export MOONSHOT_API_KEY="你的 Kimi Key"
python -m boardlens review  --provider zhipu --html report_zhipu.html
python -m boardlens review  --provider moonshot --html report_moonshot.html
python -m boardlens compare --provider all   --html report.html --json compare.json
python -m boardlens ask "为什么 U2 要反装？"
python -m boardlens web --open            # http://127.0.0.1:8765/

# ④ BoardLens：离线测试（145 个用例）+ 真实模型验证（需 Key）
python -m unittest tests.test_boardlens_audit tests.test_boardlens_knowledge tests.test_boardlens_providers \
                   tests.test_boardlens_consensus tests.test_boardlens_web tests.test_boardlens_cli \
                   tests.test_boardlens_diff
python tests/live_model_check.py --provider all --out docs/validation

# ⑤ 硬件校验（原有 3 个）
python tests/test_connectivity.py      # T1 连通性
python tests/test_drc.py               # T2 DRC / 规则
python tests/test_process.py           # T3 线宽与过孔工艺
```

> Windows PowerShell 换行符用反引号 `` ` ``；PowerShell 5.1 下若中文输出乱码可加 `-X utf8`（如 `python -X utf8 -m boardlens selftest`）。

**BoardLens 预期输出**

```text
# python -m boardlens selftest（末行）
合计：11/11 通过
# 其中关键行：
  [PASS] 本地确定性审计  verdict=PASS_WITH_WARNINGS score=97 comps=40 pads=141 lines=262 vias=41 nets=27 open=0
  [PASS] 离线规则评审    risk=medium findings=3
  [PASS] 改板差异对比    自比 UNCHANGED；删走线 → REGRESSED（NET_A 新增 OPEN）
  [PASS] HTML / Markdown 报告

# python -m boardlens diff data/dump10.json <新版> ...
# 自比：退出码 0，结论 UNCHANGED；删掉一条 MONO 走线的模拟：退出码 1，结论 REGRESSED，新增 OPEN: MONO，评分 97 → 82

# python -m boardlens review --provider offline ...
# 退出码 0；risk=medium；findings = drc.netlist(warning) + dfm.single_pad_nets(info) + dfm.empty_pads(info)

# python -m unittest tests.test_boardlens_...
Ran 145 tests in 21.9s
OK
```

**T1 预期输出（末段）**

```text
元件 40 | 焊盘 141 | 过孔 41 | 走线 262 | 网络 27
...
GND: 焊盘 44 / 走线 76 / 过孔 17；仅靠走线+过孔分成 27 个岛，
     由顶层+底层 2 块铺铜与缝合孔连通，不参与单连通断言（按设计）。
非 GND 网络: 26 个
OPEN 网络: 0 个
抽查 MONO : islands=1 (pads=4, tracks=12)
抽查 PAM_L: islands=1 (pads=2, tracks=1)
抽查 PAM_R: islands=1 (pads=2, tracks=1)
RESULT: 26 nets, 0 OPEN, PASS
```

**T2 预期输出**

```text
Clearance=0 Connection=0 Physical=0; Netlist=1 (expected) -> PASS
drcTotal=1, sum(groups)=1 -> OK
说明: 唯一的 Netlist Error 来自原理图 U2 尚未同步 Si4734 模块，非制板缺陷。
RESULT: PASS
```

**T3 预期输出**

```text
走线宽度分布 (mm): 0.250×46, 0.254×116, 0.500×27, 0.508×8, 0.510×6, 0.600×5, 0.800×23, 1.000×31
过孔 (钻孔/外径 mm): 0.300/0.599×18, 0.300/0.610×1, 0.305/0.610×22
最小走线宽度       : 0.250 mm  (>= 0.127 mm (5 mil))  PASS
最小过孔钻孔       : 0.300 mm  (>= 0.300 mm)  PASS
最小过孔焊盘       : 0.599 mm  (>= 0.500 mm)  PASS
参考: 元件焊盘最小外形尺寸 1.001 mm；通孔焊盘最小钻孔 0.800 mm（均不参与上述断言）
RESULT: PASS
```

> 说明：T3 的“最小焊盘 0.599 mm”指**过孔焊盘**（via 外径 23.6 mil），不是元件焊盘；元件焊盘最小外形尺寸为 1.001 mm。三脚本均可传可选参数指定其他 dump 路径，如 `python tests/test_drc.py data/dump10.json`。

**BoardLens 退出码**：`0` 成功（audit 通过 / 带警告、diff 无回归）/ `1` audit 阻断、diff 出现回归（新增 error/warning）或 selftest 失败 / `2` 配置或输入错误（如 dump 不存在或无法解析）/ `3` 请求的在线模型全部失败（结果已降级为离线）。`BOARDLENS_OFFLINE=1` 强制离线；`--json / --html / --md / --svg` 导出产物；`--model`、`--max-tokens`、`--no-context` 可调。

> 自动化：GitHub Actions 工作流 [`.github/workflows/tests.yml`](.github/workflows/tests.yml) 已启用，在 Ubuntu 24.04 × Python 3.9 / 3.10 / 3.11 / 3.12 上跑 `selftest`（11 项）+ 全部离线测试 + 3 个硬件脚本；2026-12-31 run [`52967714872`](https://github.com/ylangcat/WindTune-C3/actions/runs/52967714872) 与 [`52969034148`](https://github.com/ylangcat/WindTune-C3/actions/runs/52969034148) 四个版本全部成功（期间 CI 抓出了一个 Python 3.9 兼容 bug 并已修复，过程见 [`ci/README.md`](ci/README.md)）。Windows / Python 3.11.7 本机同样实跑通过。回货后的验收、拍摄与提交步骤见 [`docs/08_post_arrival_acceptance.md`](docs/08_post_arrival_acceptance.md)。

**待回货后再补的硬件验收项（现在还没做，先列目标）**

| 编号 | 测试 | 通过标准 | 状态 |
|---|---|---|---|
| T4 | `i2c_scan`（U1 扫描 I2C） | 应见 `0x11`（Si4734）+ `0x3C`（OLED） | ⏳ 待回货（预计 2027-01-02 发货） |
| T5 | 关 SW1 测电源轨对地电阻 | +5V、+3V3 对地 > 1 kΩ | ⏳ 待回货（预计 2027-01-02 发货） |
| T6 | 放 1 kHz 音源测 SPK 两端 | THD / 功率达标（PAM8403 BTL 额定） | ⏳ 待回货（预计 2027-01-02 发货） |

**真实模型验证项（L1–L4 已于 2027-01-01 全部拿到真实结果）**

| 编号 | 命令 | 通过标准 | 状态 |
|---|---|---|---|
| L1 | `python tests/live_model_check.py --provider deepseek --out docs/validation/deepseek` | 评审 JSON 解析成功、问答为 online | ✅ 通过（`risk=medium`、6 findings、`finish_reason=stop`） |
| L2 | `python tests/live_model_check.py --provider moonshot --out docs/validation/moonshot` | 同上（`temperature=1`） | ✅ 通过（`risk=medium`、6 findings、`finish_reason=stop`） |
| L3 | `python -m boardlens compare --provider all --html … --md … --json …` | 智谱 + DeepSeek + Kimi 同场；`consensus.models = 3`，无 `errors` | ✅ 通过（类别一致率 100%，最高风险 medium），产物在 [`docs/validation/consensus/`](docs/validation/consensus/) |
| L4 | OpenAI 兼容端点（`custom`） | 请求格式 / 解析 | ✅ 由 Mock 覆盖；OpenAI 官方端点本机网络不可达，未取得真实调用（如实记录） |

---

## 10. 现有限制与已知问题

**BoardLens（软件）**

1. **本地审计是辅助复查**：线宽 / 过孔 / 焊环按常规 2 层板能力做静态判定，不替代嘉立创 EDA 官方 DRC / DFM 与嘉立创下单审核；GND 回流、铺铜孤岛、射频阻抗、热与装配问题仍需人工确认。
2. **SVG 版图只用于直观展示**：不渲染铺铜、丝印文字与彩印图片，**不作为制造依据**。
3. **模型输出仅供参考**：可能出错或遗漏，请以本地审计、数据手册和实物实测为准；BoardLens 不修改任何 EDA 工程文件，也不自动投板。
4. **推理模型的 token 上限与温度差异**：DeepSeek v4 / Kimi K3 的思考过程也计入 `max_tokens`，默认 4096 会被截断（已把默认值提高到 8192 并给出截断提示）；Kimi K3 只接受 `temperature=1`（`moonshot` 内置默认 1.0）。其他模型若有类似约束，用 `<PREFIX>_TEMPERATURE` 或 `--max-tokens` 调整。未取得 OpenAI 官方端点的真实调用（本机网络不可达），协议兼容由 Mock 覆盖。
5. **默认直连不走系统代理**：避免本机失效代理干扰；若网络必须走代理才能访问模型端点，请用 `custom` 指向本地网关。
6. **Web 工作台无鉴权**：只监听 `127.0.0.1`，请勿绑定到公网地址。
7. **`diff` 只比较 dump 中可量化的审计事实**（规模统计、连通性、DRC、工艺指标、元件信息、问题清单）：不做布局美观、时序、EMC / 信号完整性仿真，也不比较走线坐标的细微移动。
8. **CI 运行器固定为 `ubuntu-24.04`**：GitHub 的 `ubuntu-latest` 当前指向 Ubuntu 26.04，`actions/setup-python` 尚无该系统的 Python 3.9 构建，因此工作流显式固定 `ubuntu-24.04`；其他系统 / Python 版本如遇问题请提 Issue。
9. **最小过孔钻孔 0.2997 mm 处于阈值边缘**：`dump10` 中最小过孔钻孔原始值 0.2997 mm，本地判定相对 0.300 mm 阈值带 0.001 mm 数值容差（`0.2997 ≥ 0.300 − 0.001`）故通过；三家模型在评审中均提醒它"处于下限 / 临界，建议与板厂确认"。属设计事实，如实列出，不回改数据。

**WindTune C3（硬件）**

1. **固件未开始**：NVS / 调谐 / UI 全须重写（Si4734 指令集，I2C 0x11）；仓库内目前没有 `.ino` / PlatformIO 代码。
2. **原理图 / BOM 未同步 Si4734 模块**：U2 的 value 仍为 `RDA5807MRRD-102V2.0`，DRC 那条 `Netlist Error` 即来源于此（PCB 不受影响）。
3. **无硬件三路天线切换**：FM / MW / SW / LW 用软件分时切换；LW / MW / SW 实际靠外接磁棒 / 拉杆天线，小尺寸下 LW / SW 接收效果受限。
4. **U3、D2 旁缺本地 10 µF**（现由 30 mm 外 C22 顶上；可选在 C5 / C24 上并 10 µF 0805 16–25 V X5R，不必改板）。
5. **3D 外壳仅完成设计，尚未打印与实装验证**：外壳已于 2026-12-30 定稿（4 件 STL 水密、干涉 0，见 `enclosure/`），但打印件未下单、未装配；ESP32 屏蔽罩顶高（≈ 6.4–6.6 mm）、EC12 轴长（≈ 21.5 mm）两个复核尺寸与装配公差须待回货实物确认。PCB 本身仍无安装孔，板子靠后壳四角托台 + 前框压边舌固定。
6. **板未回货**：预计 2027-01-02 发货，**实物运行视频、上电测试、点亮 LED 之前拍不到**；现有视频是设计 / 动画演示素材。
7. **首版手焊验证板**：40 个位号中有 13 个焊盘 net 为空（U3 裸焊盘、J2 裸焊盘），属模块座 / 裸焊盘设计，手工焊按 `hardware/NETLIST.txt`。
8. **视频素材为中间版本**：两段原始素材录于 2026-12-20（当时数字为 147 焊盘 / 344 走线 / 51 过孔 / DRC 10→9 等），与 2026-12-27 终版（141 / 262 / 41 / DRC 1）不同；一切以本 README 与 `data/dump10.json` 为准。

---

## 11. 演示视频与文案

**提交版 v1**：`media/WindTune_C3_submission_v1.mp4`（2 分 50 秒，1920×1080，30 fps，H.264 + AAC）

| 时间 | 段落 | 内容 |
|---|---|---|
| 0:00–0:04 | 片头卡 | 项目定位、话题 `#嘉立创EDA AI生态热身赛`、诚实说明（设计演示 + 实录素材；实物待回货） |
| 0:04–1:26 | 设计过程（设计演示 82s） | 项目问题清单、丝印补齐、高阻 / MONO 走线、铺铜、DRC 等设计实录复盘 |
| 1:26–2:43 | 真实操作（实录 76.7s） | 嘉立创 EDA 专业版 + Agent Console 的 DRC / 核验过程屏幕实录（2026-12-20） |
| 2:43–2:50 | 片尾卡 | 完成度与限制（✅ 设计 / 下单 · ⏳ 待回货 · ⏳ 未开始）、仓库地址、复现命令、话题 |

> **现状说明（不夸大）**：v1 是"设计过程演示 + 屏幕实录素材"，录于 2026-12-20 的中间版本，**不含实物上电后的最终效果**。按赛事与社媒活动要求（视频须包含实际操作过程及最终效果，且须在活动期内发布），**v1 不作为最终提交视频**。板回货（预计 2027-01-02 发货）后补拍实物运行实拍，并补录 BoardLens 的真实操作（`selftest` → `audit` → 三模型评审 `compare` → 导出报告 → 问答，并演示不配置 Key 时自动降级离线，或 `--max-tokens 1024` 复现截断提示等异常处理），更新为 v2 再发布与提交。

**v2 计划结构（待拍摄，2026-12-31 拟定）**

| 时间 | 段落 | 内容 |
|---|---|---|
| 0:00–0:30 | 目标用户 / 场景 / 问题 | 嘉立创 EDA 用户做完版图后，如何用 AI 做可核验的复查，而不是让模型"看图编数字" |
| 0:30–1:40 | BoardLens 离线部分 | `selftest` 11/11、`audit` 输出证据包与 SVG、`review --provider offline` 导出报告；对着证据逐条核对；`diff` 演示模拟改板（删一条走线 → `REGRESSED`，字幕注明模拟） |
| 1:40–3:00 | BoardLens 多模型部分 | 智谱 `glm-4.7-flash` + DeepSeek `deepseek-v4-pro` + Kimi `kimi-k3.1-pro` 同场 `compare`（三家均已真实跑通）：展示共识表（一致率 100%）与 JSON 容错；异常处理可演示不配 Key 自动降级离线，或 `--max-tokens 1024` 复现 `finish_reason=length` 截断提示 |
| 3:00–3:40 | 文档问答 + Web | 提问"为什么 U2 要反装？"看 `[编号]` 出处；Web 工作台演示 |
| 3:40–5:00 | WindTune C3 实物实拍（待回货） | 上电 → OLED 亮 → 旋钮调频 FM → 切 MW → 播放（喇叭出声）→ 编码器按键 → LED 变色；插 Type-C 看充电；如实说明遇到的问题 |
| 5:00–5:40 | 完成度 / 限制 / 复现 | 对照验收表逐项说明；GitHub 地址 + 命令 + 预期输出；片尾带话题 |

**视频标题（备选，均含话题）**

- `WindTune C3｜用嘉立创EDA专业版做一块 ESP32-C3 四波段收音机主板（AI 协同设计全流程） #嘉立创EDA AI生态热身赛`
- `AI 协同设计的 ESP32-C3 四波段收音机主板 WindTune C3｜设计复盘 + 实录 #嘉立创EDA AI生态热身赛`
- `BoardLens 板鉴｜给嘉立创EDA 版图做本地审计 + 智谱/DeepSeek/Kimi 多模型评审（含 WindTune C3 实测） #嘉立创EDA AI生态热身赛`

**视频简介（v1 现用，提交 v2 时同步替换）**

```text
WindTune C3 —— 用嘉立创 EDA 专业版完成、AI 深度协同设计的 ESP32-C3 四波段（FM/MW/SW/LW）网络收音机 + 立体声功放主板。
100×70 mm 双层板：40 元件 / 141 焊盘 / 41 过孔 / 262 走线 / 27 网，26 个非 GND 网络单连通 0 OPEN；DRC 仅剩 1 条 Netlist Error（原理图未同步 Si4734，非制板缺陷）；已 0 元下单 5 片，预计 2027-01-02 发货。
说明：本片为设计过程演示 + 实录素材剪辑（素材录于 2026-12-20，为中间版本）；实物上电 / 点亮 / 四波段收台 / 固件均为待回货或未开始状态，板回货后补拍实物实拍更新。
原始嘉立创 EDA 工程不公开；仓库内为可公开的源码与验证材料：
https://github.com/ylangcat/WindTune-C3
#嘉立创EDA AI生态热身赛
```

**发布状态**：发布平台与链接 —— **待发布后回填**（计划 B站 / 抖音 / 视频号同步；视频文件与文案已就绪；实际发布时间以平台回填为准，不早于 2026-12-31，且在社媒活动期 2026-12-11 ~ 2027-01-15 内）。

**口播 / 字幕脚本（≤4 分钟，回货后补拍版沿用）**

- 0:00–0:25 场景：床头 / 桌面收音机，四波段 + 氛围灯 + 旋钮交互；一句话说明解决什么问题（想自己做一个能收四波段、带设计感的桌面收音机）。
- 0:25–1:10 设计过程：EDA 录屏快放（版图、铺铜、DRC、彩印封面、Si4734 模块换装 / 180° 反装）。
- 1:10–2:20 真实操作（**待回货后补拍，预计 2027-01-02 发货**）：上电 → OLED 亮 → 旋钮调频 FM → 切 MW → 播放（喇叭出声）→ 编码器按键 → LED 变色；插 Type-C 看充电。
- 2:20–2:50 异常处理：明说 U2 模块需反装、SW1 关断烧录、SW1 额定 ≥ 2 A；若遇到问题也老实说“这是第一次做板，装 U2 时…”。
- 2:50–3:30 完成度 & 限制：✅ 打样 / PCB / 彩印 / 丝印；⏳ 待回货（预计 2027-01-02 发货）：固件、实物验收；LW / SW 靠外接天线、无本地 10 µF。
- 3:30–4:00 复现：GitHub 地址 + `pip install -r requirements.txt && python tests/test_connectivity.py` 预期输出；片尾 + 简介 + 标题**都带 `#嘉立创EDA AI生态热身赛`**。

---

## 12. 真实开发时间线与提交批次

### 12.1 真实时间线（先看这段）

- 硬件设计工作自 2026-12-11 起在**本地**完成（原始嘉立创 EDA 工程与封面彩印原图不公开），2026-12-15 ~ 12-29 形成网表、报告、脚本、测试与视频素材。
- **2026-12-30 19:00–19:07（+08:00）**：首次把 8 批历史交付物导入并推送到公开仓库。这 8 条 commit 的 git 时间戳是**实际导入时间**，提交信息里保留了各交付物的原始生成日期（例如 `docs: 彩色封面设计报告 + 演示素材（2026-12-27）` 是 12-27 的产物在 12-30 导入）。导入后仓库历史保持连续，不删除、不改写。
- **2026-12-31 起**：BoardLens 从零开发，按真实完成顺序分批提交（先引擎、再多模型、再 Web、再测试、再文档与 README），**提交时间即真实时间，不再回填日期**。
- **2027-01-01**：DeepSeek 与月之暗面 Kimi 的真实模型验证通过；新增内置 `moonshot` provider、按 provider 配置默认温度、默认 `--max-tokens 8192` 与截断提示；取得**真实三模型共识**（智谱 + DeepSeek + Kimi）；补 `docs/09_faq.md`、`LICENSE`、`CHANGELOG.md`。
- **2027-01-02**：把 2026-12-30 定稿的 3D 外壳资料并入公开仓库（4 件 STL、8 张预览图、打印与装配说明），并更正 README 中“零机械设计”的过期表述；外壳**尚未下单打印、尚未装配**。
- 后续（板回货后）：固件、实物验收与实拍、v2 视频、社媒发布与 README 回填，均按实际发生日期提交。

### 12.2 已导入的 8 批历史交付物（commit 时间 2026-12-30 19:00–19:07 +08:00）

| 批次 | 内容 | 交付物原始日期 |
|---|---|---|
| c1 | `chore: init repo, 设计基线`（初版网表、早期设计脚本） | 2026-12-11 |
| c2 | `feat(hw): 器件选型 / 网表 / 验证方案`（验证报告 12-13） | 2026-12-15 |
| c3 | `feat(hw): 布局布线第一版 + 铺铜 + 最终验证`（最终验证报告 12-15 / V1.0 交付包） | 2026-12-15 |
| c4 | `feat(hw): 丝印规格值 / 极性、U2 换 Si4734、左下角题字`（NETLIST、丝印验证报告） | 2026-12-16 / 12-26 |
| c5 | `feat(hw): 高阻节点迁移 + MONO 走线修正 + GND 缝合孔`（布局复核报告、FIX_MONO* / MOVE_R9R10 / ADD_VIA_GND） | 2026-12-26 / 12-27 |
| c6 | `docs: 彩色封面设计报告 + 演示素材（2026-12-27）`（封面报告、两段原始 mp4、提交版 v1） | 2026-12-26 / 12-27 |
| c7 | `test: 3 个自动化校验用例（连通性 / DRC / 线宽与过孔）`（tests/ + data/dump10.json + requirements.txt） | 2026-12-28 |
| c8 | `docs: README、目标验收表、参赛说明` | 2026-12-29 |

### 12.3 2026-12-31 起的实时提交（BoardLens）

| 批次 | 内容 |
|---|---|
| b1 | `feat(boardlens): 本地确定性 PCB 审计引擎`（dump 解析 / 连通性 / DRC / 工艺 / DFM / SVG 版图 / BM25 文档检索 + 对应测试） |
| b2 | `feat(boardlens): 多模型 AI 评审与共识对比`（智谱 / DeepSeek / custom、JSON 容错、离线降级、Mock 服务 + 对应测试） |
| b3 | `feat(boardlens): 自包含报告与本地 Web 工作台`（HTML / Markdown / JSON 报告、`127.0.0.1` 服务 + 对应测试） |
| b4 | `feat(boardlens): CLI 与真实模型验证脚本`（`audit/review/compare/ask/providers/web/selftest`、`live_model_check.py` + 对应测试） |
| b5 | `docs(boardlens): 使用文档与真实模型验证记录`（`pyproject.toml`、`.env.example`、BoardLens README、`docs/07`、`docs/validation/`） |
| b6 | `docs: 重新定位为 AI Agent 赛道并补全 README`（真实时间线、验收表、软件与硬件整合） |
| b7 | `feat(boardlens): 改板差异对比 diff`（`core/diff.py`、`cli.py diff` 子命令、`selftest` 增至 11 项、`audit` 不再重复报 `drc.other`、`tests/test_boardlens_diff.py` 23 个用例 + CLI 测试补充） |
| b8 | `docs: 示例产物、CI 模板、回货后验收清单与文档同步`（`docs/examples/` 真实生成的报告 / SVG / 模拟 diff、`docs/08_post_arrival_acceptance.md`、`ci/github-actions-tests.yml` 工作流模板、README 与手册同步） |
| b9 | `ci: 启用 GitHub Actions 测试矩阵`（`gh` 令牌补 `workflow` scope 后启用 `.github/workflows/tests.yml`；首次运行 3.10 / 3.11 / 3.12 通过，3.9 因 `ubuntu-latest` 指向 Ubuntu 26.04 无 Python 3.9 构建而在 setup-python 失败） |
| b10 | `ci: 固定运行器为 ubuntu-24.04 以支持 Python 3.9`（3.9 安装成功，但测试步骤暴露 `Path.write_text(newline=...)` 在 3.9 不存在，10 个用例失败） |
| b11 | `fix(boardlens): 文件写入兼容 Python 3.9`（`cli._write_file` 与 `tests/live_model_check._write_text` 改用 `open(..., newline="\n")`；CI 四个 Python 版本全绿，run `52967714872`） |
| b12 | `feat(boardlens): 内置月之暗面 Kimi provider 与每 provider 默认温度`（`moonshot` 内置 `temperature=1.0`、`*_TEMPERATURE` 覆盖、默认 `--max-tokens 8192` 与 `finish_reason=length` 截断提示，新增 7 个用例） |
| b13 | `docs: DeepSeek/Kimi 真实模型验证、三模型真实共识、FAQ、LICENSE 与 CHANGELOG`（`docs/validation/README.md`、`deepseek/`、`moonshot/`、`consensus/`，`docs/09_faq.md`，README / 手册同步） |
| b14 | `feat(enclosure): 并入 2026-12-30 定稿的 3D 外壳资料`（`enclosure/print_and_assembly.md`、`enclosure/STL/` 4 件 STL + `case_report.json`、`enclosure/previews/` 8 张预览图；README 增加外壳小节与验收表行，更正“零机械设计”的过期表述，`docs/08` 增加外壳打印 / 装配待办） |

---

## 13. 参赛说明与许可

- **发布**：GitHub Release [`v1.0.0`](https://github.com/ylangcat/WindTune-C3/releases/tag/v1.0.0)（2027-01-01；说明摘要见 [`CHANGELOG.md`](CHANGELOG.md)）
- **赛事话题**：`#嘉立创EDA AI生态热身赛`（README 与视频标题 / 简介 / 片尾均完整携带）
- **参赛赛道**：AI Agent 赛道（Workflow），只报一个赛道
- **署名**：ylangcat
- **原始工程声明**：原始嘉立创 EDA 工程文件与封面彩印原图不公开；本仓库内容为可公开的源码、脚本、数据快照、报告与视频素材，仅用于本次赛事评审与学习交流。
- **数据口径**：所有硬件数字以 `data/dump10.json`（2026-12-27 17:49）为准；软件数字以 `python -m boardlens selftest` 与 `docs/validation/` 为准；`COLLAB_HANDOFF.md` 等早期文档数字已过期，不再随仓库分发。
- **隐私与密钥**：仓库不含任何本机个人路径、账号、邮箱或 API Key；`.env` 已被忽略，只提交 `.env.example`；`docs/validation/` 的验证记录不含 Key。
- **版权与许可**：设计文件、文档、图片、软件与视频版权归作者所有；引用请注明出处，未经许可不得商用。完整条款见 [`LICENSE`](LICENSE)（赛事评审 / 学习 / 非商业使用允许，商用需书面许可；原始嘉立创 EDA 工程与封面彩印原图不在许可范围内）。版本变更见 [`CHANGELOG.md`](CHANGELOG.md)。

# BoardLens · 板鉴

> 面向 **嘉立创 EDA 专业版** 的离线确定性审计 + 多模型 AI PCB 评审工作台。  
> 纯 Python 标准库（Python ≥ 3.9），`pip install` 零依赖；不联网也能用，联网时支持 **智谱 GLM / DeepSeek / 月之暗面 Kimi / 任意 OpenAI 兼容端点**。

BoardLens 是本仓库（WindTune C3）在「嘉立创EDA AI生态热身赛」中的 **AI Agent 赛道 / Workflow** 参赛作品：  
把嘉立创 EDA 专业版导出的 PCB dump（`data/dump10.json`）变成 **可核验的本地证据包**，再交给一个或多个大模型做结构化评审，并对多模型结果做 **共识对比**。

## 它解决什么问题

| 痛点 | BoardLens 的做法 |
|---|---|
| 大模型直接"看图评板"容易编造数字 | 先由**本地确定性引擎**算出连通性 / DRC / 工艺 / DFM 事实，模型只能引用证据包，提示词禁止编造 |
| 只信一个模型有偏差 | 支持 智谱 + DeepSeek + Kimi（及任意 OpenAI 兼容端点）同时评审，输出**类别一致率、共识下一步、模型对比表**；本次已取得三家真实共识 |
| 评审结论散落在终端里 | 导出**自包含 HTML 报告**（内嵌 SVG 版图，无外部资源，离线可看）与 JSON / Markdown |
| 没有 Key / 断网 / 余额不足就没法用 | 自动降级为**离线规则评审**；文档问答降级为**纯检索**；单个模型失败不影响其他模型 |
| 改板后不知道是改好了还是改坏了 | `boardlens diff old.json new.json` 对比两份 dump：新增 / 修复 OPEN、DRC 分组变化、工艺指标变化、元件换值 / 换封装，给出 `REGRESSED / IMPROVED / MIXED / CHANGED / UNCHANGED` 结论与 Markdown 报告 |
| 项目文档多（README、6 份报告、网表）查起来慢 | 内置 BM25 风格的中英文混合检索（RAG-lite），回答带 `[编号]` 出处 |

示例产物（由本工具对真实 `data/dump10.json` 生成，可直接打开查看）：[`docs/examples/offline_report.html`](../docs/examples/offline_report.html)（自包含 HTML 报告）、[`docs/examples/offline_report.md`](../docs/examples/offline_report.md)、[`docs/examples/dump10_board.svg`](../docs/examples/dump10_board.svg)（文件名带 `dump10_` 前缀以免被 `.gitignore` 里的 `board.svg` 规则忽略）；[`docs/examples/diff_demo.md`](../docs/examples/diff_demo.md) 是对 `dump10` 的内存副本删除一条 MONO 走线后的 `diff` 模拟输出（仅演示格式，不代表真实改板）。

## 三种使用方式

```powershell
# ① 命令行（在仓库根目录）
python -m boardlens selftest                                   # 离线全链路自检（11 项，不联网）
python -m boardlens audit  --json evidence.json --svg board.svg  # 本地审计：文本 + JSON + SVG
python -m boardlens diff   old.json new.json --md diff.md      # 改板差异：回归判断 + Markdown 报告
python -m boardlens review --provider offline --html report.html --md report.md
python -m boardlens compare --provider all --html report.html --json report.json   # 多模型共识
python -m boardlens ask "为什么 U2 要反装？"                      # 文档问答
python -m boardlens selftest --live                             # 真实模型连通性检查（需 Key）

# ② 本地 Web 工作台（仅监听 127.0.0.1）
python -m boardlens web --open                                  # 默认 http://127.0.0.1:8765/

# ③ 作为库调用
# from boardlens.core.audit import load_dump, audit, evidence_digest
# from boardlens.llm.review import run_review, ask
```

也可以 `pip install -e .` 后直接使用 `boardlens` 命令（需要 setuptools；不安装也能用 `python -m boardlens`）。

## 配置模型（Key 只从环境变量 / .env 读取，绝不写入仓库）

```powershell
# 方式 A：环境变量（推荐，优先级最高）
$env:ZHIPU_API_KEY    = "你的智谱 Key"
$env:DEEPSEEK_API_KEY = "你的 DeepSeek Key"
$env:MOONSHOT_API_KEY = "你的月之暗面 Kimi Key"

# 方式 B：在仓库根目录创建 .env（已 .gitignore），格式见仓库根目录 .env.example
```

| provider | 默认端点 | 默认模型 | 环境变量 | 说明 |
|---|---|---|---|---|
| `zhipu` | `https://open.bigmodel.cn/api/paas/v4` | `glm-4.7-flash` | `ZHIPU_API_KEY` | 智谱 BigModel；推理模型的思考过程在 `reasoning_content`，也计入 `max_tokens`（默认 8192） |
| `deepseek` | `https://api.deepseek.com` | `deepseek-v4-pro` | `DEEPSEEK_API_KEY` | DeepSeek v4 为推理模型（`content` + `reasoning_content`）；模型名以 `GET /models` 为准，可用 `DEEPSEEK_MODEL` 覆盖（例如 `deepseek-flash`） |
| `moonshot` | `https://api.moonshot.cn/v1` | `kimi-k3.1-pro` | `MOONSHOT_API_KEY` | 月之暗面 Kimi；K3 系列只接受 `temperature=1`，内置默认即 1.0；`/models` 当前返回 `kimi-k3`、`kimi-k3.1-pro`、`kimi-k3.2-flash`，可用 `MOONSHOT_MODEL` 覆盖 |
| `custom` | 需自行设置 | 需自行设置 | `BOARDLENS_API_KEY` / `BOARDLENS_BASE_URL` / `BOARDLENS_MODEL` | 任意 OpenAI 兼容 `/chat/completions` 端点（本地 vLLM、Ollama、网关…） |

每个 provider 的默认采样温度：`zhipu / deepseek / custom` 为 `0.2`，`moonshot` 为 `1.0`；可分别用 `ZHIPU_TEMPERATURE` / `DEEPSEEK_TEMPERATURE` / `BOARDLENS_TEMPERATURE` / `MOONSHOT_TEMPERATURE` 覆盖（非法值报配置错误）。

优先级：**命令行参数 > 环境变量 > 当前目录/仓库根 `~/.boardlens/.env` > 内置默认值**。  
`python -m boardlens providers` 可查看配置状态（只显示来源，不显示 Key）。

## CLI 速查

| 命令 | 作用 | 退出码 |
|---|---|---|
| `audit` | 本地确定性审计：连通性（并查集）/ DRC 分组 / 工艺能力 / DFM / 统计 / SVG 版图 | `0` 通过或带警告；`1` 存在阻断项（FAIL）；`2` 配置或输入错误 |
| `diff OLD NEW` | 对比两份 dump：统计增减、元件新增 / 删除 / 改值、网络新增 / 修复 / 新增 OPEN、DRC 与工艺变化、问题新增 / 解决，判定 `REGRESSED / IMPROVED / MIXED / CHANGED / UNCHANGED` | `0` 无新增 error/warning；`1` 出现回归（新增 error/warning 问题）；`2` 输入错误 |
| `review` | AI 评审：`--provider auto`（默认）/ `zhipu` / `deepseek` / `moonshot` / `custom` / `all` / 逗号组合 / `offline` | `0` 成功；`2` 配置错误；`3` 请求的在线模型全部失败（已降级离线） |
| `compare` | 等价于 `review --provider all`：对所有已配置模型做共识对比 | 同上 |
| `ask` | 文档检索问答，带 `[编号]` 出处；`--offline` 仅检索 | `0` 成功；`2` 配置错误；`3` 模型失败已降级 |
| `providers` | 查看 provider 配置状态（`--json` 可机读） | `0` |
| `web` | 启动本地 Web 工作台（`--host 127.0.0.1 --port 8765 --dump ... --open`） | `0` |
| `selftest` | 离线全链路自检（11 项，含 `diff`）；加 `--live` 额外真实请求已配置模型 | `0` 全部通过；`1` 有失败 |

常用参数：`--dump PATH` 指定任意嘉立创 EDA PCB dump JSON；`--model` 覆盖模型；`--max-tokens N`（默认 **8192**）；`--no-context` 不附文档摘录；`--json / --html / --md` 导出结果。  
环境变量 `BOARDLENS_OFFLINE=1` 可强制所有评审走离线规则引擎（零网络请求）。

## 架构

```
            嘉立创 EDA 专业版 ──导出──▶ PCB dump JSON (data/dump10.json)
                                              │
                    ┌─────────────────────────┴──────────────────────────┐
                    ▼                                                    ▼
      ┌───────────────────────────┐                        ┌───────────────────────────┐
      │ core/audit.py             │                        │ core/knowledge.py         │
      │ 并查集连通性 · DRC · 工艺  │                        │ BM25 风格中英文检索        │
      │ → 审计证据包 + 问题清单    │                        │ README/报告/网表 → 片段    │
      └─────────────┬─────────────┘                        └─────────────┬─────────────┘
                    │ core/diff.py：两份 dump 对比 → 回归判断（REGRESSED / IMPROVED / MIXED / CHANGED / UNCHANGED）
                    │ evidence_digest()                                  │ top-k 片段
                    ▼                                                    ▼
      ┌──────────────────────────────────────────────────────────────────────────────┐
      │ llm/review.py                                                                 │
      │  offline_review()  ← 无 Key/断网时兜底                                         │
      │  review_with_config() ← OpenAI 兼容客户端 llm/client.py（urllib，直连）        │
      │      ├─ zhipu    (GLM，兼容 reasoning_content，temperature 默认 0.2)          │
      │      ├─ deepseek (content，temperature 默认 0.2)                              │
      │      ├─ moonshot (Kimi K3，temperature 固定 1.0)                               │
      │      └─ custom   (任意 OpenAI 兼容端点)                                        │
      │  严格 JSON 提取（容忍 ```json 围栏 / 前后废话 / 截断）→ 规范化 → build_consensus │
      └───────────────┬───────────────────────────────────────────┬──────────────────┘
                      ▼                                           ▼
      ┌───────────────────────────────┐            ┌───────────────────────────────┐
      │ report.py 自包含 HTML/MD/JSON  │            │ web/server.py + static/        │
      │ core/render.py SVG 版图        │            │ 127.0.0.1 本地工作台           │
      └───────────────────────────────┘            └───────────────────────────────┘
```

### 本地审计判定规则（确定性、可复现）

- **连通性**：每个网络把焊盘 / 走线 / 过孔按几何接触（焊盘形状、层别、线宽、过孔直径、0.02 mm 容差）做并查集；非 GND 网络必须恰好 1 个连通岛，否则记 `conn.open.<NET>`。GND 依赖铺铜，只报告几何岛数与铺铜数量，不参与单连通断言。
- **DRC**：`Clearance / Connection / Physical / Creepage / 差分对 / 拼板` 分组归为制板阻断项；`Netlist Error` 属于原理图与 PCB 同步问题，记为警告；未归类分组按阻断处理；分组之和必须等于 `drcTotal`。
- **工艺能力**（嘉立创 2 层板常规能力）：最小线宽 ≥ 0.127 mm（5 mil）、过孔钻孔 ≥ 0.30 mm、过孔外径 ≥ 0.50 mm、单边焊环 ≥ 0.10 mm。
- **DFM 提示**：GND 缝合孔与铺铜、丝印/彩印对象、空网络焊盘、单焊盘网络。
- **评分**：100 分起，每个 OPEN 网络 −15、每个阻断 DRC 分组 −10、每个工艺检查不通过 −10、每个未归类 DRC 错误分组 −20、每个 warning −3（info 不扣分）；有 error 即 `FAIL`，仅 warning 为 `PASS_WITH_WARNINGS`。
- **改板差异 `diff`**：分别审计两份 dump 后只比较确定性字段（不比较时间戳 / 文件路径）；新增 error/warning 问题判为回归（`REGRESSED`），解决 error/warning 判为改进（`IMPROVED`），两者都有为 `MIXED`，仅有 info 或中性差异为 `CHANGED`，完全一致为 `UNCHANGED`。元件值 / 型号优先取 `attrs` 中的 `Name`，另比较 `Device`、`Footprint` 与所在层。

### 多模型评审与共识

- 提示词要求模型只输出 JSON（`summary / risk_level / findings[] / next_actions[]`），且每条 `evidence` 必须引用证据包中的具体数字或检查项；禁止把"待回货/未验证"说成"已点亮"。
- 解析容错：优先整段 JSON，其次 ```json 围栏，再其次从文本中扫描配平的大括号片段；仍失败则保留 `raw_text` 并把该结果标记为 `parse_error`，不会让整个流程崩溃。若 `finish_reason=length`（推理模型思考过程耗尽 `max_tokens`），额外标记 `truncated` 并提示调大 `--max-tokens`。
- 默认 `--max-tokens 8192`（review / compare / Web 同）：DeepSeek v4、Kimi K3 等推理模型的思考 token 也计入该上限，4096 会被截断。
- 共识：按**类别**汇总各模型是否命中，`agree_count ≥ 2` 记为"一致关注"；`agreement_ratio = 一致类别数 / 全部类别数`；`next_actions` 按规范化文本去重合并并统计提出模型数；风险取各模型最高等级。
- 容错：某个模型 401/402/429/5xx/超时 只记入 `errors[]`，其余模型结果与共识照常输出；**全部模型失败时自动降级为离线规则评审**。

## Web 工作台

`python -m boardlens web` 后打开 `http://127.0.0.1:8765/`，共三个标签页：

1. **总览 & 本地审计**：评分/判定、显存统计卡片、SVG 版图、12 项检查、问题清单；
2. **AI 评审 & 多模型共识**：勾选一个或多个已配置 provider → 运行评审 / 离线规则评审 / 导出 HTML 报告；
3. **项目文档问答**：提问或点示例问题 → 带 `[编号]` 的回答 + 出处片段。

接口：`GET /api/board`、`GET /api/providers`、`POST /api/review`、`POST /api/ask`、`GET /api/report?provider=...`。服务只监听 `127.0.0.1`，不包含任何鉴权（请勿绑定到公网地址）；Key 仅存在于服务进程的环境变量中，任何接口都不会返回 Key。

## 测试

```powershell
# BoardLens 的 7 组离线测试（145 个用例，全部走本地 Mock / 本地回环，不联网、不耗额度）
python -m unittest tests.test_boardlens_audit tests.test_boardlens_knowledge tests.test_boardlens_providers `
                   tests.test_boardlens_consensus tests.test_boardlens_web tests.test_boardlens_cli `
                   tests.test_boardlens_diff
# 预期：Ran 145 tests ... OK（约 22 秒；Windows PowerShell 换行符用反引号；CI 在 Ubuntu 24.04 × Python 3.9–3.12 上已全绿）

# 原有 3 个硬件校验（连通性 / DRC / 线宽与过孔）
python tests/test_connectivity.py
python tests/test_drc.py
python tests/test_process.py

# 真实模型端到端验证（需自备 Key，会消耗额度；无 Key 时自动跳过并返回 0）
python tests/live_model_check.py --provider all --out docs/validation
```

| 测试文件 | 覆盖内容 |
|---|---|
| `tests/test_boardlens_audit.py` | 真实 dump10 回归（40/141/262/41/27、OPEN=0、97 分）+ 合成板：OPEN 检测、阻断 DRC、线宽/过孔违规、空焊盘、SVG、digest |
| `tests/test_boardlens_knowledge.py` | HTML 清洗、中英文分词、切块、BM25、GBK 回退、仓库真实文档召回（U2 反装 / MONO 间距 / 待回货…） |
| `tests/test_boardlens_providers.py` | 配置优先级、.env 解析、Key 不泄露、请求格式、每 provider 默认温度（`moonshot` 1.0）、`*_TEMPERATURE` 覆盖与非法值报错、智谱 `reasoning_content`、DeepSeek `content`、402/401 不重试、429/500 重试、超时、`/models`、失效代理免疫 |
| `tests/test_boardlens_consensus.py` | JSON 提取容错、规范化、离线评审、单模型、双模型 / 三模型共识（智谱 + DeepSeek + Kimi 三种响应风格）、缺 Key 跳过、单模型坏回复 / 402、`finish_reason=length` 截断提示、默认 `max_tokens=8192`、全部失败降级、文档问答 |
| `tests/test_boardlens_web.py` | 真实启动 http.server：页面、`/api/board` 缓存、`/api/providers`、离线/在线评审、max_tokens 钳制、问答、报告导出、并发 |
| `tests/test_boardlens_cli.py` | 子进程端到端：version/help、audit 退出码（含非法 dump → 2）、providers、review/compare 单/多模型、部分失败/全部失败退出码、`BOARDLENS_OFFLINE`（review 与 ask）、ask、selftest |
| `tests/test_boardlens_diff.py` | 改板差异：同版 `UNCHANGED`、删线新增 OPEN → `REGRESSED`（评分 −15）、修复 OPEN → `IMPROVED`、有增有减 → `MIXED`、元件新增/删除/改值（`attrs Name`/Device/Footprint）、DRC 阻断项与 Netlist Error 变化、工艺变细、仅 info 变化不算回归、Markdown 报告、CLI 退出码 0/1/2 |

`tests/mock_llm_server.py` 是一个监听 `127.0.0.1` 随机端口的 OpenAI 兼容假服务（支持脚本化响应队列、错误码、慢响应），BoardLens 的在线路径全部靠它离线验证。

## 真实模型验证情况（诚实记录）

- **智谱 `glm-4.7-flash`**：✅ 已验证（2026-12-31）。`/models` 返回 13 个模型；真实评审通过（`finish_reason=stop`，`reasoning_tokens=2799`，总 tokens 5482，耗时约 85 秒），JSON 解析成功并给出 4 条发现、5 条下一步；文档问答能带出处回答。详见 `docs/validation/summary.md`。
- **DeepSeek `deepseek-v4-pro`**：✅ 已验证（2027-01-01）。2026-12-31 首次真实验证时 `GET /models` 成功（2 个模型：`deepseek-flash`、`deepseek-v4-pro`），但 `POST /chat/completions` 返回 `402 Insufficient Balance`（记录保留在 git 历史）；恢复后复跑通过：`finish_reason=stop`，6 条发现，风险 `medium`，问答 online。详见 `docs/validation/deepseek/summary.md`。
- **月之暗面 Kimi `kimi-k3.1-pro`**：✅ 已验证（2027-01-01）。`/models` 返回 3 个模型（`kimi-k3`、`kimi-k3.1-pro`、`kimi-k3.2-flash`）；真实评审通过：`temperature=1`、`finish_reason=stop`、6 条发现、风险 `medium`、耗时约 65.6 秒；问答 online。详见 `docs/validation/moonshot/summary.md`。
- **三模型真实共识**：✅ 2027-01-01 `python -m boardlens compare --provider all` 一次跑通：3 个模型全部解析成功、`errors=[]`、类别一致率 **100%**（`consistency / dfm / process` 三家全中）、最高风险 `medium`。产物见 `docs/validation/consensus/`（HTML / Markdown / JSON）。
- **OpenAI 官方端点**：未取得真实调用（验证机直连 `api.openai.com` 超时、本机代理未监听）；协议兼容由 `custom` provider 的 Mock 用例覆盖。
- 完整索引与调参记录见 `docs/validation/README.md`。

## 目录

```
boardlens/
├── __init__.py / __main__.py / cli.py / report.py
├── core/   audit.py  diff.py  geometry.py  render.py  knowledge.py
├── llm/    config.py  client.py  prompts.py  review.py
├── web/    server.py  static/index.html
└── README.md
pyproject.toml          可编辑安装配置（零依赖）
.env.example            模型配置样例（真实 .env 不入库）
.github/workflows/tests.yml  GitHub Actions CI：Ubuntu 24.04 × Python 3.9–3.12 跑 selftest + 全部离线测试 + 3 个硬件脚本（已启用，run 52967714872 / 52969034148 全绿）
ci/                         工作流副本与启用过程记录（令牌 scope、ubuntu-24.04、Python 3.9 兼容修复）
docs/examples/          真实产物示例（离线 HTML / Markdown 报告、SVG 版图、diff 模拟）
docs/validation/        真实模型验证记录（脚本生成）
tests/test_boardlens_*.py + tests/mock_llm_server.py + tests/live_model_check.py
```

## 限制与免责

- 本地审计是**辅助复查**：线宽/过孔/焊环按常规 2 层板能力做静态判定，不替代嘉立创 EDA 官方 DRC/DFM 与嘉立创下单审核；GND 回流、铺铜孤岛、射频阻抗、热与装配问题仍需人工确认。
- SVG 版图只用于直观展示，不渲染铺铜、丝印文字与彩印图片，**不作为制造依据**。
- `diff` 只比较 dump 中可量化的审计事实（规模统计、连通性、DRC、工艺指标、元件信息、问题清单），不做布局美观、时序、EMC/信号完整性仿真，也不比较走线坐标的细微移动。
- 模型输出仅作参考，可能出错或遗漏；请以本地审计、数据手册和实物实测为准。BoardLens 不会修改任何 EDA 工程文件，也不会自动投板。
- 默认不使用系统代理（避免本机失效代理干扰），如你的网络必须走代理才能访问模型端点，请自行确认网络环境（或使用 `custom` 指向本地网关）。
- `glm-4.7-flash`、`deepseek-v4-pro`、`kimi-k3.1-pro` 等推理模型的思考过程也消耗 `max_tokens`；默认已提高到 8192，若仍被截断（结果带 `truncated`）请继续增大 `--max-tokens`。
- `moonshot` 的 Kimi K3 系列只接受 `temperature=1`，已内置为默认值；若换用允许其他温度的模型，可用 `MOONSHOT_TEMPERATURE` 覆盖。
- 未取得 OpenAI 官方端点的真实调用（本机网络不可达），不宣称已验证；见上节。

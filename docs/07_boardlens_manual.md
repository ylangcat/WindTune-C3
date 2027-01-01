# 07 · BoardLens（板鉴）使用手册

> 面向 **嘉立创 EDA 专业版** 的本地确定性审计 + 多模型 AI PCB 评审工作台。  
> 代码在 `boardlens/`，完整说明见 [boardlens/README.md](../boardlens/README.md)。本文是面向「照着敲一遍」的快速手册。

## 1. 环境要求

- Python ≥ 3.9（纯标准库，**不需要** `pip install` 任何第三方包）
- 可离线使用；接大模型时需能访问 `https://open.bigmodel.cn` 或 `https://api.deepseek.com`（或你自建的 OpenAI 兼容端点）
- 不依赖嘉立创 EDA 客户端：直接读取导出的 PCB dump JSON（本仓库为 `data/dump10.json`）

## 2. 四条命令跑通全链路

```powershell
# 在仓库根目录执行
python -m boardlens selftest
python -m boardlens audit --svg board.svg --json evidence.json
python -m boardlens diff data/dump10.json 新版dump.json --md diff.md   # 改板前后对比（可选）
python -m boardlens review --provider offline --html report.html --md report.md
```

预期结果：

- `selftest`：11 项全部 `[PASS]`，退出码 0。会校验 dump 解析（119374 字节）、审计判定 `PASS_WITH_WARNINGS` / 97 分、40 元件 / 141 焊盘 / 262 走线 / 41 过孔 / 27 网络、OPEN = 0、SVG 版图、离线评审、改板差异对比（自比 `UNCHANGED`；删一条走线 → `REGRESSED`）、Mock 多模型共识、知识库检索、HTML 报告与本地 Web 服务。
- `audit`：打印同样口径的审计摘要，并写出 `evidence.json`（完整证据包）与 `board.svg`（自包含板图）。
- `diff OLD NEW`：不联网，分别审计两份 dump 后对比，给出 `REGRESSED / IMPROVED / MIXED / CHANGED / UNCHANGED` 结论与 `--md` 报告；出现新增 error/warning 问题（回归）时退出码 1。
- `review --provider offline`：不联网，基于本地规则给出 `risk_level=medium`、3 条发现（`drc.netlist` 警告、`dfm.single_pad_nets` 与 `dfm.empty_pads` 提示），并导出 `report.html` / `report.md`。仓库 `docs/examples/` 下有对 `data/dump10.json` 真实生成的 [`offline_report.html`](examples/offline_report.html)、[`offline_report.md`](examples/offline_report.md)、[`dump10_board.svg`](examples/dump10_board.svg)，以及删一条 MONO 走线的模拟 diff [`diff_demo.md`](examples/diff_demo.md)。

> 离线评审给 medium 而不是 low 是保守策略：DRC 仍有 1 条 Netlist Error，模型与硬件均未闭环前不宣称低风险。

## 3. 接入大模型

### 3.1 配置 Key（二选一）

```powershell
# 方式 A：环境变量（推荐）
$env:ZHIPU_API_KEY    = "你的智谱 Key"
$env:DEEPSEEK_API_KEY = "你的 DeepSeek Key"
$env:MOONSHOT_API_KEY = "你的月之暗面 Kimi Key"
```

方式 B：把仓库根目录 `.env.example` 复制为 `.env` 并填写（`.env` 已被 `.gitignore` 忽略，不会入库）。每个 provider 有默认采样温度（`zhipu / deepseek / custom` 为 0.2，`moonshot` 为 1.0），可用 `ZHIPU_TEMPERATURE / DEEPSEEK_TEMPERATURE / BOARDLENS_TEMPERATURE / MOONSHOT_TEMPERATURE` 覆盖。

查看当前配置状态（只显示来源，不显示 Key）：

```powershell
python -m boardlens providers
```

### 3.2 单个模型评审

```powershell
python -m boardlens review --provider zhipu    --html report_zhipu.html    --json review_zhipu.json
python -m boardlens review --provider deepseek --html report_deepseek.html --json review_deepseek.json
python -m boardlens review --provider moonshot --html report_moonshot.html --json review_moonshot.json
```

- `--provider` 默认 `auto`：按 `zhipu → deepseek → moonshot → custom` 顺序选第一个已配置 Key 的模型；都没配则自动降级为离线规则评审并提示原因。
- 推理模型（`glm-4.7-flash`、`deepseek-v4-pro`、`kimi-k3.1-pro`）会先输出很长的思考内容，也计入 `max_tokens`；默认 `--max-tokens 8192`。若仍被截断，结果会带 `truncated=true` 并提示继续调大 `--max-tokens`。
- 月之暗面 Kimi 的 K3 系列只接受 `temperature=1`，`moonshot` 内置默认即 1.0，无需手动设置；其他 provider 默认 0.2。
- `--no-context` 不附带 README / 报告摘录，只给模型审计证据包；默认附带，方便模型把 `Netlist Error` 与「原理图未同步 Si4734」关联起来。

### 3.3 多模型共识对比

```powershell
python -m boardlens compare --provider all --html report.html --json compare.json
```

`compare` 等价于 `review --provider all`：对**所有已配置 Key** 的模型并行评审，输出：

- 每个模型的独立结果（含 `parse_error`、`errors`、耗时、tokens）；
- `consensus`：参与模型列表、按类别的命中情况（`agree_count ≥ 2` 记为一致关注）、`agreement_ratio`、合并去重后的 `next_actions`、最高风险等级；
- 某个模型 401/402/429/5xx/超时只会出现在 `errors[]`，不影响其他模型；全部失败则回退为离线结果（退出码 3）。

### 3.4 文档问答

```powershell
python -m boardlens ask "为什么 U2 要反装？"
python -m boardlens ask "现在项目还有哪些没做？" --offline
```

- 检索范围：`README.md`、`boardlens/README.md`、`hardware/NETLIST.txt`、`docs/*.md|txt|html`；BM25 风格中英文混合打分，返回带 `[编号]` 出处与原文片段。
- 在线模式让模型**只依据**检索片段回答并标注 `[编号]`；没有 Key 或调用失败时自动降级为纯检索摘要（退出码 3）。

## 4. 本地 Web 工作台

```powershell
python -m boardlens web --open
```

- 默认监听 `http://127.0.0.1:8765/`（`--host` / `--port` 可改，但**请勿绑定到公网**，服务无鉴权）。
- 三个标签页：**总览 & 本地审计**（评分、统计卡片、SVG 版图、12 项检查、问题清单）、**AI 评审 & 多模型共识**（勾选 provider → 运行 / 离线评审 / 导出 HTML）、**项目文档问答**。
- 接口：`GET /api/health`、`GET /api/board`、`GET /api/providers`、`GET /api/report?provider=...`、`POST /api/review`、`POST /api/ask`；任何接口都不返回 Key。

## 5. 退出码约定

| 退出码 | 含义 |
|---|---|
| 0 | 成功（audit 为 PASS 或 PASS_WITH_WARNINGS；diff 无新增 error/warning；review 至少有一个模型成功或显式 offline） |
| 1 | `audit` 存在阻断项（FAIL）；`diff` 出现回归（新增 error/warning 问题）；或 `selftest` 有失败项 |
| 2 | 配置 / 用法错误（如 dump 文件不存在或无法解析、`--provider` 未配置 Key、`--model` 与多个 provider 混用） |
| 3 | 请求的在线模型**全部失败**（结果已降级为离线规则评审 / 纯检索） |

## 6. 真实模型验证记录

`tests/live_model_check.py` 会对每个已配置 provider 依次执行 `/models` → 真实 PCB 评审 → 文档问答，并把**不含 Key** 的结果写到 `docs/validation/`：

```powershell
python tests/live_model_check.py --provider all --out docs/validation
```

| 提供方 | 模型 | 状态 | 记录 |
|---|---|---|---|
| 智谱 BigModel | `glm-4.7-flash` | ✅ 真实评审通过（4 条发现，风险 low，总 tokens 5482，约 85 s；2026-12-31） | `docs/validation/summary.md` |
| DeepSeek | `deepseek-v4-pro` | ✅ 真实评审通过（6 条发现，风险 medium，总 tokens 7463，约 58.6 s；2027-01-01；此前 402 记录保留在 git 历史） | `docs/validation/deepseek/summary.md` |
| 月之暗面 Kimi | `kimi-k3.1-pro` | ✅ 真实评审通过（6 条发现，风险 medium，总 tokens 5744，约 65.6 s；`temperature=1`；2027-01-01） | `docs/validation/moonshot/summary.md` |
| 三家同场（真实共识） | 智谱 + DeepSeek + Kimi | ✅ `compare --provider all`：3 个模型全解析成功、`errors=[]`、类别一致率 100%、最高风险 medium（2027-01-01） | `docs/validation/consensus/`、`docs/validation/README.md` |

> OpenAI 官方端点未取得真实调用（验证机直连超时、本机代理未监听），协议兼容由 `custom` provider 的 Mock 用例覆盖。

## 7. 常见问题

- **报 `HTTP 402：账户余额不足`**：模型账户没有余额或资源包，充值后重试；DeepSeek 曾出现过一次（2027-01-01 恢复后已通过）。
- **Kimi 返回 `HTTP 400 invalid temperature: only 1 is allowed for this model`**：K3 系列只接受 `temperature=1`；使用内置 `moonshot` 不会遇到（默认已是 1），若用 `custom` 指向 Kimi 请设 `BOARDLENS_TEMPERATURE=1`。
- **评审结果 `parse_error` 且 `truncated=true`（`finish_reason=length`）**：推理模型的思考过程耗尽了 `max_tokens`，调大 `--max-tokens`（如 16384）后重试。
- **报 `HTTP 401`**：Key 错误或已失效，检查 `providers` 输出里的来源（env / dotenv / default）。
- **评审结果是 `offline`**：没有检测到任何 Key，或 `BOARDLENS_OFFLINE=1` 被设置，或所有在线模型都失败了（看 `errors[]`）。
- **评审 `parse_error`**：模型没按 JSON 回复或被 `max_tokens` 截断；先调大 `--max-tokens 8192`，再考虑换模型。
- **电脑开着失效的系统代理**：BoardLens 客户端显式直连（忽略 `HTTP_PROXY` / `HTTPS_PROXY`），一般无需处理；若你的网络必须走代理，请用 `custom` 指向本地网关。
- **离线/断网也能用吗**：能。`audit`、`diff`、`selftest`、`review --provider offline`、`ask --offline` 全程零网络请求。
- **改板后 `diff` 报 `REGRESSED` 但分数没怎么降**：看 `issues.added` / `regressions`，任何新增 error/warning（包括工艺检查不通过）都会判回归，与扣分多少无关。

## 8. 自动化测试与 CI

- 本地：`python -m unittest discover -s tests -p "test_boardlens_*.py"`，7 组共 145 个用例，全部走本地 Mock / 本地回环，不联网、不耗额度（约 22 秒）。
- CI：[`.github/workflows/tests.yml`](../.github/workflows/tests.yml) 已启用，在 Ubuntu 24.04 × Python 3.9 / 3.10 / 3.11 / 3.12 上跑 `selftest`、全部离线测试与 3 个硬件脚本（T1–T3）。2026-12-31 run [`52967714872`](https://github.com/ylangcat/WindTune-C3/actions/runs/52967714872) 与 [`52969034148`](https://github.com/ylangcat/WindTune-C3/actions/runs/52969034148) 四个版本全部成功；期间 CI 抓出并修复了 Python 3.9 下 `Path.write_text(newline=...)` 不兼容的问题，过程见 [`ci/README.md`](../ci/README.md)。
- 回货后的验收、拍摄与提交流程见 [`docs/08_post_arrival_acceptance.md`](08_post_arrival_acceptance.md)。

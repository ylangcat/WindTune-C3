# 真实模型验证记录（索引）

本目录保存 BoardLens 对 `data/dump10.json`（WindTune C3，2026-12-27 终版快照）调用**真实大模型**的记录。所有记录由脚本自动生成，**API Key 只从环境变量读取，不写入任何文件**；可以复查每条记录里的模型名、时间、token 用量与原始结论。

> 口径：`tests/live_model_check.py` 打的是真实公网端点；`tests/test_boardlens_*.py` 走本地 `127.0.0.1` Mock，两者互不替代。下表的"通过"仅表示**该次调用**模型返回了可解析的结构化评审且文档问答正常，不代表模型结论一定正确。

## 1. 单模型端到端验证（`tests/live_model_check.py`）

| 时间（+08:00） | Provider | 模型 | `/models` | 评审 | 风险等级 / 发现数 | 评审耗时 / tokens | 文档问答 | 记录 |
|---|---|---|---|---|---|---|---|---|
| 2026-12-31 18:37 | `zhipu` | `glm-4.7-flash` | 13 个模型（默认模型名不在列表，但可调用） | ✅ PASS | low / 4 | 85.5 s / 5482 | online | [`summary.md`](summary.md)、[`zhipu_glm-4.7-flash.json`](zhipu_glm-4.7-flash.json) |
| 2027-01-01 21:38 | `deepseek` | `deepseek-v4-pro` | 2 个模型（`deepseek-flash`、`deepseek-v4-pro`） | ✅ PASS | medium / 6 | 58.6 s / 7463 | online | [`deepseek/summary.md`](deepseek/summary.md)、[`deepseek/deepseek_deepseek-v4-pro.json`](deepseek/deepseek_deepseek-v4-pro.json) |
| 2027-01-01 21:43 | `moonshot` | `kimi-k3.1-pro` | 3 个模型（`kimi-k3`、`kimi-k3.1-pro`、`kimi-k3.2-flash`） | ✅ PASS | medium / 6 | 65.6 s / 5744 | online | [`moonshot/summary.md`](moonshot/summary.md)、[`moonshot/moonshot_kimi-k3.1-pro.json`](moonshot/moonshot_kimi-k3.1-pro.json) |

三次调用的命令（Key 通过环境变量传入，不落盘、不进 shell 历史）：

```powershell
python tests/live_model_check.py --provider zhipu    --out docs/validation
python tests/live_model_check.py --provider deepseek --out docs/validation/deepseek
python tests/live_model_check.py --provider moonshot --out docs/validation/moonshot
```

背景：2026-12-31 首次验证 DeepSeek 时账户余额不足（`HTTP 402 Insufficient Balance`），记录保留在 `deepseek/` 的 git 历史里；2027-01-01 充值/更新 Key 后复跑通过。

## 2. 三模型真实共识（`python -m boardlens compare`，默认 `--provider all`）

**2027-01-01 21:49（+08:00）** 对 `data/dump10.json` 的一次真实三方评审：

| Provider | 模型 | 解析 | 风险等级 | 发现数 | 耗时 | total tokens |
|---|---|---|---|---|---|---|
| `zhipu` | `glm-4.7-flash` | ✅ | low | 4 | 36.0 s | 5598 |
| `deepseek` | `deepseek-v4-pro` | ✅ | medium | 6 | 47.0 s | 6219 |
| `moonshot` | `kimi-k3.1-pro` | ✅ | medium | 5 | 47.4 s | 6118 |

共识结果（BoardLens 自动计算）：

- 参与模型 **3 个**，`errors = []`，`any_parse_error = false`；
- **类别一致率 100%**：`consistency`（原理图 / 一致性）、`dfm`（DFM / 可制造性）、`process`（工艺能力）三个类别**三个模型全部命中**；`connectivity`（连通性）由 DeepSeek 与 Kimi 命中（GND 依赖铺铜连通的提醒）；
- 最高风险等级 `medium`（智谱给 `low`，DeepSeek 与 Kimi 给 `medium`：都指出硬件待回货、尚未实物验证，以及 0.2997 mm 最小过孔钻孔处于阈值边缘需与板厂确认）；
- 三家共同指向的首要问题是 **Netlist Error 1 条（原理图未同步 Si4734 模块）**；共同提到的还有 4 个单焊盘网络（SPK_L+/−、SPK_R+/−）、13 个空网络焊盘、GND 几何岛 27 个靠 2 块铺铜连通、硬件待回货。

产物：

- [`consensus/three_model_report.html`](consensus/three_model_report.html) —— 自包含 HTML 报告（内嵌 SVG 版图，离线可打开）
- [`consensus/three_model_report.md`](consensus/three_model_report.md) —— Markdown 摘要
- [`consensus/three_model_compare.json`](consensus/three_model_compare.json) —— 完整 JSON（证据包 + 三家原始评审 + 共识结构）

```powershell
# 复跑（需要至少两个 provider 的 Key 已配置）
python -m boardlens compare --html three_model_report.html --md three_model_report.md --json three_model_compare.json
```

## 3. 调参记录（真实遇到的坑，已写进代码与测试）

1. **Kimi K3 只接受 `temperature=1`**：`temperature=0.2` 会被服务端以 `HTTP 400 invalid temperature: only 1 is allowed for this model` 拒绝。BoardLens 因此为每个 provider 增加默认温度（`ProviderConfig.temperature`）：`moonshot` 内置 `1.0`，其余默认 `0.2`，可用 `MOONSHOT_TEMPERATURE` 等环境变量覆盖。
2. **`--max-tokens 4096` 会被推理过程吃光**：Kimi K3.1-pro 与 DeepSeek v4-pro 的思考 token 也计入 `max_tokens`。第一次三方 `compare` 时（默认 4096）两家都返回 `finish_reason=length`、正文被截断、JSON 解析失败（该次运行还叠加智谱 429，两个模型解析失败，没有作为共识证据保留）。随后把 `review` / `compare` / Web 的默认 `max_tokens` 提高到 **8192**，并在 `finish_reason=length` 时给出"被截断，请调大 `--max-tokens`"的明确提示；用默认参数复跑后三家全部 `finish_reason=stop`、解析成功。

## 4. 未包含 / 未验证

- **OpenAI 官方端点**：验证机直连 `api.openai.com` 超时（本机代理端口也未监听），未取得真实调用记录；协议层与 OpenAI 兼容端点一致，由 `custom` provider 的 Mock 测试覆盖。任何 OpenAI 兼容端点都可以通过 `BOARDLENS_BASE_URL / BOARDLENS_MODEL / BOARDLENS_API_KEY` 接入。
- **模型结论的正确性**：例如三家都提示的"0.2997 mm 钻孔"是本地检查项里的原始数字（阈值 0.300 mm），是否需要改板由工程判断，BoardLens 只负责把事实和模型意见并列呈现。
- 记录中出现的"硬件待回货 / 固件未开始"基于当时仓库文档状态；实物验证后的更新见 README 与 [`docs/08_post_arrival_acceptance.md`](../08_post_arrival_acceptance.md)。

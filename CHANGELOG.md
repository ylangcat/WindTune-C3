# 变更日志

本文件按**真实完成日期**记录仓库的版本变化；不预估、不回填日期。完整提交历史见 `git log`，真实时间线见 [README 第 12 节](README.md#12-真实开发时间线与提交批次)。

## v1.0.0 — 2026-12-31（2027-01-01 更新）

首个公开版本：参赛软件 **BoardLens（板鉴）v1.0.0** + 硬件验证案例 **WindTune C3** 设计资料。

### BoardLens（参赛软件，AI Agent 赛道 / Workflow）

- 本地确定性审计引擎：解析嘉立创 EDA 专业版 PCB dump，计算规模统计、连通性（OPEN 网络）、DRC 分组、工艺指标（线宽 / 过孔 / 焊环）、DFM 提示与问题清单（`boardlens/core/audit.py`）。
- 改板差异对比 `diff`：对比两份 dump 的审计事实，给出 `REGRESSED / IMPROVED / MIXED / CHANGED / UNCHANGED` 判断与 Markdown 报告；出现新增 error/warning 时退出码为 1（`boardlens/core/diff.py`、`python -m boardlens diff OLD NEW`）。
- 多模型 AI 评审：智谱 GLM（默认 `glm-4.7-flash`）、DeepSeek（默认 `deepseek-v4-pro`）、月之暗面 Kimi（默认 `kimi-k3.1-pro`，端点 `https://api.moonshot.cn/v1`）、任意 OpenAI 兼容端点（`custom`）；结构化 JSON 校验、容错解析与失败自动降级为离线规则评审。
- 每 provider 默认采样温度（`ProviderConfig.temperature`）：`zhipu / deepseek / custom` 默认 0.2，`moonshot` 默认 **1.0**（Kimi K3 系列只接受 `temperature=1`）；可用 `ZHIPU_TEMPERATURE / DEEPSEEK_TEMPERATURE / MOONSHOT_TEMPERATURE / BOARDLENS_TEMPERATURE` 覆盖，非法值报配置错误。
- 默认 `--max-tokens 8192`（`review` / `compare` / Web 均同）：DeepSeek v4 / Kimi K3 等推理模型的思考 token 也计入该上限，4096 会被截断；`finish_reason=length` 且解析失败时结果标记 `truncated` 并给出"调大 `--max-tokens`"提示。
- 多模型共识 `compare`：类别一致率、共识下一步、最高风险、失败隔离（多模型 Mock 覆盖三家组合）。
- 文档检索问答 `ask`：BM25 中英文检索，在线回答带 `[编号]` 出处，失败降级纯检索。
- 报告与工作台：自包含 HTML（内嵌 SVG 版图）、Markdown、JSON 报告；仅监听 `127.0.0.1` 的本地 Web 工作台。
- 命令行：`audit` / `review` / `compare` / `ask` / `diff` / `providers` / `web` / `selftest`；纯 Python 标准库，Python ≥ 3.9。
- 测试与 CI：**145 个离线测试**（7 组）+ 3 个硬件校验脚本；`selftest` 11/11 项；GitHub Actions 在 Ubuntu 24.04 × Python 3.9 / 3.10 / 3.11 / 3.12 四个版本全绿（CI 期间发现并修复 Python 3.9 文件写入兼容问题）。

### 真实模型验证（2026-12-31 ~ 2027-01-01）

- 智谱 `glm-4.7-flash`：2026-12-31 真实 `/models`、评审与问答均通过（`docs/validation/summary.md`）。
- DeepSeek `deepseek-v4-pro`：2026-12-31 首次验证时 `/chat/completions` 返回 HTTP 402 余额不足（记录保留在 git 历史）；**2027-01-01 复跑通过**——`finish_reason=stop`，6 条发现，风险 `medium`，在线问答正常（`docs/validation/deepseek/summary.md`）。
- 月之暗面 Kimi `kimi-k3.1-pro`：**2027-01-01 真实调用通过**——`temperature=1`，`finish_reason=stop`，评审约 65.6 s，在线问答正常（`docs/validation/moonshot/summary.md`）。
- 三模型真实共识：2027-01-01 `python -m boardlens compare --provider all` 一次跑通，3 个模型全部解析成功、`errors=[]`、类别一致率 **100%**（`consistency / dfm / process` 三家全中）、最高风险 `medium`（`docs/validation/consensus/`）。
- OpenAI 官方端点：验证机直连超时、本机代理未监听，未取得真实调用；协议兼容由 `custom` provider 的 Mock 用例覆盖。
- 验证索引与调参记录见 `docs/validation/README.md`。

### 文档与仓库

- 新增 `docs/09_faq.md`（评委常见疑问）、`LICENSE`（非标准许可：赛事评审 / 学习 / 非商业可用，商用需书面许可）、`CHANGELOG.md`、`docs/validation/README.md`。
- README 增加评审 5 分钟导览、三模型真实验证矩阵与限制说明。

### WindTune C3（硬件验证案例）

- 设计基线（2026-12-27 17:49 最终 dump）：ESP32-C3 四波段（FM / MW / SW / LW）网络收音机 + 立体声功放主板；100 × 70 mm 双层板；40 元件 / 141 焊盘 / 41 过孔 / 262 走线 / 27 网；非 GND 网络 26 个单连通 0 OPEN；DRC 仅 1 条 Netlist Error（原理图未同步 Si4734 模块，非制板缺陷）；已 0 元下单 5 片。
- 实物状态：**板未回货（预计 2027-01-02 发货）**；上电、点亮、四波段收台均为待回货，**固件未开始**。
- 素材与报告：6 份 HTML 报告、`hardware/NETLIST.txt`、`data/dump10.json`、板图截图、v1 视频（设计过程演示 + 屏幕实录素材，不作为最终提交视频）。

## 未发布（按实际发生回填）

- 2027-01-02：公开 2026-12-30 定稿的 3D 外壳资料（`enclosure/`：4 件水密 STL、`case_report.json`、8 张预览图、`print_and_assembly.md` 打印与装配说明）；外壳尚未下单打印、尚未装配。更正 README 第 10 节“零机械设计”的过期表述，`docs/08` 增加外壳打印 / 试装待办。
- 回货后：开箱 / 上电前测阻 / 模块装配 / I2C 扫描 / 收台 / 音质实测，固件开发，实物验收与实拍，v2 视频（BoardLens 实操 + 实物实拍），社媒发布、主赛事提交与 README 回填（清单见 `docs/08_post_arrival_acceptance.md`）。
- 可选：验证 OpenAI 官方端点或其他 OpenAI 兼容网关的真实调用并补记录；按需接入更多 provider。

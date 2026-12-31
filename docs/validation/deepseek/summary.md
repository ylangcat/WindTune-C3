# BoardLens 真实模型验证记录

- 工具版本：BoardLens v1.0.0
- 生成时间：2026-12-31 18:37:56 +0800
- 验证对象：`data/dump10.json`（WindTune C3，40 元件 / 141 焊盘 / 262 走线 / 41 过孔 / 27 网络；本地审计判定 PASS_WITH_WARNINGS，评分 97/100）
- 说明：以下为脚本 `tests/live_model_check.py` 自动生成的真实调用记录；API Key 仅从环境变量读取，不写入任何文件。

| Provider | 模型 | /models | 评审解析 | 风险等级 | 发现数 | 评审耗时 | tokens | 问答模式 | 结果 |
|---|---|---|---|---|---|---|---|---|---|
| deepseek | `deepseek-v4-pro` | 2 个模型 | 失败：HTTP 402：账户余额不足，请充值后重试（Insufficient Balance (request_id: f32 | — | — | — ms | — | error | FAIL |

## deepseek / `deepseek-v4-pro`

- 评审调用失败：HTTP 402：账户余额不足，请充值后重试（Insufficient Balance (request_id: f3208093-bf83-4840-990c-a08a1cc9a080)）

文档问答（error）：（离线检索模式：未调用模型，以下为最相关的文档片段） [1] README.md：… OLED 亮 → 旋钮调频 FM → 切 MW → 播放（喇叭出声）→ 编码器按键 → LED 变色；插 Type-C 看充电。 - 2:20–2:50 异常处理：明说 U2 模块需反装、SW1 关断烧录、SW1 额定 ≥ 2 A；若遇到问题也老实说“这是第一次做板，装 U2 时…”。 [2] README.md：- 2:20–2:50 异常处理：明说 U2 模块需反装、SW1 关断烧录、SW1 额定 ≥ 2 A；若遇到问题也老实说“这是第一次做板，装 U2 时…”。 - 2:50–3:30 完成度 & 限制：✅ 打样 / PCB / 彩印 / 丝印；⏳ 待回货（预计 2027-01-02 发货）：固件、实物验收；LW / SW 靠外接天线、无本地 10 µF。 - 3:30–4:00 复现：GitHub 地址 + `pip install -r [3] README.md：…。三脚本均可传可选参数指定其他 dump 路径，如 `python tests/test_drc.py data/dump10


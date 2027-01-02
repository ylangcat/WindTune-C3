# 08 · 回货后的验收、拍摄与提交清单

> 状态：**待执行**（2026-12-31 拟定）。板子预计 **2027-01-02 发货**；本文所有条目在真正执行并留下记录前，不得在 README / 视频 / 提交材料中写成"已完成"。
> 记录规则：每完成一项，把实测数据、时间、原始照片 / 视频文件名补进本文对应表格，并同步更新 `README.md` 的验收表与真实时间线（按实际完成日期提交）。

## 1. 收货与外观检查

| 步骤 | 做法 | 通过标准 | 记录 |
|---|---|---|---|
| 1.1 拍开箱 | 拍快递面单（不露个人信息）、板子正反面、彩印封面 | 5 片板；彩印封面与 `media/images/board_final_2026-12-27.png` 一致 | ⏳ |
| 1.2 目视检查 | 看焊盘、丝印、过孔、板边 | 无明显划伤、连锡、漏印；丝印 `Si4734` / `FM · MW · SW · LW` 正确 | ⏳ |
| 1.3 对照网表 | 用放大镜 / 万用表蜂鸣档抽查关键网络（`GND`、`+5V`、`VSYS`、`+3V3`、`SW1` 通路） | 与 `hardware/NETLIST.txt` 一致 | ⏳ |
| 1.4 外壳打印与试装 | 按 `enclosure/print_and_assembly.md` 下单打印 4 件 STL 并清理支撑；复核 ESP32 屏蔽罩顶高（≈ 6.4–6.6 mm）与 EC12 轴长（≈ 21.5 mm）；干装前框 / 后壳 / 支架 / 旋钮 | 四件装配到位，螺丝、榫头、旋钮、喇叭、电池仓均就位；尺寸对不上如实记录 | ⏳ |

## 2. 上电前检查（不焊模块）

| 编号 | 步骤 | 通过标准 | 记录 |
|---|---|---|---|
| T5 | 关断 SW1；万用表测 `+5V`、`+3V3`、`VSYS` 对 `GND` 电阻（红表笔接地或按二极管档读压降） | 对地电阻 > 1 kΩ，无短路 | ⏳ |
| P1 | 焊 U5（TP4056）、U6（SX1308）、D1、SW1、C22、C25、C6、C7 等电源件；**U6 上板前先空载调到 5.00 V** | U6 输出 5.00 V ± 0.1 V；插 Type-C 时 U5 充电指示正常 | ⏳ |
| P2 | 电池接入 J1（注意极性），测 `VSYS`、`+5V`、`+3V3`（模块未插时 +3V3 无输出属正常） | `VSYS` ≈ 电池电压；`+5V` ≈ 5.0 V；`BAT_NEG` 与 `GND` 不导通 | ⏳ |
| P3 | 焊 U1（ESP32-C3 SuperMini），USB 只给 U1 供电时 **SW1 必须关断** | 3.3 V 正常，可烧录 | ⏳ |

## 3. 模块上电与固件验收

装配顺序：**先 U2（Si4734，180° 反装）→ 再 U3（PAM8403）→ 最后 OLED / WS2812**。每插一个模块前先断电。

| 编号 | 步骤 | 通过标准 | 记录 |
|---|---|---|---|
| T4 | U1 烧录 I2C 扫描程序，扫描总线 | 看到 `0x11`（Si4734）与 `0x3C`（OLED） | ⏳ |
| F1 | 固件点亮 OLED，显示频率 / 波段 / RSSI | 画面清晰、无花屏；拨编码器频率变化 | ⏳ |
| F2 | FM 波段接天线收台，旋转编码器调谐，轻触键切换波段（FM → MW → SW → LW） | 至少 FM 可收到电台并出声；MW / SW / LW 视天线条件如实记录 | ⏳ |
| F3 | 按编码器按键切换音量 / 功能，WS2812 随状态变色 | LED 颜色变化符合固件设计 | ⏳ |
| F4 | 插 Type-C 看充电指示；拔掉后电池供电正常 | 充电灯亮；断开 USB 仍可工作 | ⏳ |
| T6 | 放 1 kHz 音源（或收音）测 J2 喇叭两端 | 出声、无明显破音；如条件允许记录 THD / 功率 | ⏳ |
| F5 | 装 U2 时如遇问题（方向、虚焊、模块差异）如实记录现象与排查过程 | 视频中作为"异常处理"真实呈现 | ⏳ |

> 安全提醒：`SW1` 额定 ≥ 2 A；烧录时关断 `SW1`；PAM8403 为 BTL 输出，喇叭四线不得碰 `GND`；`BAT_NEG` 与 `GND` 严禁短接；`U2` 为 180° 反装。

## 4. 真实模型验证补齐（不依赖回货，已于 2027-01-01 完成）

| 编号 | 命令 | 通过标准 | 记录 |
|---|---|---|---|
| L1 | `python tests/live_model_check.py --provider deepseek --out docs/validation/deepseek` | 评审 JSON 解析成功、问答 `online` | ✅ 2027-01-01（`risk=medium`、6 findings、`finish_reason=stop`） |
| L1b | `python tests/live_model_check.py --provider moonshot --out docs/validation/moonshot` | 同上（`temperature=1`） | ✅ 2027-01-01（`risk=medium`、6 findings、`finish_reason=stop`） |
| L2 | `python -m boardlens compare --provider all --html three_model_report.html --md three_model_report.md --json three_model_compare.json` | `consensus.models == 3`、无 `errors`、无 `parse_error` | ✅ 2027-01-01（类别一致率 100%、最高风险 medium），产物在 `docs/validation/consensus/` |
| L3 | `python -m boardlens selftest` 与全部离线测试 | 全部通过（防止文案 / 数据漂移） | 实拍前再跑一遍（当前 11/11 + 145 用例 OK） |

## 5. 演示视频 v2 拍摄清单

要求回顾：评审期可正常观看；说明目标用户 / 使用场景 / 问题；展示**真实操作过程**、可核验结果、条件变化或异常处理；对照立项目标说明完成情况、限制、复现方法；README 与视频标题 / 简介都带 `#嘉立创EDA AI生态热身赛`。

| 镜头 | 内容 | 素材来源 | 备注 |
|---|---|---|---|
| S1 | 片头：目标用户（嘉立创 EDA 用户）与问题（大模型评板容易编造数字） | 屏幕录制 + 字幕 | 20–30 s |
| S2 | 终端：`python -m boardlens selftest`（11/11）→ `audit --svg --json`（证据包 / 板图）→ `review --provider offline --html report.html` | 真实屏幕录制 | 不加速 / 可快进但保留完整命令；现场打开报告 |
| S3 | 终端：`compare --provider all` 真实三模型评审（智谱 + DeepSeek + Kimi；展示耗时 / tokens / JSON 解析 / 三方共识表，类别一致率 100%），或分别 `review --provider zhipu / deepseek / moonshot` | 真实屏幕录制 | 若超时可快进并标明实际耗时；真实结果已存档于 `docs/validation/consensus/` |
| S4 | 异常处理（可选其一）：① 不配置 Key 或 `BOARDLENS_OFFLINE=1` 时 `review` 自动降级离线并说明原因；② `review --max-tokens 1024` 复现 `finish_reason=length` 截断 → 明确提示调大 `--max-tokens`；③ 错误 Key 复现 401 友好中文报错 + 自动降级（退出码 3） | 真实屏幕录制 | 不剪掉错误提示；`docs/validation/README.md` 第 3 节记录了真实遇到的 429 与截断案例 |
| S5 | 改板差异：`diff old.json new.json` 展示 `REGRESSED` + 新增 OPEN（可用合成副本演示，字幕注明"模拟改板"） | 真实屏幕录制 | 对应 `docs/examples/diff_demo.md` |
| S6 | 问答与 Web：`ask "为什么 U2 要反装？"` 看 `[编号]` 出处；`web --open` 三标签页 | 真实屏幕录制 | 浏览器 127.0.0.1 |
| S7 | 实物：开箱 → 上电前测阻 → OLED 亮 → 调频 FM 收台 → 切 MW → 喇叭出声 → LED 变色 → 插 Type-C 充电；如外壳已到，补拍装壳过程与成品 | 手机 / 相机实拍 | **待回货**（外壳亦待打印）；如遇问题如实记录 |
| S8 | 完成度 / 限制 / 复现：对照 README 验收表逐项打勾 / 说明未完成项；给出 GitHub 地址与命令 | 屏幕 + 字幕 | 片尾与简介带话题 |

剪辑完成后检查：总时长 ≥ 60 秒（预计 5–6 分钟）；不含任何 Key / 本机个人信息；画面中的数字与 `README.md` 一致；发布文案含话题。

## 6. 发布与提交检查表

- [ ] 视频发布到选定平台（B 站 / 抖音 / 视频号等），标题、简介、话题完整带 `#嘉立创EDA AI生态热身赛`，简介含仓库链接。
- [ ] 社媒活动（参与奖）在活动期内（**2026-12-11 ~ 2027-01-15**）发布并提交链接与账号信息；视频包含真实操作过程与最终效果（实物实拍）。
- [ ] 主赛事报名与作品提交（**2026-12-03 ~ 2027-02-12**）在截止前完成；赛道固定为 **AI Agent 赛道（Workflow）**，只报一个。
- [ ] `README.md` 顶部状态速览、第 7 节验收表、第 11 节视频状态、第 12 节时间线按实际情况回填（平台 / 链接 / 实测结果），不提前写"已完成"。
- [ ] 推送后确认远端 `main` 与本地一致，GitHub Actions 最后一次运行是绿色（CI 已启用：`.github/workflows/tests.yml`，Ubuntu 24.04 × Python 3.9–3.12）。
- [ ] 再次扫描仓库无 Key、无本机绝对路径、无邮箱。

## 7. 回填记录模板

| 日期 | 项目 | 实测 / 结果 | 证据文件 | 已同步 README |
|---|---|---|---|---|
| — | — | — | — | — |

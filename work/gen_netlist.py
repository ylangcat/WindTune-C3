# -*- coding: utf-8 -*-
# 由 work/netlist_final.json 生成根目录 NETLIST.txt（2026-12-15 版）
import json, re

D = json.load(open('work/netlist_final.json', encoding='utf-8'))
def nat(s): return [int(t) if t.isdigit() else t for t in re.split(r'(\d+)', s)]
D['order'] = [[d, n, sorted(parts, key=lambda x: (nat(x.split('→')[0]), nat(x)))] for d, n, parts in D['order']]
D['nets'] = {k: sorted(v, key=nat) for k, v in D['nets'].items()}

out = []; A = out.append
A('FM-RADIO-C3 主板 · 装配网表（按位号 / 按网络 双视角）')
A('=' * 64)
A('工程：嘉立创EDA专业版 · ESP32-C3 FM收音机与功放主板')
A('projectId: 23074723ea554aabb43ab1604ec1d120   PCB: 5a0ce3175f7b723a')
A('导出时间：2026-12-16 13:25（PCB 实时焊盘网络 + 原理图网表双向比对后导出）')
A('')
A('口径：42 个位号 = 40 个 PCB 元件对象 + U3、J2（仅裸焊盘，无元件对象，历史遗留）')
A('      焊盘 147 = 元件焊盘 134 + 裸焊盘 13（U3 9 + J2 4）；已分网 132，悬空/NC 15')
A('      网络 27 个；过孔 51（GND 29）；铺铜 2 块：顶层 GND + 底层 GND')
A('      丝印：功能标注 33 条 + 产品名 1 条（WindTune C3）= 34 条（顶层 29 / 底层 5）+ 40 个位号')
A('      PCB DRC = 1 条，仅 Netlist Error（U3、J2 无元件对象；原理图已补画 C26 符号并与 PCB 对齐 Unique ID；27 网 / 131 脚逐脚一致，0 差异）')
A('')
A('⚠ 装配前必读')
A('  1) BAT_NEG 不是 GND！BAT_NEG = J1.2 + U5.3（TP4056 的 B-）；U5.4（OUT-）才接 GND。')
A('     两者严禁短接（短接等于旁路 DW01 保护）。')
A('  2) U6（SX1308）3、4 脚顺序未实测：现按 3=GND、4=+5V 布；上板前先按文末方法量一次。')
A('  3) U1 的 I2C 已改为 GPIO7=SDA（U1.3）、GPIO10=SCL（U1.6）；固件必须用这两个脚，')
A('     GPIO8/GPIO9 已悬空（不再接 I2C，板载 WS2812 与 BOOT 键不再干扰总线）。')
A('')
A('一、按位号（装配照这个焊）')
A('-' * 64)
for d, n, parts in D['order']:
    extra = ''
    if d == 'U3': extra = '   ← 9 焊盘：编号 2 用两次(⊥GND 77.605 / 5V− 91.255)；3=L-IN 75.006，4=R-IN 80.274'
    if d == 'J2': extra = '   ← PCB 只做 4 个焊盘（5、6 脚无焊盘）'
    A('%-4s  %d脚  %s%s' % (d, n, '  |  '.join(parts), extra))
A('')
A('   U3 焊盘坐标 (x,y mm)：1(88.534,8.385) 2(91.255,8.385)=5V− 2(77.605,8.385)=⊥GND 3(75.006,8.385)=L-IN')
A('                          4(80.274,8.385)=R-IN 5(75.321,27.175) 6(77.940,27.175) 7(88.331,27.175) 8(90.940,27.175)')
A('')
A('二、按网络（查线照这个）')
A('-' * 64)
for n in sorted(D['nets'], key=lambda x: (x == 'GND', x)):
    v = D['nets'][n]
    A('[%s]  %d 点' % (n, len(v)))
    A('    ' + ', '.join(v))
A('[NC]  15 点（悬空，对应原理图 No-Connect）')
A('    ' + ', '.join(D['nc']))
A('')
A('三、ESP32-C3 SuperMini（U1）引脚 ↔ GPIO（固件按此写）')
A('-' * 64)
A('  U1脚   GPIO      网络          功能')
for pin, gpio, net, fn in [
    ('1', 'GPIO5', 'ENC_B', '编码器 B 相（R5 10k 上拉 + C19 100nF）'),
    ('2', 'GPIO6', 'ENC_SW', '编码器按键（R6 10k + C20 100nF）'),
    ('3', 'GPIO7', 'SDA', 'I2C SDA（R1 10k→3V3）★2026-12-15 改脚'),
    ('4', 'GPIO8', '—', '空（原 SDA，已断开）'),
    ('5', 'GPIO9', '—', '空（原 SCL，已断开；strapping/BOOT 脚）'),
    ('6', 'GPIO10', 'SCL', 'I2C SCL（R2 10k→3V3）★2026-12-15 改脚'),
    ('7', 'GPIO20', '—', '空'), ('8', 'GPIO21', '—', '空'),
    ('9', 'GPIO0', '—', '空'), ('10', 'GPIO1', 'VBAT_SENSE', '电池电压采样（R7 100k / R8 100k 分压 + C21 100nF）'),
    ('11', 'GPIO2', '—', '空（strapping 脚）'), ('12', 'GPIO3', 'RGB_DATA', 'WS2812 数据 → R3 330R → U7.2(1A)'),
    ('13', 'GPIO4', 'ENC_A', '编码器 A 相（R4 10k + C18 100nF）'),
    ('14', '3V3', '+3V3', '模块 LDO 输出，供 RDA5807 / OLED / 上拉'),
    ('15', 'GND', 'GND', ''), ('16', '5V', '+5V', '模块 5V 输入（板载 LDO 取电）')]:
    A('  %-2s     %-9s %-11s %s' % (pin, gpio, net, fn))
A('')
A('四、电源/音频链路（逻辑核对）')
A('-' * 64)
A('  USB-C(TP4056 模块本体) → U5 充电+保护 → VBAT(U5.2,J1.1) → D1 SS34(VBAT_PROT→D_SW)')
A('  → SW1 → VSYS(C6,C25,U6.1) → U6 SX1308 升压 → +5V → U1.16 / U3.1 / U7.14 / D2.1')
A('  U1 模块 LDO → +3V3 → U2.5 / U4.2 / R1,R2,R4,R5,R6 上拉')
A('  去耦：U4.2 旁 C26 100nF（+3V3，距脚 3.5mm、地过孔 0.8mm）；D2.1 旁 C24 100nF（+5V，距脚 1.5mm、地过孔 1.3mm）；C3 仍在 U1.14 旁 5.15mm')
A('  BAT_NEG：J1.2 ↔ U5.3（仅此两点，与 GND 隔离）')
A('  音频：U2.7 → C1 100nF → PAM_L → R9 10k ┐')
A('        U2.8 → C2 100nF → PAM_R → R10 10k ┴→ MONO → U3.3 / U3.4（单声道混音）')
A('        U3.6/5 → SPK_L+/L- → J2.1/2 ； U3.7/8 → SPK_R+/R- → J2.3/4（BTL，任何一根不得接地）')
A('')
A('五、⚠ 未决 / 上电前必测')
A('-' * 64)
A('  1) U6(SX1308) 3、4 脚：现按 1=VSYS 2=GND 3=GND 4=+5V 布。裸模块蜂鸣档量 pad2↔pad3：')
A('     响 → 板上接法对；不响 → pad3 是 VOUT+，须对调 pad3/pad4 网络。')
A('  2) D1(SS34) 保留原样：喇叭定为 7Ω，满音量电池侧约 1.4–1.9A，D1 约 0.55–0.8W、结温 <105°C；D1 兼作 J1 电池反接兜底，不短接。')
A('  3) EC12 A/B 相位、SW3 四脚内部短接对、OLED 座 XH-2.5 4P、TP4056 Type-C 口朝向：见 COLLAB_HANDOFF.md 第 5 节。')
A('  4) C1/C2=100nF 与 10k 混音构成约 110Hz 高通，低音偏薄；想改善可换 1µF（0402）。')
A('')
A('六、与 2026-12-13 版的差异（以本文件为准）')
A('-' * 64)
A('  · I2C：SDA U1.4→U1.3(GPIO7)，SCL U1.5→U1.6(GPIO10)；U1.4/U1.5 变 NC；U2.1/2、U4.3/4 不变。')
A('  · 原理图同步：补上 BAT_NEG 标签（原 J1.2/U5.3 误挂 GND）；C25.1 从 VSYS_BULK 并回 VSYS。')
A('  · U3 焊盘编号对齐原理图 8 脚符号：L-IN→3、⊥GND→2（与 5V− 同为 2）、R-IN=4。')
A('  · +5V 两段 0.43mm 加宽到 0.61/0.80mm；SPK 四路在 (x,36.0) 加引出过孔；新增顶层 GND 铺铜与 26 个 GND 缝合过孔（GND 过孔共 27）。')
A('  · 丝印全部清空重标：功能标注 33 条 + 位号 39 个，无重复。')
A('  · 2026-12-16 就近去耦：C24(100nF) 移到 D2.1 右侧 1.5mm（+5V 0.5mm 线，地端加过孔 (98.77,55.55)）；')
A('    新增 C26(100nF 0402) 在 U4.2 上方 (35.45,69.15)（+3V3 0.45mm 线、距脚 3.5mm，地过孔 (34.25,69.15)）；')
A('    C3 保持原位（U1.14 旁 5.15mm）；清掉 C24 旧址 4 段悬空残线；新增产品名丝印 WindTune C3；位号 40 个无重复。')
A('    原理图同步：补画 C26 符号（100nF，pin1→+3V3、pin2→GND，锚点 (1050,960)），Unique ID 对齐 UNIQUEC27；原理图↔PCB 27 网 / 131 脚逐脚 0 差异。')
open('NETLIST.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('NETLIST.txt written', len(out), 'lines')

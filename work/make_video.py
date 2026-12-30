# -*- coding: utf-8 -*-
"""82s 横屏参赛视频：审查 → 归因 → 修复 → 复验（1920x1080 @30fps）"""
import os, sys, math, subprocess, time
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1920, 1080, 30
TOTAL = 82.0

TXT = (230, 238, 248)
MUT = (147, 166, 192)
CY = (56, 189, 248)
GR = (52, 211, 153)
AM = (251, 191, 36)
RD = (248, 113, 113)
TILE = (19, 32, 58)
LINE = (46, 72, 112)
BG0 = (10, 17, 31)

def clamp(x, a=0.0, b=1.0):
    return a if x < a else (b if x > b else x)

def eo(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3

def eio(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)

def eback(t):
    t = clamp(t)
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2

def ramp(t, t0, d):
    return clamp((t - t0) / d)

@lru_cache(None)
def font(sz, bold=False, kind='cn'):
    if kind == 'mono':
        p = 'C:/Windows/Fonts/consolab.ttf' if bold else 'C:/Windows/Fonts/consola.ttf'
    elif kind == 'latin':
        p = 'C:/Windows/Fonts/segoeuib.ttf' if bold else 'C:/Windows/Fonts/segoeui.ttf'
    else:
        p = 'C:/Windows/Fonts/msyhbd.ttc' if bold else 'C:/Windows/Fonts/msyh.ttc'
    return ImageFont.truetype(p, max(1, int(sz)))

def T(d, xy, s, sz, fill, a=255, bold=False, anchor='la', kind='cn'):
    if a <= 2:
        return 0
    d.text(xy, s, font=font(sz, bold, kind), fill=fill + (int(a),), anchor=anchor)
    return d.textlength(s, font=font(sz, bold, kind))

def tw(s, sz, bold=False, kind='cn'):
    im = Image.new('L', (1, 1))
    return ImageDraw.Draw(im).textlength(s, font=font(sz, bold, kind))

def wrap(s, sz, maxw, bold=False, kind='cn'):
    f = font(sz, bold, kind)
    out, cur = [], ''
    for ch in s:
        if ch == '\n':
            out.append(cur); cur = ''; continue
        if f.getlength(cur + ch) > maxw and cur:
            out.append(cur); cur = ch
        else:
            cur += ch
    if cur:
        out.append(cur)
    return out

def para(d, x, y, s, sz, fill, a=255, maxw=700, lh=None, bold=False, kind='cn'):
    lh = lh or int(sz * 1.5)
    for ln in wrap(s, sz, maxw, bold, kind):
        T(d, (x, y), ln, sz, fill, a, bold, kind=kind)
        y += lh
    return y

def panel(d, box, fill=TILE, outline=LINE, r=24, a=235, w=2, oa=None):
    x1, y1, x2, y2 = box
    d.rounded_rectangle([x1, y1, x2, y2], radius=r, fill=fill + (int(a),),
                        outline=outline + (int(a if oa is None else oa),), width=w)

def pill(d, x, y, s, sz, fg, a=255, bg=None, pad=24, bold=True, anchor='l', filled=False, kind='cn'):
    """anchor: l=左上, m=顶部居中"""
    if a <= 2:
        return 0
    boldf = bold
    f = font(sz, boldf, kind)
    twd = d.textlength(s, font=f)
    h = sz + 26
    x1 = x if anchor == 'l' else x - (twd + 2 * pad) / 2
    box = [x1, y, x1 + twd + 2 * pad, y + h]
    if filled:
        d.rounded_rectangle(box, radius=h // 2, fill=fg + (int(a),))
        tc = (10, 17, 31)
    else:
        d.rounded_rectangle(box, radius=h // 2, fill=(bg or TILE) + (int(min(a, 235)),),
                            outline=fg + (int(a),), width=2)
        tc = fg
    d.text((x1 + pad, y + h / 2), s, font=f, fill=tc + (int(a),), anchor='lm')
    return twd + 2 * pad

def paste_rounded(img, im, x, y, radius):
    w, h = im.size
    if im.mode != 'RGBA':
        im = im.convert('RGBA')
    mask = Image.new('L', (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    img.paste(im, (x, y), mask)

def blend_img(frame, im, x, y, radius, alpha):
    if alpha <= 0.01:
        return frame
    if alpha >= 0.99:
        paste_rounded(frame, im, x, y, radius)
        return frame
    base = frame.copy()
    paste_rounded(base, im, x, y, radius)
    return Image.blend(frame, base, alpha)

def show_image(frame, im, x, y, radius, alpha, pad=4, bg=(24, 40, 68), border=CY, bw=3, ba=200):
    """在 frame 上直接画（底板+图片+描边），避免被后面的 overlay 盖住；alpha 支持入场淡入"""
    if alpha <= 0.01:
        return frame
    def _apply(img):
        w, h = im.size
        dd = ImageDraw.Draw(img)
        dd.rounded_rectangle([x - pad, y - pad, x + w + pad, y + h + pad], radius=radius + 2,
                             fill=bg + (255,), outline=border + (ba,), width=bw)
        paste_rounded(img, im, x, y, radius)
        return img
    if alpha >= 0.99:
        return _apply(frame)
    base = _apply(frame.copy())
    return Image.blend(frame, base, alpha)

def make_bg():
    im = Image.new('RGB', (W, H), BG0)
    d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / H
        d.line([(0, y), (W, y)], fill=(int(7 + 6 * k), int(12 + 10 * k), int(24 + 18 * k)))
    # glows
    gl = Image.new('RGB', (W, H), (0, 0, 0))
    gd = ImageDraw.Draw(gl)
    gd.ellipse([-380, -420, 760, 520], fill=(13, 46, 74))
    gd.ellipse([1300, 640, 2380, 1480], fill=(16, 34, 78))
    gl = gl.filter(ImageFilter.GaussianBlur(180))
    im = Image.blend(im, Image.blend(im, gl, 0.55), 0.55)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for x in range(0, W, 64):
        od.line([(x, 0), (x, H)], fill=(90, 130, 180, 9))
    for y in range(0, H, 64):
        od.line([(0, y), (W, y)], fill=(90, 130, 180, 9))
    im = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB')
    # vignette
    vg = Image.new('L', (W, H), 0)
    vd = ImageDraw.Draw(vg)
    vd.ellipse([-500, -380, W + 500, H + 420], fill=255)
    vg = vg.filter(ImageFilter.GaussianBlur(160))
    black = Image.new('RGB', (W, H), (3, 6, 12))
    return Image.composite(im, black, vg).convert('RGBA')

BG = make_bg()
BLACK = Image.new('RGBA', (W, H), (3, 6, 12, 255))

# ---------- 素材 ----------
def load(name):
    return Image.open(os.path.join(HERE, name)).convert('RGB')

EA_FULL = load('ea_full19.png').crop((42, 44, 902, 692))
EA_GOLD = load('ea_gold.png')

SILK = load('share_4_silk.png')
TILES = [
    SILK.crop((62, 222, 782, 646)),
    SILK.crop((832, 222, 1553, 646)),
    SILK.crop((62, 668, 782, 1093)),
    SILK.crop((828, 654, 1584, 1110)),
]

def kb(im, zoom, cx=0.5, cy=0.5):
    """crop zoom around relative center (zoom>=1)"""
    w, h = im.size
    cw, ch = w / zoom, h / zoom
    x0 = (w - cw) * cx
    y0 = (h - ch) * cy
    return im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch)))

# =====================================================================
# S0 0.0-5.5  开场
# =====================================================================
def scene0(frame, ov, d, t):
    # 背景淡入的板图
    a_bg = 0.16 * eo(ramp(t, 0.0, 1.2))
    if a_bg > 0:
        b = EA_FULL.resize((1250, int(648 / 860 * 1250)), Image.LANCZOS)
        b = kb(b, 1.0 + 0.04 * t / 5.5, 0.5, 0.52)
        frame = blend_img(frame, b, 1000, 110, 26, a_bg)

    a = 255 * eo(ramp(t, 0.05, 0.4))
    pill(d, W / 2, 200, "#嘉立创EDA AI生态热身赛 · AI Agent 赛道", 34, AM, a, anchor='m')

    k = eo(ramp(t, 0.35, 0.7))
    T(d, (W / 2, 320 + (1 - k) * 40), "我给嘉立创EDA写了个", 58, MUT, 255 * k, False, 'ma')

    k = eo(ramp(t, 0.55, 0.85))
    s1, s2 = "硬件审查 ", "Agent"
    w1 = tw(s1, 144, True) + tw(s2, 144, True, 'latin')
    x0 = W / 2 - w1 / 2
    yy = 430 + (1 - k) * 60
    T(d, (x0, yy), s1, 144, TXT, 255 * k, True, 'la')
    T(d, (x0 + tw(s1, 144, True), yy + 10), s2, 144, CY, 255 * k, True, 'la', kind='latin')
    # 下划线
    lw = w1 * eo(ramp(t, 1.15, 0.8))
    d.rounded_rectangle([x0, 630, x0 + lw, 637], radius=3, fill=CY + (230,))

    a = 255 * eo(ramp(t, 1.0, 0.7))
    T(d, (W / 2, 690 + (1 - eio(ramp(t, 1.0, 0.7))) * 16),
      "拿自己那块 ESP32-C3 FM 收音机主板，做了一次全流程实测", 42, TXT, a, False, 'ma')

    # 流程 chips
    words = [("审查", CY), ("归因", AM), ("修复", GR), ("复验", CY)]
    ws = [tw(x, 44, True) + 76 for x, _ in words]
    arrow_w = 70
    total = sum(ws) + 3 * arrow_w
    cx = W / 2 - total / 2
    for i, (w, c) in enumerate(words):
        k = eo(ramp(t, 1.7 + i * 0.28, 0.5))
        if k > 0:
            ww = ws[i]
            yy = 800 + (1 - k) * 22
            d.rounded_rectangle([cx, yy, cx + ww, yy + 78], radius=39, fill=TILE + (int(240 * k),),
                                outline=c + (int(255 * k),), width=3)
            T(d, (cx + ww / 2, yy + 39), w, 44, c, 255 * k, True, 'mm')
            if i < 3:
                ak = eo(ramp(t, 1.95 + i * 0.28, 0.35))
                T(d, (cx + ww + arrow_w / 2, yy + 39), "→", 44, MUT, 255 * ak, True, 'mm')
        cx += ws[i] + arrow_w

    a = 255 * eo(ramp(t, 2.9, 0.7))
    T(d, (W / 2, 946), "嘉立创EDA Pro CLI + JS API  ·  规则确定化  ·  结果可复现", 30, MUT, a, False, 'ma')
    return frame


# =====================================================================
# S1 5.5-13.5  板子亮相
# =====================================================================
def scene1(frame, ov, d, t, frame_ref):
    x0, y0, iw = 100, 140, 1120
    ih = int(648 / 860 * iw)
    k_in = eo(ramp(t, 0.0, 0.7))
    zoom = 1.02 + 0.055 * eio(clamp(t / 8.0))
    im = kb(EA_FULL, zoom, 0.5, 0.5).resize((iw, ih), Image.LANCZOS)
    # 外框 + 图片直接画在底图上，避免被 overlay 的填充盖住
    a = 255 * k_in
    frame = show_image(frame, im, x0, y0, 20, k_in, border=CY, ba=200)
    T(d, (x0 + 6, y0 + ih + 22), "嘉立创EDA Pro 工程实景 · PCB 编辑器", 24, MUT, 255 * k_in)

    # 右列
    rx = 1292
    a = 255 * eo(ramp(t, 0.35, 0.5))
    pill(d, rx, 138, "真实验证工程", 28, CY, a)
    k = eo(ramp(t, 0.5, 0.7))
    T(d, (rx, 206 + (1 - k) * 24), "ESP32-C3 多功能", 56, TXT, 255 * k, True)
    T(d, (rx, 282 + (1 - k) * 24), "FM 收音机主板", 56, TXT, 255 * k, True)
    a = 255 * eo(ramp(t, 0.8, 0.5))
    T(d, (rx, 372), "100 × 70 mm  ·  双面板  ·  4 层工艺", 30, CY, a)

    feats = [
        ("主控", "ESP32-C3 SuperMini", CY),
        ("收音", "RDA5807M · SMA 天线", GR),
        ("功放", "PAM8403 · 4Ω 3W ×2", AM),
        ("电源", "TP4056 充电 + SX1308 升压", RD),
        ("交互", "EC12 编码器 · 0.96″ OLED", CY),
        ("灯光", "WS2812B ×1 · 船型开关", GR),
    ]
    yy = 462
    for i, (k1, k2, c) in enumerate(feats):
        k = eo(ramp(t, 0.95 + i * 0.22, 0.45))
        if k > 0:
            ax = rx + (1 - k) * 26
            d.rounded_rectangle([ax, yy + 9, ax + 10, yy + 25], radius=3, fill=c + (int(255 * k),))
            T(d, (ax + 26, yy), k1, 30, c, 255 * k, True)
            T(d, (ax + 26 + 86, yy), k2, 30, TXT, 255 * k)
        yy += 58

    a = 255 * eo(ramp(t, 2.7, 0.8))
    d.line([(rx, 832), (rx + 490, 832)], fill=LINE + (int(255 * a),), width=2)
    T(d, (rx, 856), "丝印题字", 26, MUT, a)
    T(d, (rx, 900), "华夏风韵，洛水天依", 40, AM, a, True)
    T(d, (rx, 962), "WindTune C3  ·  FM 88–108 MHz  ·  TIANYI FM C3", 24, MUT, a)
    return frame


# =====================================================================
# S2 13.5-23.5  四个真问题
# =====================================================================
def scene2(frame, ov, d, t):
    a = 255 * eo(ramp(t, 0.0, 0.45))
    pill(d, 108, 64, "真实问题 · 四处", 28, AM, a)
    k = eo(ramp(t, 0.1, 0.6))
    T(d, (108, 122 + (1 - k) * 20), "这块板子的问题，很典型", 76, TXT, 255 * k, True)
    T(d, (108, 228), "靠人工逐项核对，最容易漏掉的就是这些", 34, MUT, 255 * eo(ramp(t, 0.35, 0.5)))

    cards = [
        ("01", CY, "原理图 vs PCB 对不上", "补了去耦电容 C26，原理图漏画符号", "网表直接少一颗元件"),
        ("02", AM, "DRC 10 条告警混在一起", "分不清哪条该修、哪条该留", "每条告警都要人工点开定位对象"),
        ("03", GR, "丝印字高只有 0.55–0.7 mm", "低于板厂常规 0.8 mm 工艺线", "还有规格值、极性没标全"),
        ("04", RD, "沉金图形超板边 0.64 mm", "还与 4 颗 GND 过孔零间距", "铜层图片与阻焊开窗要一起核"),
    ]
    cw, ch = 835, 318
    t0 = [0.55, 2.25, 3.95, 5.65]
    for i, (no, c, title, l1, l2) in enumerate(cards):
        k = eo(ramp(t, t0[i], 0.55))
        if k <= 0:
            continue
        col, row = i % 2, i // 2
        x = 108 + col * (cw + 34)
        y = 300 + row * (ch + 30) + (1 - k) * 34
        a = 255 * k
        d.rounded_rectangle([x, y, x + cw, y + ch], radius=26, fill=TILE + (int(238 * k),),
                            outline=LINE + (int(255 * k),), width=2)
        d.rounded_rectangle([x, y + 26, x + 8, y + ch - 26], radius=4, fill=c + (int(a),))
        T(d, (x + 38, y + 34), no, 44, c, a, True, 'la', kind='latin')
        T(d, (x + 122, y + 32), title, 42, TXT, a, True)
        T(d, (x + 122, y + 124), l1, 31, MUT, a)
        T(d, (x + 122, y + 180), l2, 31, MUT, a)
        # 底部细进度
        d.rounded_rectangle([x + 122, y + 252, x + 122 + 560 * k, y + 256], radius=2, fill=c + (int(120 * k),))

    a = 255 * eo(ramp(t, 7.4, 0.7))
    T(d, (108, 1010), "→  交给 Agent：审查 · 归因 · 修复 · 复验", 36, CY, a, True)
    return frame


# =====================================================================
# S3 23.5-30.5  接入方式 + 终端
# =====================================================================
def scene3(frame, ov, d, t):
    a = 255 * eo(ramp(t, 0.0, 0.45))
    pill(d, 108, 62, "接入方式", 28, CY, a)
    k = eo(ramp(t, 0.08, 0.55))
    T(d, (108, 120 + (1 - k) * 18), "嘉立创EDA Pro CLI + JS API", 64, TXT, 255 * k, True)
    T(d, (108, 210), "不依赖人工点选：脚本直接读写工程、跑 DRC、改丝印、再复验", 32, MUT, 255 * eo(ramp(t, 0.3, 0.5)))

    nodes = [
        ("① 只读审查", "网表 · DRC · 丝印 · 图形", CY),
        ("② 归因清单", "每条告警定位到对象", AM),
        ("③ 确认后修复", "补符号 · 调丝印 · 对属性", GR),
        ("④ 自动复验", "diff + 证据输出报告", CY),
    ]
    nw, nh, gap = 392, 128, 54
    ny = 300
    for i, (title, sub, c) in enumerate(nodes):
        k = eo(ramp(t, 0.35 + i * 0.12, 0.5))
        x = 95 + i * (nw + gap)
        active = 0.6 + i * 1.15 <= t < 0.6 + (i + 1) * 1.15
        a = 255 * k
        fill = (26, 46, 82, int(245 * k)) if active else TILE + (int(235 * k),)
        out = c if active else LINE
        d.rounded_rectangle([x, ny, x + nw, ny + nh], radius=22, fill=fill, outline=out + (int(a),),
                            width=3 if active else 2)
        T(d, (x + 30, ny + 24), title, 36, TXT if active else MUT, a, True)
        T(d, (x + 30, ny + 76), sub, 25, c if active else MUT, a)
        if i < 3:
            ax1, ax2 = x + nw + 8, x + nw + gap - 8
            ay = ny + nh / 2
            al = int(255 * eo(ramp(t, 0.5 + i * 0.12, 0.4)))
            d.line([(ax1, ay), (ax2 - 8, ay)], fill=MUT + (al,), width=3)
            d.polygon([(ax2, ay), (ax2 - 14, ay - 8), (ax2 - 14, ay + 8)], fill=MUT + (al,))
            # 流动光点
            if t > 0.8:
                p = (t * 0.9 + i * 0.33) % 1.0
                px = ax1 + (ax2 - ax1) * p
                d.ellipse([px - 5, ay - 5, px + 5, ay + 5], fill=c + (230,))

    # 终端
    kt = eo(ramp(t, 0.35, 0.6))
    ty0, ty1 = 486, 1004
    d.rounded_rectangle([108, ty0, 1812, ty1], radius=22, fill=(6, 11, 22, int(242 * kt)),
                        outline=LINE + (int(255 * kt),), width=2)
    d.rounded_rectangle([108, ty0, 1812, ty0 + 56], radius=22, fill=(17, 28, 50, int(245 * kt)))
    d.rectangle([108, ty0 + 34, 1812, ty0 + 56], fill=(17, 28, 50, int(245 * kt)))
    for j, c in enumerate([(248, 113, 113), (251, 191, 36), (52, 211, 153)]):
        d.ellipse([138 + j * 30, ty0 + 20, 156 + j * 30, ty0 + 38], fill=c + (int(255 * kt),))
    T(d, (250, ty0 + 28), "lceda-pro  ·  audit.js", 24, MUT, 255 * kt, False, 'lm', kind='mono')

    lines = [
        (0.9, "$ lceda-pro invoke --session <id> --code-file audit.js", CY, True, None),
        (2.35, "√ 网表双向比对   27 网络 / 131 引脚 → 0 差异", GR, False, None),
        (3.05, "√ DRC 分类归因   10 条 → 9 条归因 + 1 条结构性遗留", GR, False, None),
        (3.75, "√ 顶层丝印检查   34 → 69 条 · 0.8 mm / 0.15 mm · 碰撞 0", GR, False, None),
        (4.45, "√ 沉金图形复核   超板边 0.64 mm · 4 颗 GND 过孔 · 距 +5V 0.36 mm", GR, False, None),
        (5.25, "# 判定与坐标由确定性脚本计算，模型负责规划与解释", MUT, False, None),
    ]
    yy = ty0 + 86
    for i, (ts, s, c, bold, _) in enumerate(lines):
        if t < ts:
            continue
        if i == 0:
            n = int((t - ts) / 0.045)
            s = s[:n]
            a = 255
            cur = (t * 2.2) % 1.0 < 0.55
        else:
            a = 255 * eo(ramp(t, ts, 0.3))
            cur = False
        wd = T(d, (148, yy), s, 32, c, a, bold)
        if i == 0 and cur:
            d.rectangle([148 + wd + 6, yy + 4, 148 + wd + 20, yy + 38], fill=CY + (220,))
        yy += 66
    return frame


# =====================================================================
# S4 30.5-39.5  网表 0 差异
# =====================================================================
def scene4(frame, ov, d, t):
    a = 255 * eo(ramp(t, 0.0, 0.45))
    pill(d, 108, 68, "指标 01 · 网表一致性", 28, GR, a)
    k = eo(ramp(t, 0.08, 0.55))
    T(d, (108, 128 + (1 - k) * 18), "原理图 vs PCB 逐脚比对", 56, TXT, 255 * k, True)

    # 大 0
    kz = eback(ramp(t, 0.35, 0.65))
    sz = int(300 * max(0.2, kz))
    T(d, (330, 480), "0", sz, GR, 255 * clamp(kz * 1.3), True, 'mm', kind='latin')
    a2 = 255 * eo(ramp(t, 0.85, 0.5))
    T(d, (530, 438), "差异", 96, TXT, a2, True)
    T(d, (532, 566), "27 网 / 131 脚，全部对齐", 30, GR, a2)

    rows = [
        ("网络  NETS", 27, 27, GR, "原理图 27  =  PCB 27"),
        ("引脚  PINS", 131, 131, GR, "逐脚比对，无悬空、无错连"),
        ("差异  DIFF", 0, 0, GR, "脚本比对结果：0"),
    ]
    x0, w, h = 900, 912, 176
    for i, (lab, val, tot, c, note) in enumerate(rows):
        k = eo(ramp(t, 0.45 + i * 0.28, 0.55))
        if k <= 0:
            continue
        y = 206 + i * 206 + (1 - k) * 26
        a = 255 * k
        d.rounded_rectangle([x0, y, x0 + w, y + h], radius=22, fill=TILE + (int(238 * k),),
                            outline=LINE + (int(255 * k),), width=2)
        T(d, (x0 + 36, y + 18), lab, 30, MUT, a, True)
        # 数值
        if tot > 0:
            cnt = int(round(tot * eo(ramp(t, 0.5 + i * 0.28, 1.0))))
            s = f"{cnt} / {tot}"
        else:
            s = "0"
        T(d, (x0 + w - 36, y + 16), s, 62, c, a, True, 'ra', kind='latin')
        # 进度条
        by = y + 108
        d.rounded_rectangle([x0 + 36, by, x0 + w - 36, by + 16], radius=8, fill=(30, 48, 78, int(255 * k)))
        ratio = 1.0 if tot > 0 else 0.0
        fw = (w - 72) * ratio * eo(ramp(t, 0.6 + i * 0.28, 1.0))
        if fw > 4:
            d.rounded_rectangle([x0 + 36, by, x0 + 36 + fw, by + 16], radius=8, fill=c + (int(255 * k),))
        T(d, (x0 + 36, y + 138), note, 23, MUT, a)

    a = 255 * eo(ramp(t, 2.2, 0.7))
    T(d, (108, 840), "补画 C26 去耦符号，Unique ID 对齐，Convert to PCB 置 yes", 30, TXT, a)
    T(d, (108, 896), "复验：网表同步，无缺漏、无多余引脚", 30, GR, 255 * eo(ramp(t, 2.7, 0.7)), True)
    return frame


# =====================================================================
# S5 39.5-50.5  丝印 34 → 69
# =====================================================================
def scene5(frame, ov, d, t):
    a = 255 * eo(ramp(t, 0.0, 0.45))
    pill(d, 108, 64, "指标 02 · 顶层丝印补齐与避让", 28, CY, a)
    k = eo(ramp(t, 0.08, 0.55))
    T(d, (108, 122 + (1 - k) * 18), "顶层丝印：34 → 69 条", 72, TXT, 255 * k, True)
    T(d, (108, 222), "规格值与极性补齐，并按板厂工艺放大到 0.8 mm / 0.15 mm", 32, MUT, 255 * eo(ramp(t, 0.3, 0.5)))

    # 计数
    val = int(round(34 + 35 * eio(ramp(t, 0.6, 2.6))))
    kz = eback(ramp(t, 0.45, 0.5))
    sz = int(210 * max(0.3, kz))
    T(d, (108, 368), f"{val}", sz, CY, 255, True, 'la', kind='latin')
    wv = tw(f"{val}", 210, True, 'latin')
    T(d, (108 + wv + 24, 500), "条", 56, TXT, 255, True)
    T(d, (108 + wv + 100, 506), "（原 34 条）", 32, MUT, 255)

    a = 255 * eo(ramp(t, 2.9, 0.6))
    T(d, (108, 636), "+35 条 = 27 条规格值 + 8 条极性", 42, AM, a, True)

    chips1 = [("0.8 mm 字高", CY), ("0.15 mm 线宽", CY), ("0 重叠碰撞", GR)]
    cx = 108
    for i, (s, c) in enumerate(chips1):
        k = eo(ramp(t, 3.3 + i * 0.2, 0.45))
        if k > 0:
            cx += pill(d, cx, 730 + (1 - k) * 14, s, 28, c, 255 * k) + 16
    chips2 = [("原有 33 条功能标注保留", GR), ("40 个位号未动", AM)]
    cx = 108
    for i, (s, c) in enumerate(chips2):
        k = eo(ramp(t, 3.9 + i * 0.2, 0.45))
        if k > 0:
            cx += pill(d, cx, 800 + (1 - k) * 14, s, 28, c, 255 * k) + 16

    a = 255 * eo(ramp(t, 4.5, 0.7))
    para(d, 108, 892, "逐条避开焊盘、过孔、位号与原丝印；大字题字保留，原有丝印不动。",
         28, MUT, a, maxw=800, lh=46)
    return frame


def scene5_images(frame, ov, d, t):
    # 右侧特写面板（底板与图片直接画在 frame 上，避免被 overlay 盖住）
    px, py, pw, ph = 1010, 222, 812, 690
    k_in = eo(ramp(t, 0.3, 0.6))
    if k_in <= 0.01:
        return frame

    def _panel(img):
        dd = ImageDraw.Draw(img)
        dd.rounded_rectangle([px, py, px + pw, py + ph], radius=24, fill=(13, 23, 43, 255),
                             outline=CY + (170,), width=2)
        return img

    if k_in >= 0.99:
        frame = _panel(frame)
    else:
        frame = Image.blend(frame, _panel(frame.copy()), k_in)

    t_start = 0.9
    step = 2.35
    if t < t_start:
        return frame
    idx_f = (t - t_start) / step
    idx = min(len(TILES) - 1, int(idx_f))
    frac = idx_f - idx
    imgs = [im.resize((776, 470), Image.LANCZOS) for im in TILES]
    cur = imgs[idx]
    blend_a = 1.0
    if frac < 0.14 and idx > 0:
        blend_a = eio(frac / 0.14)
        cur = Image.blend(imgs[idx - 1], cur, blend_a)
    xx = px + (pw - 776) // 2
    yy = py + (ph - 470) // 2
    paste_rounded(frame, cur, xx, yy, 14)

    for k in range(4):
        cx = px + pw / 2 - (4 * 18 + 3 * 14) / 2 + k * 32 + 9
        cy = py + ph - 26
        on = (k == idx)
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7],
                  fill=(CY if on else MUT) + (255 if on else 120,))
    T(d, (px + 8, py + ph + 16), "EDA 实景特写：规格值 · 极性 · 避焊盘 / 过孔", 24, MUT, 255 * k_in)
    return frame


# =====================================================================
# S6 50.5-58.5  DRC 10 → 1
# =====================================================================
def scene6(frame, ov, d, t):
    a = 255 * eo(ramp(t, 0.0, 0.45))
    pill(d, 108, 64, "指标 03 · DRC 分类归因", 28, AM, a)
    k = eo(ramp(t, 0.08, 0.55))
    T(d, (108, 122 + (1 - k) * 18), "DRC 10 → 1 条", 72, TXT, 255 * k, True)
    T(d, (108, 222), "把告警归因清楚：哪些要修，哪些是结构性遗留", 32, MUT, 255 * eo(ramp(t, 0.3, 0.5)))

    # 大数字 10 → 1
    v = 10 - 9 * eio(ramp(t, 0.7, 2.2))
    vv = int(round(v))
    kz = eback(ramp(t, 0.4, 0.5))
    sz = int(250 * max(0.3, kz))
    T(d, (108, 372), f"{vv}", sz, AM, 255, True, 'la', kind='latin')
    wv = tw(f"{vv}", 250, True, 'latin')
    T(d, (108 + wv + 20, 520), "条", 54, TXT, 255, True)

    # 10 个方块
    bx = 108
    for i in range(10):
        k = eo(ramp(t, 0.6 + i * 0.05, 0.35))
        if k <= 0:
            continue
        explained = (i < 9) and (t >= 1.9 + i * 0.09)
        if i == 9:
            c = AM
        elif explained:
            c = GR
        else:
            c = RD
        yy = 690 + (1 - k) * 16
        d.rounded_rectangle([bx, yy, bx + 56, yy + 56], radius=13, fill=c + (int(230 * k),))
        if explained:
            d.line([(bx + 15, yy + 29), (bx + 25, yy + 39), (bx + 42, yy + 18)],
                   fill=(10, 17, 31, 255), width=5)
        bx += 56 + 15

    a = 255 * eo(ramp(t, 2.4, 0.5))
    T(d, (108, 772), "■ 9 条已归因（图形相关）", 26, GR, a)
    T(d, (500, 772), "■ 1 条结构性遗留", 26, AM, a)
    T(d, (108, 820), "原 10 条 = 9 条 Safe Spacing + 1 条 Netlist Error", 26, MUT, 255 * eo(ramp(t, 2.8, 0.5)))

    return frame


def scene6_cards(frame, ov, d, t):
    # 卡 A
    k = eo(ramp(t, 1.9, 0.55))
    if k > 0:
        x, y, w, h = 870, 196, 942, 400
        yy = y + (1 - k) * 28
        a = 255 * k
        d.rounded_rectangle([x, yy, x + w, yy + h], radius=24, fill=TILE + (int(240 * k),),
                            outline=GR + (int(120 * k),), width=2)
        T(d, (x + 36, yy + 26), "9 条 Safe Spacing — 全部归因", 38, GR, a, True)
        lines = [
            ("· 4 颗 GND 过孔 × 2 条（Via + Hole）", TXT),
            ("    (2,5)  (3,10)  (10,3)  (24,11)", MUT),
            ("· 1 条板框：图形下沿超板边 0.64 mm", TXT),
            ("· 图形为单色金剪影，属外观 / 工艺注意点", MUT),
            ("   电气 0 影响，不改电气连接", GR),
        ]
        ly = yy + 96
        for i, (s, c) in enumerate(lines):
            aa = 255 * eo(ramp(t, 2.0 + i * 0.14, 0.4))
            T(d, (x + 36, ly), s, 29, c, aa, i in (0, 2))
            ly += 54
    # 卡 B
    k = eo(ramp(t, 3.5, 0.55))
    if k > 0:
        x, y, w, h = 870, 626, 942, 322
        yy = y + (1 - k) * 28
        a = 255 * k
        d.rounded_rectangle([x, yy, x + w, yy + h], radius=24, fill=TILE + (int(240 * k),),
                            outline=AM + (int(120 * k),), width=2)
        T(d, (x + 36, yy + 26), "余下 1 条 — 结构性 Netlist Error", 38, AM, a, True)
        lines = [
            ("· U3 功放模块、J2 喇叭焊盘为裸焊盘，无封装对象", TXT),
            ("· 处理建议：补封装对象，或保留为模块焊盘", MUT),
            ("· 非布线 / 短路问题，不影响已通过项", MUT),
        ]
        ly = yy + 104
        for i, (s, c) in enumerate(lines):
            aa = 255 * eo(ramp(t, 3.6 + i * 0.16, 0.4))
            T(d, (x + 36, ly), s, 29, c, aa, i == 0)
            ly += 56
    return frame


# =====================================================================
# S7 58.5-66.5  沉金图形特写
# =====================================================================
def scene7(frame, ov, d, t, frame_ref):
    a = 255 * eo(ramp(t, 0.0, 0.45))
    pill(d, 1120, 62, "专项复核 · 沉金图形", 28, AM, a)
    k = eo(ramp(t, 0.08, 0.55))
    T(d, (1120, 124 + (1 - k) * 16), "不是彩印：单色露金剪影", 52, TXT, 255 * k, True)
    a = 255 * eo(ramp(t, 0.35, 0.5))
    T(d, (1120, 204), "layer1 铜层图片 + layer5 阻焊开窗", 27, MUT, a)
    T(d, (1120, 246), "同尺寸 28.45 × 12.7 mm、同位置对齐", 27, MUT, a)

    blocks = [
        (AM, "① 下沿超板边 0.64 mm", "会被裁掉一截，是唯一一条板框类 DRC", 350),
        (GR, "② 与 4 颗 GND 过孔零间距", "开窗同时把这 4 个孔开窗露金", 494),
        (CY, "③ 距 U6 +5V 焊盘 0.36 mm", "未短路，图形区内无其他走线 / 焊盘", 638),
    ]
    for i, (c, h1, h2, y) in enumerate(blocks):
        k = eo(ramp(t, 0.7 + i * 0.75, 0.5))
        if k <= 0:
            continue
        xx = 1120 + (1 - k) * 24
        aa = 255 * k
        d.rounded_rectangle([xx, y, xx + 722, y + 118], radius=18, fill=TILE + (int(230 * k),),
                            outline=c + (int(110 * k),), width=2)
        T(d, (xx + 26, y + 18), h1, 34, c, aa, True)
        T(d, (xx + 26, y + 68), h2, 26, TXT, aa)

    k = eo(ramp(t, 3.2, 0.6))
    if k > 0:
        a = 255 * k
        d.rounded_rectangle([1120, 826, 1842, 944], radius=18, fill=(16, 44, 40, int(235 * k)),
                            outline=GR + (int(200 * k),), width=2)
        T(d, (1146, 852), "结论：电气 0 影响", 32, GR, a, True)
        T(d, (1146, 898), "3 项外观 / 工艺注意点已逐项核清", 28, TXT, a)
    T(d, (1120, 976), "图形已下单沉金工艺，注意超边与开窗即可", 26, MUT, 255 * eo(ramp(t, 3.7, 0.6)))
    return frame


def scene7_image(frame, ov, d, t):
    px, py, pw = 74, 128, 1000
    ph = int(EA_GOLD.height / EA_GOLD.width * pw)
    k_in = eo(ramp(t, 0.0, 0.6))
    zoom = 1.0 + 0.05 * eio(clamp(t / 8.0))
    im = kb(EA_GOLD, zoom, 0.46, 0.52).resize((pw, ph), Image.LANCZOS)
    frame = show_image(frame, im, px, py, 18, k_in, border=AM, ba=180, bw=3)
    T(d, (px + 4, py + ph + 18), "EDA 实景：左下角沉金图形区域（黄色 X 为 DRC 告警点）", 24, MUT, 255 * k_in)
    return frame


# =====================================================================
# S8 66.5-72.0  工程规模数字墙
# =====================================================================
def scene8(frame, ov, d, t):
    a = 255 * eo(ramp(t, 0.0, 0.4))
    pill(d, W / 2, 58, "工程规模 · 实时复核", 28, CY, a, anchor='m')
    k = eo(ramp(t, 0.06, 0.5))
    T(d, (W / 2, 112 + (1 - k) * 16), "整板 7 项数字，全部来自工程实时导出", 58, TXT, 255 * k, True, 'ma')

    stats = [
        ("40", "元件", CY), ("147", "焊盘", GR), ("344", "走线", AM), ("51", "过孔", CY),
        ("2", "铺铜", GR), ("69", "丝印", AM), ("42", "原理图元件", CY),
    ]
    cw, ch, gap = 410, 262, 26
    for i, (num, lab, c) in enumerate(stats):
        k = eo(ramp(t, 0.2 + i * 0.12, 0.5))
        if k <= 0:
            continue
        if i < 4:
            x = 101 + i * (cw + gap)
            y = 232
        else:
            x = 319 + (i - 4) * (cw + gap)
            y = 528
        y += (1 - k) * 26
        a = 255 * k
        d.rounded_rectangle([x, y, x + cw, y + ch], radius=24, fill=TILE + (int(238 * k),),
                            outline=LINE + (int(255 * k),), width=2)
        d.rounded_rectangle([x + 32, y + 30, x + 82, y + 36], radius=3, fill=c + (int(a),))
        target = int(num)
        v = int(round(target * eo(ramp(t, 0.35 + i * 0.1, 1.0))))
        T(d, (x + 32, y + 56), f"{v}", 112, c, a, True, 'la', kind='latin')
        T(d, (x + 36, y + 196), lab, 34, TXT, a, True)
    T(d, (W / 2, 858), "数据来自嘉立创EDA工程导出与脚本复核：无估算、无占位", 30, MUT, 255 * eo(ramp(t, 1.2, 0.6)), False, 'ma')
    return frame


# =====================================================================
# S9 72.0-82.0  收尾
# =====================================================================
def scene9(frame, ov, d, t, frame_ref):
    a = 255 * eo(ramp(t, 0.05, 0.5))
    pill(d, W / 2, 62, "#嘉立创EDA AI生态热身赛", 36, AM, a, anchor='m')

    k = eo(ramp(t, 0.2, 0.65))
    T(d, (W / 2, 142 + (1 - k) * 20), "审查 → 归因 → 修复 → 复验", 84, TXT, 255 * k, True, 'ma')
    a = 255 * eo(ramp(t, 0.55, 0.5))
    T(d, (W / 2, 268), "把硬件审查做成可复验的闭环", 44, MUT, a, False, 'ma')

    chips = [("27 网 / 131 脚 · 0 差异", GR), ("丝印 34 → 69 条", CY), ("DRC 10 → 1 条", AM)]
    ws = [tw(s, 30, True) + 52 for s, _ in chips]
    cx = W / 2 - (sum(ws) + 2 * 18) / 2
    for i, (s, c) in enumerate(chips):
        k = eo(ramp(t, 0.85 + i * 0.2, 0.45))
        if k > 0:
            ww = ws[i]
            yy = 352 + (1 - k) * 14
            d.rounded_rectangle([cx, yy, cx + ww, yy + 56], radius=28, fill=TILE + (int(240 * k),),
                                outline=c + (int(255 * k),), width=2)
            T(d, (cx + ww / 2, yy + 28), s, 30, c, 255 * k, True, 'mm')
        cx += ws[i] + 18

    # 板图入场
    k = eo(ramp(t, 0.4, 0.9))
    if k > 0:
        iw = 700
        ih = int(648 / 860 * iw)
        zoom = 1.05 - 0.05 * eio(clamp((t - 0.4) / 9.6))
        im = kb(EA_FULL, zoom, 0.5, 0.5).resize((iw, ih), Image.LANCZOS)
        ix, iy = (W - iw) // 2, 462 + int((1 - k) * 24)
        frame = show_image(frame, im, ix, iy, 18, k, border=CY, ba=190, bw=3)

    a = 255 * eo(ramp(t, 1.3, 0.7))
    T(d, (W / 2, 1022), "AI Agent 赛道  ·  ESP32-C3 FM 收音机主板实战验证  ·  谢谢观看",
      27, MUT, a, False, 'ma')
    return frame


# =====================================================================
# 场景表
# =====================================================================
SCENES = [
    (5.5, scene0, None),
    (8.0, scene1, 'img1'),
    (10.0, scene2, None),
    (7.0, scene3, None),
    (9.0, scene4, None),
    (11.0, scene5, 'img5'),
    (8.0, scene6, 'img6'),
    (8.0, scene7, 'img7'),
    (5.5, scene8, None),
    (10.0, scene9, 'img9'),
]
assert abs(sum(s[0] for s in SCENES) - TOTAL) < 1e-6, sum(s[0] for s in SCENES)

def render_frame(t):
    acc = 0.0
    for dur, fn, img in SCENES:
        if t < acc + dur or (dur, fn, img) == SCENES[-1]:
            lt = t - acc
            break
        acc += dur
    frame = BG.copy()
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    if img == 'img1':
        frame = scene1(frame, ov, d, lt, None)
    elif img == 'img5':
        fn(frame, ov, d, lt)
        frame = scene5_images(frame, ov, d, lt)
    elif img == 'img6':
        fn(frame, ov, d, lt)
        frame = scene6_cards(frame, ov, d, lt)
    elif img == 'img7':
        frame = scene7(frame, ov, d, lt, None)
        frame = scene7_image(frame, ov, d, lt)
    elif img == 'img9':
        frame = scene9(frame, ov, d, lt, None)
    else:
        frame = fn(frame, ov, d, lt)
    frame = Image.alpha_composite(frame, ov)
    # 场景淡入淡出
    fin, fout = 0.32, 0.32
    if lt < fin:
        frame = Image.blend(BLACK, frame, clamp(lt / fin))
    if lt > dur - fout:
        frame = Image.blend(BLACK, frame, clamp((dur - lt) / fout))
    return frame.convert('RGB')


def main():
    if len(sys.argv) > 1 and sys.argv[1] == '--preview':
        for i, ts in enumerate(sys.argv[2:]):
            tt = float(ts)
            t0 = time.time()
            im = render_frame(tt)
            p = os.path.join(HERE, f'prev_{i}_{tt:.1f}.png')
            im.save(p)
            print('saved', p, round(time.time() - t0, 2), 's')
        return

    out = os.path.join(HERE, 'WindTune_C3_82s.mp4')
    bgm = os.path.join(HERE, 'bgm.wav')
    import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [ff, '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
    if os.path.exists(bgm):
        cmd += ['-i', bgm]
    cmd += ['-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
            '-profile:v', 'high', '-movflags', '+faststart']
    if os.path.exists(bgm):
        cmd += ['-c:a', 'aac', '-b:a', '160k', '-shortest']
    cmd += [out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    n = int(round(TOTAL * FPS))
    t0 = time.time()
    try:
        for i in range(n):
            im = render_frame(i / FPS)
            proc.stdin.write(im.tobytes())
            if i % 60 == 0:
                el = time.time() - t0
                print(f'frame {i}/{n}  {el:.1f}s  fps={i/max(el,1e-3):.1f}', flush=True)
    finally:
        proc.stdin.close()
        err = proc.stderr.read().decode('utf-8', 'ignore')
        rc = proc.wait()
    print('ffmpeg rc', rc, err[-800:])
    print('done', out, round(time.time() - t0, 1), 's')

if __name__ == '__main__':
    main()

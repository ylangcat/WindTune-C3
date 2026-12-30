# -*- coding: utf-8 -*-
"""76s 横屏实录视频：真实操作过程（屏幕录制）+ 最终效果对比（1920x1080 @30fps）"""
import os, sys, json, math, subprocess, time
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1920, 1080, 30

TXT = (230, 238, 248)
MUT = (147, 166, 192)
DIM = (96, 116, 146)
CY = (56, 189, 248)
GR = (52, 211, 153)
AM = (251, 191, 36)
RD = (248, 113, 113)
TILE = (17, 30, 54)
LINE = (46, 72, 112)
BG0 = (8, 15, 28)

FF = r'ffmpeg'

MARKS = json.load(open(os.path.join(HERE, 'rec_marks.json'), encoding='utf-8'))
REC_DUR = round(float(MARKS['dur']), 2)
LINES = MARKS['lines']
def _lt(key, default):
    for l in LINES:
        if key in l['x']:
            return float(l['t'])
    return default

T_P1 = 0.0
T_P2 = max(6.5, _lt('02 逐脚核对', 9.0) - 0.25)
T_P3 = max(T_P2 + 2, _lt('03 修复', 16.2) - 0.25)
T_FIX = max(T_P3 + 2, _lt('saved', 22.1) - 0.1)
T_P4 = T_FIX
T_P5 = max(T_P4 + 4, _lt('04 复验', 29.0) - 0.25)
T_END = REC_DUR

D_INTRO = 7.0
D_LIVE = REC_DUR
D_E1 = 7.4
D_E2 = 6.6
D_E3 = 4.6
D_OUT = 13.4
T_LIVE = D_INTRO
T_E1 = T_LIVE + D_LIVE
T_E2 = T_E1 + D_E1
T_E3 = T_E2 + D_E2
T_OUT = T_E3 + D_E3
TOTAL = T_OUT + D_OUT
assert TOTAL >= 60.0

# ------------------------------------------------------------------ helpers
def clamp(x, a=0.0, b=1.0):
    return a if x < a else (b if x > b else x)

def eo(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3

def eio(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)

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

def pill(d, x, y, s, sz, fg, a=255, bg=None, pad=24, bold=True, anchor='l', filled=False, kind='cn'):
    if a <= 2:
        return 0
    f = font(sz, bold, kind)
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

def load(name):
    return Image.open(os.path.join(HERE, name)).convert('RGB')

# ------------------------------------------------------------------ base background
def make_bg():
    w, h = W, H
    base = Image.new('RGB', (w, h), BG0)
    px = base.load()
    for yy in range(h):
        ny = yy / (h - 1)
        for xx in range(w):
            nx = xx / (w - 1)
            r = 8 + 7 * (1 - ny) + 5 * (1 - abs(nx - 0.35) * 1.4)
            g = 15 + 12 * (1 - ny) + 8 * (1 - abs(nx - 0.35) * 1.4)
            b = 28 + 22 * (1 - ny) + 14 * (1 - abs(nx - 0.35) * 1.4)
            px[xx, yy] = (int(min(255, r)), int(min(255, g)), int(min(255, b)))
    # subtle dot grid
    ov = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for gy in range(20, h, 40):
        for gx in range(20, w, 40):
            d.point((gx, gy), fill=(120, 160, 220, 22))
    return Image.alpha_composite(base.convert('RGBA'), ov).convert('RGB')

BG = None

def fade(frame, a):
    if a >= 0.999:
        return frame
    return Image.blend(Image.new('RGB', (W, H), (0, 0, 0)), frame, clamp(a))

# ------------------------------------------------------------------ live raw reader
class RawSeq:
    def __init__(self, path):
        self.w, self.h = 1440, 900
        self.p = subprocess.Popen([FF, '-hide_banner', '-loglevel', 'error', '-i', path,
                                   '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                                  stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=10 ** 8)
        self.n = -1
        self.cur = None
    def frame(self, idx):
        sz = self.w * self.h * 3
        while self.n < idx:
            buf = self.p.stdout.read(sz)
            if len(buf) < sz:
                break
            self.cur = Image.frombuffer('RGB', (self.w, self.h), buf, 'raw', 'RGB', 0, 1).copy()
            self.n += 1
        return self.cur
    def close(self):
        try:
            self.p.kill()
        except Exception:
            pass

RAW = None
RW, RH = 1600, 1000
RX, RY = 160, 40

PHASES = [
    (T_P1, T_P2, '1', '体检', '运行 DRC：10 条违规',
     '8 条 沉金图形压过孔 · 1 条 越出板框 0.635 mm · 1 条 Netlist Error（U3 / J2）', AM),
    (T_P2, T_P3, '2', '逐脚核对', '原理图 27 网 / 131 脚  vs  PCB',
     '逐脚比对 119 脚 · 0 差异；全板 40 元件 / 147 焊盘 / 344 走线 / 51 过孔', CY),
    (T_P3, T_FIX, '3', '修复', '沉金图形入板 + 补 J2 位号',
     '28.45×12.70 → 25.99×11.60 mm · 下沿 -0.635 → +0.400 mm · 新增丝印 J2 @ (64.2, 30.3)', AM),
    (T_FIX, T_P5, '4', '目检', '图形落入板框 · J2 位号出现',
     '左下角：下沿距板边 0.400 mm，板框冲突消失；喇叭焊盘区：新增「J2」0.8 mm / 0.15 mm', GR),
    (T_P5, T_END + 1, '5', '复验', '重跑 DRC：10 → 9 · 丝印 72 → 73',
     '板框冲突 1 → 0；余 8 条图像×GND 过孔 + 1 条 Netlist（U3/J2 无元件对象）未动', GR),
]

def step_index(rt):
    for i, p in enumerate(PHASES):
        if rt < p[1] or i == len(PHASES) - 1:
            return i
    return 0

def draw_header(d, step, rt):
    d.rectangle([0, 0, W, 40], fill=(8, 15, 28, 238))
    d.line([0, 40, W, 40], fill=(56, 189, 248, 90), width=2)
    # live dot
    blink = 1.0 if int(rt * 2) % 2 == 0 else 0.45
    d.ellipse([28, 14, 40, 26], fill=(255, 92, 92, int(235 * blink)))
    T(d, (50, 20), '实录画面 · 未剪辑', 21, TXT, 240, True, 'lm')
    T(d, (W - 28, 20), 'WindTune C3 · 嘉立创EDA Pro V4.1.128 · CLI 实时执行', 19, (150, 180, 218), 235, False, 'rm')

def draw_margins(d, step, total_steps=5):
    # left margin
    T(d, (80, 74), 'LIVE', 20, (255, 110, 110), 235, True, 'mm', 'latin')
    T(d, (80, 100), 'REAL-TIME', 13, DIM, 220, False, 'mm', 'latin')
    T(d, (80, 150), '实', 40, (143, 220, 255), 240, True, 'mm')
    T(d, (80, 202), '录', 40, (143, 220, 255), 240, True, 'mm')
    d.line([62, 238, 98, 238], fill=(80, 110, 150, 220), width=2)
    names = ['体检', '核对', '修复', '目检', '复验']
    y0 = 300
    for i in range(total_steps):
        y = y0 + i * 86
        if i < step:
            c, a = GR, 220
            mark = '√'
        elif i == step:
            c, a = CY, 255
            mark = str(i + 1)
        else:
            c, a = (86, 106, 136), 200
            mark = str(i + 1)
        if i == step:
            d.ellipse([40, y - 21, 82, y + 21], fill=(15, 40, 68, 255), outline=c + (255,), width=2)
        else:
            d.ellipse([42, y - 19, 80, y + 19], outline=c + (a,), width=2)
        T(d, (61, y), mark, 20, c, 255 if i == step else a, True, 'mm', 'latin' if mark != '√' else 'cn')
        T(d, (94, y), names[i] if i < len(names) else '', 21, c if i <= step else DIM, 250 if i == step else 190, i == step, 'lm')
    # right margin (vertical hashtag)
    tag = '#嘉立创EDA AI生态热身赛'
    yy = 120
    for ch in '#嘉立创EDA':
        T(d, (1840, yy), ch, 20, (120, 160, 200), 220, False, 'mm')
        yy += 30
    d.line([1840, yy + 6, 1840, yy + 34], fill=(80, 110, 150, 200), width=2)
    yy += 56
    for ch in 'AI生态热身赛':
        T(d, (1840, yy), ch, 20, (120, 160, 200), 220, False, 'mm')
        yy += 30
    T(d, (1840, 1040), '2026-12-20', 15, DIM, 200, False, 'mm', 'latin')

def draw_caption(d, rt, a=255):
    idx = step_index(rt)
    t0, t1, num, name, l1, l2, col = PHASES[idx]
    # panel bottom of raw area
    d.rectangle([RX, RY + RH - 122, RX + RW, RY + RH], fill=(6, 12, 24, 232))
    d.line([RX, RY + RH - 122, RX + RW, RY + RH - 122], fill=col + (200,), width=3)
    # badge
    bx, by = RX + 26, RY + RH - 96
    label = 'STEP %s · %s' % (num, name)
    f = font(27, True)
    twd = d.textlength(label, font=f)
    d.rounded_rectangle([bx, by, bx + twd + 44, by + 62], radius=10, fill=col + (int(a * 0.95),))
    d.text((bx + 22, by + 31), label, font=f, fill=(8, 15, 28, int(a)), anchor='lm')
    tx = bx + twd + 44 + 24
    T(d, (tx, by - 2), l1, 35, (255, 255, 255), a, True)
    T(d, (tx, by + 42), l2, 24, (196, 213, 235), a * 0.96)

def draw_footer(d, a=255):
    d.rectangle([0, 1040, W, H], fill=(8, 15, 28, 255))
    T(d, (W / 2, 1060), '#嘉立创EDA AI生态热身赛  ·  全程真实屏幕录制  ·  数据由 CLI 实时返回，无素材拼接', 21, (128, 152, 188), a, False, 'mm')

def live_frame(t):
    lt = t - T_LIVE
    idx = int(round(lt * FPS))
    idx = max(0, min(int(REC_DUR * FPS) - 1, idx))
    raw = RAW.frame(idx)
    if raw is None:
        raw = Image.new('RGB', (1440, 900), (10, 16, 30))
    frame = BG.copy()
    fr = raw.resize((RW, RH), Image.BICUBIC)
    frame.paste(fr, (RX, RY))
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    step = step_index(lt)
    draw_header(d, step, lt)
    draw_margins(d, step)
    draw_caption(d, lt)
    draw_footer(d)
    # thin border around raw
    d.rectangle([RX - 1, RY - 1, RX + RW, RY + RH], outline=(46, 72, 112, 255), width=2)
    frame = Image.alpha_composite(frame.convert('RGBA'), ov).convert('RGB')
    return frame

# ------------------------------------------------------------------ intro
BOARD = None

def intro_frame(t):
    global BOARD
    frame = BG.copy()
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    # right hero board image
    k = eo(ramp(t, 0.35, 1.1))
    if k > 0.01 and BOARD is not None:
        bw, bh = 800, 536
        im = BOARD.resize((bw, bh), Image.LANCZOS)
        bx, by = 1040, 258
        # glow
        glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(glow).rounded_rectangle([bx - 6, by - 6, bx + bw + 6, by + bh + 6], radius=28, fill=(56, 189, 248, int(60 * k)))
        frame = Image.alpha_composite(frame.convert('RGBA'), glow.filter(ImageFilter.GaussianBlur(26))).convert('RGB')
        ov2 = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        d2 = ImageDraw.Draw(ov2)
        d2.rounded_rectangle([bx - 6, by - 6, bx + bw + 6, by + bh + 6], radius=26,
                             fill=(14, 26, 48, int(240 * k)), outline=(56, 189, 248, int(190 * k)), width=3)
        paste_rounded(ov2, im, bx, by, 20)
        ov = Image.alpha_composite(ov, ov2)
        d = ImageDraw.Draw(ov)
        T(d, (bx + bw - 8, by + bh + 20), '真实工程：ESP32-C3 FM 收音机主板 100×70 mm', 21, MUT, 220 * k, False, 'ra')
    # left content
    a1 = eo(ramp(t, 0.25, 0.5))
    pill(d, 120, 132, '嘉立创EDA · AI 生态热身赛 ｜ 参赛实录', 25, CY, 255 * a1, pad=22)
    a2 = eo(ramp(t, 0.55, 0.6))
    T(d, (114, 204), '给嘉立创EDA', 66, TXT, 255 * a2, True)
    T(d, (114, 288), '写了个硬件审查 Agent', 66, TXT, 255 * a2, True)
    a3 = eo(ramp(t, 1.05, 0.6))
    T(d, (118, 392), 'WindTune C3 · ESP32-C3 FM 收音机主板 · 100×70 mm 双面板', 31, (170, 196, 228), 250 * a3)
    a4 = eo(ramp(t, 1.55, 0.6))
    x = 118
    for s in ['真实操作过程', '真实修改工程', '真实 DRC 复验']:
        w = pill(d, x, 462, s, 25, GR, 255 * a4, pad=22)
        x += w + 16
    a5 = eo(ramp(t, 2.15, 0.7))
    y = para(d, 118, 566,
             '本片为 2026-12-20 的真实操作屏幕录制：\n'
             '调用嘉立创EDA Pro CLI 跑 DRC、逐脚比网表、\n'
             '修沉金图形并补 J2 位号，再重跑 DRC 复验——\n'
             '画面与数字均为实时产生。',
             28, (180, 200, 226), 250 * a5, maxw=880, lh=45)
    a6 = eo(ramp(t, 3.2, 0.7))
    d.rounded_rectangle([114, y + 22, 114 + 760, y + 92], radius=14, fill=(14, 38, 62, int(230 * a6)),
                        outline=(56, 189, 248, int(170 * a6)), width=2)
    T(d, (140, y + 57), '本次实录结果', 25, MUT, 255 * a6, False, 'lm')
    T(d, (330, y + 57), 'DRC 10 → 9 · 丝印 72 → 73 · 网表 0 差异', 29, (143, 230, 255), 255 * a6, True, 'lm')
    a7 = eo(ramp(t, 3.9, 0.6))
    pill(d, 118, 962, '#嘉立创EDA AI生态热身赛', 25, CY, 255 * a7, filled=True, pad=24)
    T(d, (118 + 430, 980), '实录 %0.1f s · 成片 %d s' % (REC_DUR, int(round(TOTAL))), 22, MUT, 230 * a7)
    frame = Image.alpha_composite(frame.convert('RGBA'), ov).convert('RGB')
    return frame

# ------------------------------------------------------------------ effect cards
CROP_GOLD = (270, 330, 930, 680)
CROP_J2 = (260, 60, 980, 690)
_before_gold = None; _after_gold = None; _before_j2 = None; _after_j2 = None
_before_full = None; _after_full = None

def init_assets():
    global _before_gold, _after_gold, _before_j2, _after_j2, _before_full, _after_full
    _before_gold = load('cap_before_gold.png').crop(CROP_GOLD)
    _after_gold = load('cap_after_gold.png').crop(CROP_GOLD)
    _before_j2 = load('cap_before_j2.png').crop(CROP_J2)
    _after_j2 = load('cap_after_j2.png').crop(CROP_J2)
    _before_full = load('cap_before_full.png')
    _after_full = load('cap_after_full.png')

def fx_header(d, title, sub, a=255, tag='最终效果'):
    a = 255 * clamp(a) if a <= 1.0 else clamp(a, 0, 255)
    pill(d, 116, 44, tag, 23, CY, a, pad=20)
    T(d, (116, 98), title, 50, TXT, a, True)
    T(d, (118, 164), sub, 25, (150, 176, 210), a)

def e1_frame(t):
    lt = t - T_E1
    frame = BG.copy()
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    a0 = eo(ramp(lt, 0.05, 0.5))
    fx_header(d, '修复前  →  修复后 · 沉金图形', '左下角 28.45×12.70 mm 图形：越出板边 0.635 mm → 缩入板内，下沿留边 0.400 mm', a0)
    pw = 820
    ph = int(pw * _before_gold.size[1] / _before_gold.size[0])
    py = 270
    # panels
    k1 = eo(ramp(lt, 0.35, 0.6))
    k2 = eo(ramp(lt, 1.15, 0.6))
    for (img, px, k, lab, col, l1, l2) in [
        (_before_gold, 112, k1, '修复前', RD, 'DRC 10 · 板框冲突 1 条', '下沿 -0.635 mm，图形压住 4 颗 GND 过孔'),
        (_after_gold, 988, k2, '修复后', GR, 'DRC 9 · 板框冲突 1 → 0', '下沿 +0.400 mm，图形 25.99×11.60 mm'),
    ]:
        if k <= 0.01:
            continue
        d.rounded_rectangle([px - 6, py - 6, px + pw + 6, py + ph + 6], radius=20,
                            fill=(14, 26, 48, int(240 * k)), outline=col + (int(190 * k),), width=3)
        im = img.resize((pw, ph), Image.LANCZOS).convert('RGBA')
        im.putalpha(int(255 * k))
        paste_rounded(ov, im, px, py, 14)
        # title above
        pill(d, px, py - 62, lab, 26, col, 255 * k, pad=20)
        # annotations below
        T(d, (px + 6, py + ph + 26), l1, 31, col, 255 * k, True)
        T(d, (px + 6, py + ph + 74), l2, 25, (188, 206, 230), 240 * k)
        chip = '下沿越界 0.635 mm · 板框冲突 1' if lab == '修复前' else '下沿入板 0.400 mm · 板框冲突 0'
        f2 = font(22, True)
        cw2 = d.textlength(chip, font=f2) + 36
        d.rounded_rectangle([px + 14, py + ph - 46, px + 14 + cw2, py + ph - 8], radius=8,
                            fill=(col[0] // 4, col[1] // 5, col[2] // 4, int(240 * k)), outline=col + (int(230 * k),), width=2)
        d.text((px + 32, py + ph - 27), chip, font=f2, fill=col + (int(255 * k),), anchor='lm')
    # arrow between
    ka = eo(ramp(lt, 0.8, 0.5))
    if ka > 0.01:
        T(d, (960, py + ph // 2), '→', 84, (143, 220, 255), 240 * ka, True, 'mm', 'cn')
    # bottom note
    an = eo(ramp(lt, 2.2, 0.6))
    d.rounded_rectangle([112, 884, 1808, 996], radius=14, fill=(14, 30, 52, int(225 * an)), outline=(46, 72, 112, int(200 * an)), width=2)
    T(d, (140, 918), '为什么不是上移而是缩小？', 27, (255, 196, 102), 250 * an, True, 'lm')
    T(d, (140, 964), '图形上方 12.4 mm 处就是 +5V TH 焊盘：直接上移 0.3 mm 即与焊盘碰撞（DRC 11），只能等比缩到 11.60 mm 高。', 25, (206, 220, 240), 245 * an, 'lm')
    return Image.alpha_composite(frame.convert('RGBA'), ov).convert('RGB')

def e2_frame(t):
    lt = t - T_E2
    frame = BG.copy()
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    a0 = eo(ramp(lt, 0.05, 0.5))
    fx_header(d, '修复前  →  修复后 · 补 J2 位号丝印', 'J2 喇叭焊盘（SPK_L+/L-/R+/R-）原先没有位号 → 新增「J2」丝印，0.8 mm 字高 / 0.15 mm 线宽', a0)
    pw = 720; ph = 630
    py = 270
    k1 = eo(ramp(lt, 0.35, 0.6)); k2 = eo(ramp(lt, 1.1, 0.6))
    for (img, px, k, lab, col, l1) in [
        (_before_j2, 178, k1, '修复前 · 无位号', RD, '喇叭焊盘旁只有 L+ / L- / R+ / R-，没有 J2 位号'),
        (_after_j2, 1022, k2, '修复后 · 新增 J2', GR, '「J2」位于 L+ 焊盘左下方 (64.2, 30.3)，避开焊盘与过孔'),
    ]:
        if k <= 0.01:
            continue
        d.rounded_rectangle([px - 6, py - 6, px + pw + 6, py + ph + 6], radius=20,
                            fill=(14, 26, 48, int(240 * k)), outline=col + (int(190 * k),), width=3)
        im = img.resize((pw, ph), Image.LANCZOS).convert('RGBA')
        im.putalpha(int(255 * k))
        paste_rounded(ov, im, px, py, 14)
        pill(d, px, py - 62, lab, 26, col, 255 * k, pad=20)
        T(d, (px + 6, py + ph + 26), l1, 26, (196, 214, 236), 245 * k)
        if 'after' in lab or '新增' in lab:
            # highlight J2 zone
            box = [px + 270, py + 466, px + 334, py + 518]
            d.rounded_rectangle(box, radius=10, outline=(90, 240, 170, int(255 * k)), width=4)
            T(d, (box[2] + 18, (box[1] + box[3]) // 2), '新增 J2', 26, (120, 255, 190), 250 * k, True, 'lm')
    ka = eo(ramp(lt, 0.8, 0.5))
    if ka > 0.01:
        T(d, (960, py + ph // 2), '→', 84, (143, 220, 255), 240 * ka, True, 'mm', 'cn')
    return Image.alpha_composite(frame.convert('RGBA'), ov).convert('RGB')

def e3_frame(t):
    lt = t - T_E3
    frame = BG.copy()
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    a0 = eo(ramp(lt, 0.05, 0.5))
    fx_header(d, '数据对比（CLI 实时返回）', '修复前 → 修复后：全部来自嘉立创EDA Pro CLI 的实际返回值，未做任何手工改数', a0)
    cards = [
        ('10 → 9', 'DRC 违规总数', '板框冲突清零，其余 9 条未动', CY),
        ('1 → 0', '板框冲突（沉金图形越界）', '下沿 -0.635 mm → +0.400 mm', AM),
        ('72 → 73', '丝印条数', '新增 J2 位号丝印 0.8 / 0.15 mm', GR),
        ('0 差异', '网表逐脚比对', '27 网 / 131 脚 · 比对 119 脚', GR),
    ]
    cw, ch = 820, 250
    gx, gy = 112, 268
    for i, (big, lab, note, col) in enumerate(cards):
        k = eo(ramp(lt, 0.35 + i * 0.22, 0.55))
        cx = gx + (i % 2) * (cw + 56)
        cy = gy + (i // 2) * (ch + 34)
        d.rounded_rectangle([cx, cy, cx + cw, cy + ch], radius=20, fill=(14, 28, 50, int(238 * k)),
                            outline=col + (int(150 * k),), width=3)
        T(d, (cx + 40, cy + 46), big, 86, col, 255 * k, True, 'la', kind='cn')
        T(d, (cx + 44, cy + 160), lab, 32, TXT, 250 * k, True)
        T(d, (cx + 44, cy + 204), note, 24, (158, 180, 210), 235 * k)
    an = eo(ramp(lt, 2.2, 0.6))
    T(d, (118, 900), '修复前 10 = 8 图像×过孔（4 颗 GND 过孔，Via + Hole 各 1 条）+ 1 图像×板框 + 1 Netlist Error（U3 / J2）', 25, (160, 182, 214), 240 * an)
    T(d, (118, 944), '修复后 9 = 8 图像×过孔 + 1 Netlist Error；另 2 份多余图像副本仍在（layer3 顶层丝印 / layer4 底层丝印），删图不可逆、待板主确认', 25, (160, 182, 214), 240 * an)
    return Image.alpha_composite(frame.convert('RGBA'), ov).convert('RGB')

def out_frame(t):
    lt = t - T_OUT
    frame = BG.copy()
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    a0 = 255 * eo(ramp(lt, 0.05, 0.5))
    pill(d, 116, 58, '收尾 · 诚实交代', 23, AM, a0, pad=20)
    T(d, (116, 112), '还没动的 2 类余项（保持原样）', 48, TXT, a0, True)
    rows = [
        ('8 条 · 图像 × GND 过孔', '4 颗 GND 过孔 (2,5)(3,10)(10,3)(24,11) 被沉金图形覆盖；另有 2 份多余图像副本（layer3 顶层丝印 / layer4 底层丝印），删图不可逆、待板主确认', AM),
        ('1 条 · Netlist Error', 'U3 功放与 J2 喇叭只有裸焊盘、没有元件封装对象，属原理图结构性遗留，不影响网表 0 差异', AM),
    ]
    y = 204
    for i, (h1, h2, col) in enumerate(rows):
        k = eo(ramp(lt, 0.4 + i * 0.35, 0.55))
        d.rounded_rectangle([112, y, 1808, y + 128], radius=16, fill=(16, 30, 52, int(235 * k)),
                            outline=col + (int(140 * k),), width=2)
        d.rectangle([112, y + 16, 118, y + 112], fill=col + (int(255 * k),))
        T(d, (144, y + 24), h1, 31, col, 255 * k, True)
        T(d, (144, y + 74), h2, 24, (190, 208, 232), 240 * k)
        y += 150
    # verified strip
    k = eo(ramp(lt, 1.3, 0.6))
    d.rounded_rectangle([112, 520, 1808, 596], radius=14, fill=(14, 38, 60, int(228 * k)), outline=(56, 189, 248, int(150 * k)), width=2)
    T(d, (140, 558), '已核验', 26, CY, 255 * k, True, 'lm')
    T(d, (240, 558), '网表 27 网 / 131 脚逐脚 0 差异  ·  40 元件 / 147 焊盘 / 344 走线 / 51 过孔  ·  丝印 72 → 73 条  ·  DRC 10 → 9', 26, (210, 226, 246), 250 * k, 'lm')
    # closing
    kc = eo(ramp(lt, 2.2, 0.8))
    T(d, (W / 2, 688), 'WindTune C3', 62, TXT, 255 * kc, True, 'mm', 'latin')
    T(d, (W / 2, 760), '华夏风韵 · 洛水天依', 40, (143, 220, 255), 250 * kc, True, 'mm')
    if kc > 0.01:
        pill(d, W / 2, 806, '#嘉立创EDA AI生态热身赛', 28, CY, 255 * kc, pad=26, anchor='m', filled=True)
    kd = eo(ramp(lt, 3.0, 0.6))
    T(d, (W / 2, 918), '谢谢观看  ·  全程真实操作实录 · 屏幕录制未剪辑', 26, (150, 176, 210), 235 * kd, 'mm')
    T(d, (W / 2, 966), '数据来源：嘉立创EDA Pro V4.1.128 · CLI invoke + JS API · 2026-12-20', 21, DIM, 220 * kd, 'mm')
    return Image.alpha_composite(frame.convert('RGBA'), ov).convert('RGB')

SCENES = [
    (D_INTRO, intro_frame),
    (D_LIVE, live_frame),
    (D_E1, e1_frame),
    (D_E2, e2_frame),
    (D_E3, e3_frame),
    (D_OUT, out_frame),
]

def render_frame(t, raw=None):
    acc = 0.0
    for i, (dur, fn) in enumerate(SCENES):
        if t < acc + dur or i == len(SCENES) - 1:
            lt = t - acc
            break
        acc += dur
    frame = fn(t)
    fin, fout = 0.30, 0.25
    if lt < fin:
        frame = fade(frame, lt / fin)
    if lt > dur - fout and i < len(SCENES) - 1:
        frame = fade(frame, (dur - lt) / fout)
    return frame

def preview(ts):
    init_assets()
    global BOARD, RAW, BG
    BG = make_bg()
    BOARD = load('ea_full19.png').crop((50, 92, 905, 665))
    # for preview of live frames, extract frame by ffmpeg
    for i, tt in enumerate(ts):
        tt = float(tt)
        if T_LIVE <= tt < T_LIVE + D_LIVE and not os.environ.get('PV_SEQ'):
            lt = tt - T_LIVE
            p = os.path.join(HERE, 'rchk', 'pv_raw.png')
            subprocess.run([FF, '-y', '-hide_banner', '-loglevel', 'error', '-ss', '%.3f' % lt, '-i', os.path.join(HERE, 'rec_raw.mp4'), '-frames:v', '1', p])
            class One:
                def frame(self, idx):
                    return Image.open(p).convert('RGB')
            RAW = One()
        im = render_frame(tt)
        outp = os.path.join(HERE, f'pv20_{i}_{tt:.1f}.png')
        im.save(outp)
        print('saved', outp, im.size)

def main():
    if len(sys.argv) > 1 and sys.argv[1] == '--preview':
        preview(sys.argv[2:]); return
    import gc
    init_assets()
    global BOARD, RAW, BG
    BG = make_bg()
    BOARD = load('ea_full19.png').crop((50, 92, 905, 665))
    RAW = RawSeq(os.path.join(HERE, 'rec_raw.mp4'))
    out = os.path.join(HERE, 'WindTune_C3_实录_76s.mp4')
    vid = os.path.join(HERE, '_vid20.mp4')
    bgm = os.path.join(HERE, 'bgm20.wav')
    elog = os.path.join(HERE, 'ffenc20.log')
    cmd = [FF, '-y', '-hide_banner', '-loglevel', 'error', '-nostats',
           '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p',
           '-profile:v', 'high', '-threads', '3', '-x264-params', 'rc-lookahead=10:bframes=2',
           '-movflags', '+faststart', vid]
    with open(elog, 'wb') as ef:
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=ef)
        n = int(round(TOTAL * FPS))
        t0 = time.time()
        try:
            for i in range(n):
                for attempt in range(8):
                    try:
                        im = render_frame(i / FPS)
                        break
                    except MemoryError:
                        gc.collect(); time.sleep(0.4)
                else:
                    raise MemoryError('render frame %d failed' % i)
                try:
                    proc.stdin.write(im.tobytes())
                except MemoryError:
                    gc.collect(); time.sleep(0.6)
                    proc.stdin.write(im.tobytes())
                del im
                if i % 90 == 0:
                    el = time.time() - t0
                    print('frame %d/%d  %.1fs  fps=%.1f' % (i, n, el, i / max(el, 1e-3)), flush=True)
        finally:
            try:
                proc.stdin.close()
            except Exception:
                pass
            rc = proc.wait()
    if RAW is not None:
        RAW.close()
    err = open(elog, 'rb').read().decode('utf-8', 'ignore')
    print('ffmpeg encode rc', rc, err[-400:])
    if rc != 0:
        sys.exit(1)
    # pass 2: mux audio (stream copy video)
    if os.path.exists(bgm):
        cmd2 = [FF, '-y', '-hide_banner', '-loglevel', 'error', '-i', vid, '-i', bgm,
                '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', out]
        r2 = subprocess.run(cmd2, capture_output=True)
        print('mux rc', r2.returncode, r2.stderr.decode('utf-8', 'ignore')[-300:])
    print('done', out, round(time.time() - t0, 1), 's', 'TOTAL', TOTAL)

if __name__ == '__main__':
    main()

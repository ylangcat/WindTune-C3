# -*- coding: utf-8 -*-
"""合成 82s 轻电子氛围 BGM：柔和 pad + 轻拨琶音 + 低音（纯标准库，无版权素材）"""
import math, wave, array, time

SR = 44100
DUR = 78.0
N = int(SR * DUR)
TAU = 2 * math.pi

L = array.array('d', [0.0]) * N
R = array.array('d', [0.0]) * N

# A小调四和弦：Am - F - C - G
CH = [
    [110.00, 164.81, 220.00, 261.63, 329.63, 55.00],   # Am
    [87.31, 130.81, 174.61, 220.00, 261.63, 43.65],    # F
    [130.81, 196.00, 261.63, 329.63, 392.00, 65.41],   # C
    [98.00, 146.83, 196.00, 246.94, 293.66, 49.00],    # G
]
CD = 4.0  # 每和弦 4 秒
n_ch = int(math.ceil(DUR / CD)) + 1

t0 = time.time()
sin = math.sin
for ci in range(n_ch):
    base = ci * CD
    ch = CH[ci % 4]
    # ---------- pad ----------
    for vi in range(5):
        f = ch[vi]
        # 每个音略微不同的失谐，营造合唱感
        det = 1.0 + (vi - 2) * 0.0012
        dur = 5.2
        a0 = base - 0.7
        s0 = max(0, int(a0 * SR))
        s1 = min(N, int((a0 + dur) * SR))
        amp = 0.040 if vi < 3 else 0.026
        for n in range(s0, s1):
            tt = n / SR - a0
            if tt < 0:
                continue
            env = 1.0
            if tt < 1.0:
                env = 0.5 - 0.5 * math.cos(math.pi * tt / 1.0)
            elif tt > dur - 1.1:
                env = 0.5 - 0.5 * math.cos(math.pi * (dur - tt) / 1.1)
            trem = 1.0 + 0.10 * sin(TAU * 0.13 * (n / SR) + vi)
            v = amp * env * trem * (sin(TAU * f * det * tt) + 0.22 * sin(TAU * 2 * f * det * tt))
            L[n] += v * 0.92
            R[n] += v * 0.92 + 0.004 * sin(TAU * f * 0.5 * tt)
    # ---------- bass ----------
    fb = ch[5]
    s0 = max(0, int(base * SR))
    s1 = min(N, int((base + 3.9) * SR))
    for n in range(s0, s1):
        tt = n / SR - base
        env = min(1.0, tt / 0.04) * math.exp(-tt * 0.55)
        if tt > 3.4:
            env *= max(0.0, (3.9 - tt) / 0.5)
        v = 0.085 * env * (sin(TAU * fb * tt) + 0.25 * sin(TAU * 2 * fb * tt))
        L[n] += v
        R[n] += v
    # ---------- 轻拨琶音（八分音符） ----------
    pat = [0, 2, 1, 2, 0, 2, 1, 3]
    for j in range(8):
        tt0 = base + j * 0.5
        if tt0 > DUR - 0.5:
            break
        f = ch[2 + (pat[j] % 3)] * 2.0
        s0 = int(tt0 * SR)
        s1 = min(N, int((tt0 + 0.95) * SR))
        pan = 0.62 if j % 2 == 0 else 0.38
        for n in range(s0, s1):
            tt = n / SR - tt0
            env = min(1.0, tt / 0.006) * math.exp(-tt * 5.2)
            v = 0.052 * env * (sin(TAU * f * tt) + 0.3 * sin(TAU * 2 * f * tt) * math.exp(-tt * 9))
            L[n] += v * pan * 1.6
            R[n] += v * (1 - pan) * 1.6
print('synth', round(time.time() - t0, 1), 's')

# 归一化
peak = 0.0
for n in range(N):
    a = abs(L[n])
    if a > peak:
        peak = a
    a = abs(R[n])
    if a > peak:
        peak = a
gain = 0.46 / max(peak, 1e-9)
print('peak', round(peak, 3), 'gain', round(gain, 3))
fi = int(1.0 * SR)
fo = int(2.4 * SR)
out = wave.open('bgm20.wav', 'wb')
out.setnchannels(2)
out.setsampwidth(2)
out.setframerate(SR)
buf = array.array('h')
for n in range(N):
    g = gain
    if n < fi:
        g *= n / fi
    if n > N - fo:
        g *= (N - n) / fo
    l = int(max(-1.0, min(1.0, L[n] * g)) * 32767)
    r = int(max(-1.0, min(1.0, R[n] * g)) * 32767)
    buf.append(l)
    buf.append(r)
out.writeframes(buf.tobytes())
out.close()
print('wrote bgm20.wav', round(time.time() - t0, 1), 's')

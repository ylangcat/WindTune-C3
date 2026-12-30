# -*- coding: utf-8 -*-
"""Rework of encoder area (SW2/SW3 + RC group + C22) and C1/C2 0805 (1uF) on top of live_s4."""
import json, math
import b26, r26

live = json.load(open('live_s4.json', encoding='utf-8'))['value']

DEL_NETS = {'ENC_A', 'ENC_B', 'ENC_SW', 'AUDIO_L', 'AUDIO_R', 'PAM_L', 'PAM_R'}

def in_box(x, y):
    return 35.0 <= x <= 78.0 and 3.0 <= y <= 25.0

def kill_line(l):
    if l['net'] in DEL_NETS:
        return True
    if l['net'] == 'GND':
        return in_box(l['x1'], l['y1']) or in_box(l['x2'], l['y2'])
    if l['net'] == '+3V3':
        for x, y in ((l['x1'], l['y1']), (l['x2'], l['y2'])):
            if x <= 56.0 and y <= 27.0:
                return True
    if l['net'] == '+5V':
        # old C22 feed stub
        if abs(l['x1']-38.65) < 0.15 and abs(l['x2']-38.65) < 0.15 and min(l['y1'], l['y2']) < 21:
            return True
    return False

removed = [l for l in live['lines'] if kill_line(l)]
kept = [l for l in live['lines'] if not kill_line(l)]

def kill_via(v):
    if v['net'] in ('ENC_A', 'ENC_B', 'ENC_SW'):
        return True
    if v['net'] == '+3V3' and abs(v['x']-41.5) < 0.2 and abs(v['y']-19.0) < 0.2:
        return True
    return False

removed_vias = [v for v in live['vias'] if kill_via(v)]
kept_vias = [v for v in live['vias'] if not kill_via(v)]

R = [{'net': l['net'], 'L': l['L'], 'w': l['w'], 'pts': [[l['x1'], l['y1']], [l['x2'], l['y2']]]} for l in kept]
V = [{'net': v['net'], 'x': v['x'], 'y': v['y'], 'd': v['d'] or 0.6, 'drill': v['drill'] or 0.3} for v in kept_vias]

NEW_R, NEW_V = [], []
def rt(net, L, w, pts, name=''):
    NEW_R.append({'net': net, 'L': L, 'w': w, 'pts': [list(p) for p in pts], 'name': name})
def via(net, x, y, d=0.6, drill=0.3):
    NEW_V.append({'net': net, 'x': round(x, 3), 'y': round(y, 3), 'd': d, 'drill': drill})

# ---------------- +3V3 : feed spread RC block ----------------
rt('+3V3', 2, 0.5, [(67.15, 25.5), (67.15, 13.0)], '3v3_l2_down')
via('+3V3', 67.15, 13.0)
rt('+3V3', 1, 0.5, [(56.0, 13.0), (69.0, 13.0)], '3v3_bus')
rt('+3V3', 1, 0.5, [(56.0, 13.0), (56.0, 9.8)], '3v3_r4')
rt('+3V3', 1, 0.5, [(62.5, 13.0), (62.5, 9.8)], '3v3_r5')
rt('+3V3', 1, 0.5, [(69.0, 13.0), (69.0, 9.8)], '3v3_r6')

# ---------------- ENC_A : U1.13 -> col A (x=58.0) ; SW2.A along bottom on L2 ----------------
rt('ENC_A', 1, 0.25, [(64.4, 50.27), (61.05, 50.27), (61.05, 38.3)], 'a_l1_exit')
via('ENC_A', 61.05, 38.3)
rt('ENC_A', 2, 0.25, [(61.05, 38.3), (61.05, 36.0), (58.0, 32.95), (58.0, 11.9)], 'a_l2_feed')
via('ENC_A', 58.0, 11.9)
rt('ENC_A', 1, 0.25, [(58.0, 11.9), (58.0, 4.6)], 'a_col')
rt('ENC_A', 2, 0.25, [(42.76, 6.92), (42.76, 3.0), (58.0, 3.0)], 'a_sw2')
via('ENC_A', 58.0, 3.0)
rt('ENC_A', 1, 0.25, [(58.0, 3.0), (58.0, 4.6)], 'a_to_c18')

# ---------------- ENC_B : U1.1 -> col B (x=64.5) ; SW2.B on L2 ----------------
rt('ENC_B', 1, 0.25, [(47.6, 57.89), (45.0, 57.89)], 'b_l1_exit')
via('ENC_B', 45.0, 57.89)
rt('ENC_B', 2, 0.25, [(45.0, 57.89), (45.0, 11.0), (64.5, 11.0), (64.5, 11.9)], 'b_l2_feed')
via('ENC_B', 64.5, 11.9)
rt('ENC_B', 1, 0.25, [(64.5, 11.9), (64.5, 4.6)], 'b_col')
rt('ENC_B', 2, 0.25, [(47.84, 6.92), (47.84, 9.5), (48.34, 11.0)], 'b_sw2')

# ---------------- ENC_SW : U1.2 -> SW3 -> col C (x=71.0) ----------------
rt('ENC_SW', 1, 0.25, [(47.6, 55.35), (45.9, 54.4)], 'sw_l1_exit')
via('ENC_SW', 45.9, 54.4)
rt('ENC_SW', 2, 0.25, [(45.9, 54.4), (45.9, 23.6), (54.75, 23.6), (54.75, 19.25)], 'sw_l2_feed')
rt('ENC_SW', 2, 0.25, [(54.75, 19.25), (54.75, 14.75)], 'sw3_link')
rt('ENC_SW', 1, 0.25, [(54.75, 14.75), (56.5, 16.5), (71.0, 16.5), (71.0, 11.9)], 'sw_l1_run')
via('ENC_SW', 71.0, 11.9)
rt('ENC_SW', 1, 0.25, [(71.0, 11.9), (71.0, 4.6)], 'sw_col')

# ---------------- +5V -> C22 (moved to 48.5, 29.0) ----------------
rt('+5V', 1, 0.6, [(47.751, 25.15), (47.751, 29.0)], 'c22_5v')

# ---------------- C1/C2 (0805 1uF) audio ----------------
rt('AUDIO_L', 1, 0.25, [(85.51, 36.10), (87.2, 36.10), (88.3, 35.9)], 'audl')
rt('AUDIO_R', 1, 0.25, [(85.51, 38.10), (87.3, 38.10), (88.3, 38.9)], 'audr')
rt('PAM_L', 1, 0.25, [(90.3, 35.9), (94.2, 35.9), (94.2, 15.6), (95.3, 14.5)], 'paml')
rt('PAM_R', 1, 0.25, [(90.3, 38.9), (95.3, 38.9), (95.3, 18.0)], 'pamr')

R2 = R + NEW_R
V2 = V + NEW_V

if __name__ == '__main__':
    print('kept lines', len(kept), 'removed', len(removed), 'kept vias', len(kept_vias), 'del vias', len(removed_vias))
    print('total lines', len(R2), 'total vias', len(V2))
    errs, miss = r26.check(R2, V2)
    r26.render('fix_all.png', R2, V2, scale=12)
    from PIL import Image
    im = Image.open('fix_all.png'); s = 12
    im.crop((int(36*s), int((70-26)*s), int(74*s), int((70-0.2)*s))).save('fix_zoom.png')
    im.crop((int(82*s), int((70-52)*s), int(100*s), int((70-32)*s))).save('fix_zoom_audio.png')
    json.dump({'R': R2, 'V': V2, 'removed': [l['id'] for l in removed], 'removed_vias': [v['id'] for v in removed_vias],
               'new_named': NEW_R, 'new_vias': NEW_V},
              open('enc2_plan.json', 'w'))

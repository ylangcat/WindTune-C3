import json, math
U=39.3700787
D=json.load(open('work/geoY.json',encoding='utf-8'))['value']
comps=D['comps']; pads=D['padList']

# ---------- 1) 焊盘归属（按封装限定半径 + 最近） ----------
def R_for(fp):
    f=fp or ''
    if f.startswith('C0402'): return 1.10
    if f.startswith('C0805'): return 1.35
    if f.startswith('R0805'): return 1.25
    if 'SMA' in f: return 2.9
    if 'WS2812B' in f: return 3.2
    if 'BD4.0' in f: return 1.2
    if f.startswith('HDR-TH_2P'): return 3.6
    if f.startswith('ANT-TH'): return 3.8
    if 'KCD11' in f: return 3.2
    if 'EC12E' in f: return 7.0
    if f.startswith('KEY-TH'): return 4.6
    if f.startswith('COMM-SMD_L11'): return 7.2
    if 'COMM-SMD_16P' in f: return 13.0
    if 'XH-4P' in f: return 12.5
    if 'SX1308' in f: return 12.0
    if 'TP4056' in f: return 13.0
    if f.startswith('PDIP-14'): return 10.0
    return 3.0

U3P=[]
for p in pads:
    if p['L']==12 and (abs(p['y']-8.385)<0.06 or abs(p['y']-27.175)<0.06) and 74<p['x']<93:
        U3P.append(p)
u3keys={(round(p['x'],2),round(p['y'],2),p['net']) for p in U3P}
assign={c['d']:[] for c in comps}
unassigned=[]
for p in pads:
    if (round(p['x'],2),round(p['y'],2),p['net']) in u3keys: continue
    best=None
    for c in comps:
        d=math.hypot(p['x']-c['x'],p['y']-c['y'])
        if d<=R_for(c['fp']):
            if best is None or d<best[0]: best=(d,c['d'])
    if best: assign[best[1]].append(p)
    else: unassigned.append(p)
boxes={}
for c in comps:
    L=assign[c['d']]
    if L:
        xs=[p['x'] for p in L]; ys=[p['y'] for p in L]
        boxes[c['d']]=(min(xs),min(ys),max(xs),max(ys))
    else:
        boxes[c['d']]=(c['x']-0.5,c['y']-0.5,c['x']+0.5,c['y']+0.5)
print('未归属焊盘 %d 个:'%len(unassigned))
for p in unassigned: print('   ',p['n'],p['net'],p['x'],p['y'],p['L'],p['pad'])
print('\n各元件焊盘数与框:')
for c in comps:
    b=boxes[c['d']]
    print('  %-4s n=%-2d (%6.2f,%6.2f)-(%6.2f,%6.2f)  %s'%(c['d'],len(assign[c['d']]),b[0],b[1],b[2],b[3],c['fp']))
json.dump({'boxes':boxes,'unassigned':[(p['n'],p['net'],p['x'],p['y'],p['L']) for p in unassigned]},
          open('work/silk_boxes.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)

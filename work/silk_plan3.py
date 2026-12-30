import json, math
U=39.3700787
D=json.load(open('work/geoY.json',encoding='utf-8'))['value']
comps=D['comps']; pads=D['padList']
MOD=(74.128,7.275,92.128,28.275)   # 模块覆盖区

def R_for(fp):
    f=fp or ''
    if f.startswith('C0402'): return 1.10
    if f.startswith('C0805'): return 1.35
    if f.startswith('R0805'): return 1.25
    if 'ANT-TH' in f: return 3.9
    if 'SMA' in f: return 2.9
    if 'WS2812B' in f: return 3.2
    if 'BD4.0' in f: return 1.2
    if f.startswith('HDR-TH_2P'): return 2.4
    if 'KCD11' in f: return 3.2
    if 'EC12E' in f: return 7.0
    if f.startswith('KEY-TH'): return 4.6
    if f.startswith('COMM-SMD_L11'): return 7.2
    if 'COMM-SMD_16P' in f: return 13.0
    if 'XH-4P' in f: return 8.5
    if 'SX1308' in f: return 12.0
    if 'TP4056' in f: return 14.5
    if f.startswith('PDIP-14'): return 10.0
    return 3.0

def padhalf(p):
    pd=p['pad']; k=pd[0]
    if k=='RECT': return pd[1]/U/2, pd[2]/U/2
    return pd[2]/U/2, pd[2]/U/2

u3keys={(round(p['x'],2),round(p['y'],2),p['net']) for p in pads
        if p['L']==12 and (abs(p['y']-8.385)<0.06 or abs(p['y']-27.175)<0.06) and 74<p['x']<93}
assign={c['d']:[] for c in comps}; unassigned=[]
for p in pads:
    if (round(p['x'],2),round(p['y'],2),p['net']) in u3keys: continue
    best=None
    for c in comps:
        d=math.hypot(p['x']-c['x'],p['y']-c['y'])
        if d<=R_for(c['fp']) and (best is None or d<best[0]): best=(d,c['d'])
    (assign[best[1]].append(p) if best else unassigned.append(p))

def body_box(c):
    if c['d']=='SW1':
        return (1.1,17.9,11.6,32.9)
    if 'BD4.0' in (c.get('fp') or ''):
        return (c['x']-2.0, c['y']-2.0, c['x']+2.0, c['y']+2.0)
    L=assign[c['d']]
    if not L:
        return (c['x']-1.0,c['y']-1.0,c['x']+1.0,c['y']+1.0)
    hs=max(max(padhalf(p)) for p in L)
    xs=[p['x'] for p in L]; ys=[p['y'] for p in L]
    return (min(xs)-hs-0.10, min(ys)-hs-0.10, max(xs)+hs+0.10, max(ys)+hs+0.10)

boxes={c['d']:body_box(c) for c in comps}
print('未归属焊盘',len(unassigned),' 例:',[(p['n'],p['net'],p['x'],p['y']) for p in unassigned[:6]])
for d in ('U1','U2','U4','U5','U6','U7','J1','J3','SW1','SW2','SW3','D1','D2','C22','C25','C8'):
    print('  box %-4s %s'%(d, tuple(round(v,2) for v in boxes[d])))

CW=0.62
def tbox(cx,cy,s,fs,lw,rot=0):
    w=CW*fs*len(s)+lw; h=fs
    if rot==90: w,h=h,w
    return (cx-w/2, cy-h/2, cx+w/2, cy+h/2)

def ov(a,b,m=0.0):
    ox=min(a[2],b[2]+m)-max(a[0],b[0]-m)
    oy=min(a[3],b[3]+m)-max(a[1],b[1]-m)
    return ox*oy if ox>0 and oy>0 else 0.0

# ---------- 固定功能标注 ----------
FT=[('+',5.08,36.58,0.66,0.13,0),('-',7.62,36.58,0.66,0.13,0),('BAT 3.7V',6.35,33.78,0.66,0.13,0),
 ('SS34',9.15,35.78,0.76,0.13,0),('PWR',6.35,16.26,0.76,0.13,0),('USB-C',2.41,48.26,0.66,0.13,90),
 ('TP4056',16.51,58.93,1.02,0.13,0),('OUT',14.63,11.18,0.71,0.13,0),('VIN',33.63,11.18,0.71,0.13,0),
 ('GND',14.63,29.46,0.71,0.13,0),('GND',33.63,29.46,0.71,0.13,0),('SX1308',24.13,32.00,1.02,0.13,0),
 ('OLED',38.10,58.42,0.91,0.13,0),('ENC',44.45,17.78,0.91,0.13,0),('KEY',55.88,24.89,0.86,0.13,0),
 ('ESP32-C3',57.15,62.23,1.02,0.13,0),('RDA5807',80.01,46.48,1.02,0.13,0),('74AHCT125',68.45,62.23,0.91,0.13,0),
 ('WS2812B',93.98,62.23,0.86,0.13,0),('PAM8403',80.01,29.84,0.86,0.13,0),('SPK 4-8R',65.79,36.83,0.66,0.13,0),
 ('L+',62.23,35.56,0.66,0.13,0),('L-',64.77,35.56,0.66,0.13,0),('R+',67.18,35.56,0.66,0.13,0),('R-',69.72,35.56,0.66,0.13,0),
 ('+',97.84,56.02,0.76,0.13,0),('DIN',89.41,57.66,0.56,0.13,0),('U3',73.25,29.05,0.70,0.10,0),('ANT',94.00,50.95,0.66,0.13,0)]
fboxes=[tbox(x,y,t,fs,lw,rot) for (t,x,y,fs,lw,rot) in FT]
print('\n固定标注自检:')
for i,b in enumerate(fboxes):
    t,x,y,fs,lw,rot=FT[i]
    for j,p in enumerate(pads):
        if p['L'] not in (1,12): continue
        hw,hh=padhalf(p)
        if ov(b,(p['x']-hw,p['y']-hh,p['x']+hw,p['y']+hh),0.10)>0:
            print('  固定文字 %r 压焊盘 n%s %s'%(t,p['n'],p['net']))
    for j in range(i+1,len(fboxes)):
        if ov(b,fboxes[j],0.0)>0: print('  固定文字重叠 %r / %r'%(t,FT[j][0]))
    if ov(b,MOD,0.0)>0: print('  固定文字 %r 进入模块区'%t)
# 底面粉丝焊盘标注
FB=[('L-IN',75.006,10.30,0.62,0.10,0),('GND',77.605,10.30,0.62,0.10,0),('R-IN',80.274,10.30,0.62,0.10,0),
    ('5V+',88.534,10.30,0.62,0.10,0),('5V-',91.255,10.30,0.62,0.10,0),
    ('L-',75.321,25.10,0.62,0.10,0),('L+',77.940,25.10,0.62,0.10,0),('R+',88.331,25.10,0.62,0.10,0),('R-',90.940,25.10,0.62,0.10,0)]
fb_boxes=[tbox(x,y,t,fs,lw,rot) for (t,x,y,fs,lw,rot) in FB]
print('\n底面引脚标注自检:')
for i,b in enumerate(fb_boxes):
    t,x,y,fs,lw,rot=FB[i]
    for p in pads:
        if p['L']!=12: continue
        hw,hh=padhalf(p)
        if ov(b,(p['x']-hw,p['y']-hh,p['x']+hw,p['y']+hh),0.10)>0: print('  底面文字 %r 压通孔 n%s %s'%(t,p['n'],p['net']))
    for j in range(i+1,len(fb_boxes)):
        if ov(b,fb_boxes[j],0.0)>0: print('  底面文字重叠 %r / %r'%(t,FB[j][0]))

# ---------- 求解 ----------
BOARD=(0.7,0.7,99.3,69.3)
DIRS=[(0,1),(0,-1),(1,0),(-1,0),(1,1),(-1,1),(1,-1),(-1,-1)]
GAPS=[0.25,0.45,0.70,1.00,1.40,1.90,2.50,3.20,4.00]
top_pads=[(p['x']-padhalf(p)[0],p['y']-padhalf(p)[1],p['x']+padhalf(p)[0],p['y']+padhalf(p)[1]) for p in pads if p['L'] in (1,12)]
bot_pads=[(p['x']-padhalf(p)[0],p['y']-padhalf(p)[1],p['x']+padhalf(p)[0],p['y']+padhalf(p)[1]) for p in pads if p['L']==12]
CW_=CW

def ring_positions(box, s, fs, lw):
    cx=(box[0]+box[2])/2; cy=(box[1]+box[3])/2
    tw=CW*fs*len(s)+lw; th=fs
    out=[]
    for gi,gap in enumerate(GAPS):
        for di,(dx,dy) in enumerate(DIRS):
            L=math.hypot(dx,dy); ux,uy=dx/L,dy/L
            t=0.0; ok=None
            while t<=16.0:
                px,py=cx+ux*t, cy+uy*t
                tb=(px-tw/2,py-th/2,px+tw/2,py+th/2)
                if ov(tb,box,gap)==0:
                    ok=(t,px,py,tb); break
                t+=0.05
            if ok: out.append((gi,di,gap,ok[0],ok[1],ok[2],ok[3]))
    return out

def solve(items, pads_obs, fixed_boxes, forbid_mod, body_obs, placed0, pref=0.03):
    placed=list(placed0); res=[]
    for (name,x,y,text,fs,lw,refbox) in items:
        best=None
        for (gi,di,gap,t,px,py,tb) in ring_positions(refbox,text,fs,lw):
            cost=pref*t + 0.02*gi
            if tb[0]<BOARD[0] or tb[1]<BOARD[1] or tb[2]>BOARD[2] or tb[3]>BOARD[3]: cost+=500
            if forbid_mod and ov(tb,MOD,0.10)>0: cost+=300
            for r in pads_obs:
                a=ov(tb,r,0.18)
                if a>0: cost+=60*a
            for r in body_obs:
                a=ov(tb,r,0.05)
                if a>0: cost+=25*a
            for r in fixed_boxes:
                a=ov(tb,r,0.10)
                if a>0: cost+=45*a
            for r in placed:
                a=ov(tb,r,0.12)
                if a>0: cost+=45*a
            if best is None or cost<best[0]: best=(cost,px,py,tb,gap,di,t)
        cost,px,py,tb,gap,di,t=best
        placed.append(tb)
        res.append({'name':name,'text':text,'x':round(px,3),'y':round(py,3),'fs':fs,'lw':lw,
                    'cost':round(cost,3),'gap':gap,'dir':DIRS[di],'t':round(t,2),'box':tb})
    return res

# 位号（顶层）
items=[]
for c in sorted(comps,key=lambda c:c['d']):
    items.append((c['d'],c['x'],c['y'],c['d'],0.70,0.10,boxes[c['d']]))
# 让放置顺序：先大件
items.sort(key=lambda z: -( (z[6][2]-z[6][0])*(z[6][3]-z[6][1]) ))
body_obs=[boxes[c['d']] for c in comps]
top_res=solve(items,top_pads,fboxes,True,body_obs,[])
print('\n=== 顶层位号 %d 个'%len(top_res))
bad=[r for r in top_res if r['cost']>0.5]
for r in top_res:
    flag=' <== 冲突' if r['cost']>0.5 else ''
    print('  %-4s (%6.2f,%6.2f) gap%.2f dir%s t%.2f cost%.2f%s'%(r['name'],r['x'],r['y'],r['gap'],r['dir'],r['t'],r['cost'],flag))
print('冲突数',len(bad))

# 值标（底层）
VAL={'C1':'100nF','C2':'100nF','C3':'100nF','C4':'100nF','C5':'100nF','C6':'10uF','C7':'10uF','C8':'100nF',
     'C18':'100nF','C19':'100nF','C20':'100nF','C21':'100nF','C22':'100uF','C23':'100nF','C24':'100nF','C25':'100uF',
     'R1':'10k','R2':'10k','R3':'330R','R4':'10k','R5':'10k','R6':'10k','R7':'100k','R8':'100k','R9':'10k','R10':'10k'}
vitems=[]
for c in sorted(comps,key=lambda c:c['d']):
    if c['d'] in VAL:
        vitems.append((c['d'],c['x'],c['y'],VAL[c['d']],0.71,0.13,boxes[c['d']]))
bot_res=solve(vitems,bot_pads,fb_boxes,False,[],[])
print('\n=== 底层值标 %d 个'%len(bot_res))
bad2=[r for r in bot_res if r['cost']>0.5]
for r in bot_res:
    flag=' <== 冲突' if r['cost']>0.5 else ''
    print('  %-4s %-6s (%6.2f,%6.2f) gap%.2f dir%s t%.2f cost%.2f%s'%(r['name'],r['text'],r['x'],r['y'],r['gap'],r['dir'],r['t'],r['cost'],flag))
print('冲突数',len(bad2))

plan={'top':top_res,'bottom':bot_res,'fixTop':FT,'fixBottom':FB}
json.dump(plan,open('work/silk_plan3.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('\n写入 work/silk_plan3.json')

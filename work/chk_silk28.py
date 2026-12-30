# -*- coding: utf-8 -*-
import json, math, unicodedata, sys
sys.path.insert(0,'.')
import b26
d=json.load(open('live_s14.json',encoding='utf-8'))['value']
def cw(ch,fs):
    return fs*(1.0 if ord(ch)>0x2000 else 0.72)
def txtbox(t,x,y,fs,center=False):
    w=sum(cw(c,fs) for c in t); h=fs*1.15
    if center: return (x-w/2, y, x+w/2, y+h)
    return (x,y,x+w,y+h)
def overlap(a,b): return not (a[2]<=b[0] or a[0]>=b[2] or a[3]<=b[1] or a[1]>=b[3])
def dist(a,b):
    dx=max(a[0]-b[2], b[0]-a[2], 0); dy=max(a[1]-b[3], b[1]-a[3], 0)
    return math.hypot(dx,dy)
T=[]
for s in d['strs']:
    T.append({'kind':'TXT','name':s['t'],'box':txtbox(s['t'],s['x'],s['y'],s['fs']),'x':s['x'],'y':s['y'],'fs':s['fs'],'rot':s['rot'],'L':s['L']})
for c in d['comps']:
    for a in c['attrs']:
        if a['key']=='Designator':
            T.append({'kind':'DES','name':c['d'],'box':txtbox(c['d'],a['x'],a['y'],a['fs'],center=True),'x':a['x'],'y':a['y'],'fs':a['fs'],'rot':a['rot'],'L':3,'comp':c['d']})
print('--- rotated designators:')
for t in T:
    if t['kind']=='DES' and t['rot'] not in (0,): print('  ',t['name'],t['rot'],'@',t['x'],t['y'])
print('--- text-text overlaps:')
n=0
for i in range(len(T)):
    for j in range(i+1,len(T)):
        a,b=T[i],T[j]
        if overlap(a['box'],b['box']):
            n+=1; print('  %-4s %-10r @(%.2f,%.2f)  X  %-4s %-10r @(%.2f,%.2f) box %s / %s'%(a['kind'],a['name'],a['x'],a['y'],b['kind'],b['name'],b['x'],b['y'],[round(v,2) for v in a['box']],[round(v,2) for v in b['box']]))
print('overlaps',n)
print('--- near text-text (<0.20mm):')
for i in range(len(T)):
    for j in range(i+1,len(T)):
        a,b=T[i],T[j]
        if overlap(a['box'],b['box']): continue
        dd=dist(a['box'],b['box'])
        if dd<0.20: print('  %.2f  %-4s %-10r @(%.2f,%.2f)  ~  %-4s %-10r @(%.2f,%.2f)'%(dd,a['kind'],a['name'],a['x'],a['y'],b['kind'],b['name'],b['x'],b['y']))
print('--- text vs body overlaps:')
for t in T:
    for cd,(x,y,r) in b26.POS.items():
        hx,hy=b26.BODY[cd]
        if r in (90,270): hx,hy=hy,hx
        b=(x-hx,y-hy,x+hx,y+hy)
        if overlap(t['box'],b):
            print('  %-4s %-10r @(%.2f,%.2f)  in BODY %-4s @(%.2f,%.2f) box(%.1f..%.1f, %.1f..%.1f)'%(t['kind'],t['name'],t['x'],t['y'],cd,x,y,*b))
print('--- text vs pads (overlap or <0.05mm):')
pads=b26.build_pads()
for t in T:
    for p in pads:
        hw,hh=b26.pad_wh(p); hw/=2; hh/=2
        b=(p['x']-hw,p['y']-hh,p['x']+hw,p['y']+hh)
        dd=dist(t['box'],b)
        if overlap(t['box'],b) or dd<0.05:
            print('  %-4s %-10r @(%.2f,%.2f) ~ PAD %s.%s(%s)@(%.2f,%.2f) d=%.2f %s'%(t['kind'],t['name'],t['x'],t['y'],p['comp'],p['n'],p['net'],p['x'],p['y'],dd,'OVERLAP' if overlap(t['box'],b) else ''))
print('--- edge (<0.5mm):')
for t in T:
    b=t['box']; mm=min(b[0],b[1],100-b[2],70-b[3])
    if mm<0.5: print('  %-4s %-10r @(%.2f,%.2f) edge=%.2f box=%s'%(t['kind'],t['name'],t['x'],t['y'],mm,[round(v,2) for v in b]))

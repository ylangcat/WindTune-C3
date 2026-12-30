import json, math
U=39.3700787
D=json.load(open('NEWGEO.json',encoding='utf-8'))['value']
comps=D['comps']; pads=D['pads']; strs=D['strs']

def padbox(p):
    pd=p['pad']; k=pd[0]
    if k=='RECT':
        w,h=pd[1]/U,pd[2]/U
    elif k in ('ELLIPSE','OVAL','CIRCLE'):
        w=h=(pd[2]/U if len(pd)>2 else pd[1]/U)
        if k=='OVAL' and len(pd)>3 and pd[3]:  # oval: [shape, width?, length?]
            pass
    else:
        w=h=0.8
    return (p['x']-w/2,p['y']-h/2,p['x']+w/2,p['y']+h/2)

def ov(a,b,m=0.0):
    ox=min(a[2],b[2]+m)-max(a[0],b[0]-m)
    oy=min(a[3],b[3]+m)-max(a[1],b[1]-m)
    return ox*oy if ox>0 and oy>0 else 0.0

def tbox(cx,cy,s,fs,lw):
    w=0.62*fs*len(s)+lw; h=fs
    return (cx-w/2,cy-h/2,cx+w/2,cy+h/2)

top_pads=[padbox(p) for p in pads if p['L'] in (1,12)]
bot_pads=[padbox(p) for p in pads if p['L']==12]
print('pads',len(pads),'top',len(top_pads),'bot',len(bot_pads))

# --- top designator target = current L3 strings matching comp designator
top=[]
names=set(c['d'] for c in comps)
used=set()
for c in comps:
    cand=[s for s in strs if s['L']==3 and s['t']==c['d'] and s['id'] not in used]
    # pick nearest to comp if multiple
    cand.sort(key=lambda s: (s['x']-c['x'])**2+(s['y']-c['y'])**2)
    s=cand[0]; used.add(s['id'])
    top.append({'d':c['d'],'sid':s['id'],'x':s['x'],'y':s['y'],'fs':s['fs'],'lw':s['lw']})
print('top designators mapped',len(top))
# other top strings (function labels & U3)
top_other=[s for s in strs if s['L']==3 and s['id'] not in used]
bot_fixed=[s for s in strs if s['L']==4 and not any(s['id']==x for x in [])]
# bottom values = L4 strings whose text in VAL set and not pin labels
PINL={'L-IN','GND','R-IN','5V+','5V-','L-','L+','R+','R-'}
valstr=[s for s in strs if s['L']==4 and s['t'] not in PINL]
pinstr=[s for s in strs if s['L']==4 and s['t'] in PINL]
print('valstr',len(valstr),'pinstr',len(pinstr),'top_other',len(top_other))

top_boxes=[tbox(t['x'],t['y'],t['d'],t['fs'],t['lw']) for t in top]
other_boxes=[tbox(s['x'],s['y'],s['t'],s['fs'],s['lw']) for s in top_other]
pin_boxes=[tbox(s['x'],s['y'],s['t'],s['fs'],s['lw']) for s in pinstr]
print('top designators vs pads(m.18) violations:')
for i,b in enumerate(top_boxes):
    for pb in top_pads:
        if ov(b,pb,0.18)>0: print('  ',top[i]['d'],'hits pad')
print('top designators mutual:',sum(1 for i in range(len(top_boxes)) for j in range(i+1,len(top_boxes)) if ov(top_boxes[i],top_boxes[j],0.10)>0))
print('top designators vs other top text:',sum(1 for i in range(len(top_boxes)) for j in range(len(other_boxes)) if ov(top_boxes[i],other_boxes[j],0.10)>0))

# component approx body boxes for bottom values reference: use existing plan ref? simple ring from comp position
def comp_pads(d):
    return []
# for value placement, reference = small box around comp center (0.5) or around its pads bbox
# assign pads to comps by proximity to comp center (same logic as plan3 simplified: nearest comp within 8mm)
def p2c(p):
    best=None
    for c in comps:
        dd=(p['x']-c['x'])**2+(p['y']-c['y'])**2
        if best is None or dd<best[0]: best=(dd,c['d'])
    return best[1]
assign={c['d']:[] for c in comps}
for p in pads:
    if p['L']==12 and 74<p['x']<92.2 and 8<p['y']<27.5: continue  # U3 pads
    assign[p2c(p)].append(p)

def body(c):
    L=assign[c['d']]
    if not L: return (c['x']-0.8,c['y']-0.8,c['x']+0.8,c['y']+0.8)
    bs=[padbox(p) for p in L]
    return (min(b[0] for b in bs)-0.1,min(b[1] for b in bs)-0.1,max(b[2] for b in bs)+0.1,max(b[3] for b in bs)+0.1)
bodies={c['d']:body(c) for c in comps}

MOD=(74.128,7.275,92.128,28.275)
BOARD=(0.7,0.7,99.3,69.3)
DIRS=[(0,1),(0,-1),(1,0),(-1,0),(1,1),(-1,1),(1,-1),(-1,-1)]
GAPS=[0.25,0.45,0.70,1.00,1.40,1.90,2.50,3.20,4.00]

placed=list(pin_boxes)
res=[]
for s in valstr:
    d=s['t']; 
    # find its comp by nearest comp center with matching value? match by string originally at designator pos -> find comp whose old designator string pos == this s pos
    pass
# map value string -> comp: str at same pos as designator string
val2comp={}
for s in valstr:
    cand=sorted(top,key=lambda t:(t['x']-s['x'])**2+(t['y']-s['y'])**2)
    val2comp[s['id']]=cand[0]['d']
print('val->comp',[(next(x['t'] for x in valstr if x['id']==k),v) for k,v in val2comp.items()][:30])

order=sorted(valstr,key=lambda s:-(bodies[val2comp[s['id']]][2]-bodies[val2comp[s['id']]][0])*(bodies[val2comp[s['id']]][3]-bodies[val2comp[s['id']]][1]))
for s in order:
    d=val2comp[s['id']]; text=s['t']; fs=s['fs']; lw=s['lw']; ref=bodies[d]
    cx=(ref[0]+ref[2])/2; cy=(ref[1]+ref[3])/2
    tw=0.62*fs*len(text)+lw; th=fs
    best=None
    for gi,gap in enumerate(GAPS):
        for di,(dx,dy) in enumerate(DIRS):
            L=math.hypot(dx,dy); ux,uy=dx/L,dy/L; t=0.0
            while t<=14.0:
                px,py=cx+ux*t,cy+uy*t
                tb=tbox(px,py,text,fs,lw)
                if ov(tb,ref,gap)==0:
                    cost=0.04*t+0.03*gi
                    if tb[0]<BOARD[0] or tb[1]<BOARD[1] or tb[2]>BOARD[2] or tb[3]>BOARD[3]: cost+=500
                    for r in bot_pads:
                        a=ov(tb,r,0.18)
                        if a>0: cost+=80*a
                    for r in placed:
                        a=ov(tb,r,0.12)
                        if a>0: cost+=80*a
                    for r in top_boxes:
                        a=ov(tb,r,0.10)
                        if a>0: cost+=40*a
                    for r in other_boxes:
                        a=ov(tb,r,0.10)
                        if a>0: cost+=40*a
                    a=ov(tb,MOD,0.10)
                    if a>0: cost+=8*a
                    if best is None or cost<best[0]: best=(cost,px,py,tb,gap,di,t)
                    break
                t+=0.05
    cost,px,py,tb,gap,di,t=best
    placed.append(tb)
    res.append({'d':d,'sid':s['id'],'text':text,'x':round(px,3),'y':round(py,3),'fs':fs,'lw':lw,'cost':round(cost,3),'gap':gap,'dir':DIRS[di],'t':round(t,2)})
    print('  %-4s %-6s (%6.2f,%6.2f) gap%.2f dir%s cost%.2f'%(d,text,px,py,gap,DIRS[di],cost))
plan={'top':top,'top_other':[{'id':s['id'],'t':s['t'],'x':s['x'],'y':s['y'],'fs':s['fs'],'lw':s['lw']} for s in top_other],
      'bot_values':res,'bot_pins':[{'id':s['id'],'t':s['t'],'x':s['x'],'y':s['y'],'fs':s['fs'],'lw':s['lw']} for s in pinstr],
      'bodies':bodies}
json.dump(plan,open('plan4.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
bad=[r for r in res if r['cost']>0.5]
print('conflicts(cost>0.5):',len(bad))
print('max cost',max(r['cost'] for r in res))

# -*- coding: utf-8 -*-
import json, math, sys
import r26, b26

RM = [
 ('VBAT',1,33.40,52.27,33.40,39.70,1.00),
 ('VBAT',1,33.40,39.70,37.50,35.60,1.00),
 ('VBAT_SENSE',1,39.50,34.17,39.50,35.60,0.51),
 ('VBAT_SENSE',1,39.50,34.17,36.66,34.17,0.51),
 ('VBAT_SENSE',1,36.66,34.17,36.53,34.03,0.51),
 ('VBAT_SENSE',1,36.53,34.03,36.53,32.08,0.51),
 ('VBAT_SENSE',1,36.53,32.08,38.21,30.40,0.51),
 ('VBAT_SENSE',1,38.21,30.40,38.50,30.40,0.51),
 ('VBAT_SENSE',1,39.50,33.00,39.50,34.17,0.51),
 ('VBAT_SENSE',1,39.50,35.60,55.02,35.60,0.51),
 ('VBAT_SENSE',2,61.83,42.41,55.02,35.60,0.51),
 ('GND',1,40.50,30.40,38.87,32.03,0.25),
 ('GND',1,38.87,32.03,37.59,32.03,0.25),
 ('GND',1,37.59,32.03,37.50,32.12,0.25),
 ('GND',1,37.50,32.12,37.50,33.00,0.25),
 ('GND',1,40.50,29.40,41.20,28.70,0.25),
 ('GND',1,41.20,28.70,41.20,28.40,0.25),
 ('GND',1,40.50,30.40,40.50,29.40,0.25),
 ('GND',1,40.50,29.40,21.70,29.40,0.25),
 ('GND',1,21.70,29.40,21.00,28.70,0.25),
 ('+5V',1,39.20,25.15,39.20,28.40,0.80),
]
NEW = [
 ('VBAT',1,1.00,[(33.4,52.27),(33.4,40.10)]),
 ('VBAT',1,1.00,[(33.4,40.10),(37.5,36.0)]),
 ('VBAT_SENSE',1,0.51,[(39.5,36.0),(55.02,36.0)]),
 ('VBAT_SENSE',1,0.51,[(39.5,36.0),(39.5,33.2)]),
 ('VBAT_SENSE',1,0.51,[(39.5,33.2),(39.5,32.4),(38.5,31.4),(38.5,30.4)]),
 ('VBAT_SENSE',2,0.51,[(61.83,42.41),(55.02,36.0)]),
 ('GND',1,0.25,[(37.5,33.2),(37.2,33.2),(37.2,29.0)]),
 ('GND',1,0.25,[(21.0,28.7),(21.3,29.0)]),
 ('GND',1,0.25,[(21.3,29.0),(37.2,29.0)]),
 ('GND',1,0.25,[(37.2,29.0),(40.5,29.0)]),
 ('GND',1,0.25,[(40.5,29.0),(40.5,30.4)]),
 ('GND',1,0.25,[(40.5,29.0),(40.5,27.6)]),
 ('+5V',1,0.80,[(38.5,25.15),(38.5,27.6)]),
]
MOVE = [('R7',38.5,36.0,0),('R8',38.5,33.2,180),('C7',39.5,27.6,0)]

d=json.load(open('live_s11.json',encoding='utf-8'))['value']
def near(a,b,t=0.02): return abs(a-b)<=t
rm_ids=[]
used=set()
for spec in RM:
    net,L,x1,y1,x2,y2,w=spec
    found=None
    for l in d['lines']:
        if l['id'] in used: continue
        if l['net']!=net or l['L']!=L: continue
        if not (near(l['x1'],x1) and near(l['y1'],y1) and near(l['x2'],x2) and near(l['y2'],y2)): continue
        found=l; break
    if not found:
        print('NOT FOUND', spec); sys.exit(1)
    used.add(found['id']); rm_ids.append(found['id'])
print('rm lines',len(rm_ids))

# build modified geometry state
routes=[]
for l in d['lines']:
    if l['id'] in used: continue
    routes.append({'net':l['net'],'L':l['L'],'w':l['w'],'pts':[(l['x1'],l['y1']),(l['x2'],l['y2'])],'name':l['id']})
for net,L,w,pts in NEW:
    routes.append({'net':net,'L':L,'w':w,'pts':pts,'name':'new'})
vias=[]
for v in d['vias']:
    if near(v['x'],55.02) and near(v['y'],35.60):
        print('drop via',v['id'],v['net'],v['x'],v['y']); continue
    vias.append({'net':v['net'],'x':v['x'],'y':v['y'],'d':v['d'],'drill':v['drill']})
vias.append({'net':'VBAT_SENSE','x':55.02,'y':36.0,'d':0.6096,'drill':0.30})
# placement checks on new POS
pads,iss = b26.check_placement()
print('placement issues', len(iss))
for s in iss: print('  P',s)
errs,miss = r26.check(routes, vias, pads=pads, verbose=True)
print('check done errs',len(errs),'miss',len(miss))
json.dump({'rmLines':rm_ids,'new':NEW,'move':MOVE,'viaNew':{'net':'VBAT_SENSE','x':55.02,'y':36.0,'d':0.6096,'drill':0.30}}, open('ops27.json','w'), ensure_ascii=False)

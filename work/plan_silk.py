import json,math
G=json.load(open('FINAL12.json',encoding='utf-8'))
W,F=0.74,0.60   # char width factor, font size mm
H=0.60
def box(x,y,text,fs=0.6,rot=0,factor=0.74):
    n=len(text); w=n*fs*factor; h=fs
    if rot in (90,270): w,h=h,w
    return (x-w/2,y-h/2,x+w/2,y+h/2)
def padbox(p):
    sh=p['pad']; t=sh[0]
    if t=='RECT':
        w=sh[1]/39.3700787; h=sh[2]/39.3700787
    else:
        w=max(sh[1], sh[2]/39.3700787); h=w
        if t=='OVAL': h=sh[2]/39.3700787
    return (p['x']-w/2,p['y']-h/2,p['x']+w/2,p['y']+h/2)
def ov(a,b,pad=0.0):
    return not (a[2]+pad<=b[0] or b[2]+pad<=a[0] or a[3]+pad<=b[1] or b[3]+pad<=a[1])
# obstacles
obst=[]
for p in G['pads']:
    b=padbox(p); obst.append(('pad',p['n'],b))
for v in G['vias']:
    r=0.35; obst.append(('via','',(v['x']-r,v['y']-r,v['x']+r,v['y']+r)))
for s in G['strs']:
    if s['L']!=3: continue
    b=box(s['x'],s['y'],s['t'],max(s['fs'],0.55),s.get('rot',0),factor=0.72)
    # pad slightly
    b=(b[0]-0.15,b[1]-0.15,b[2]+0.15,b[3]+0.15)
    obst.append(('str',s['t'],b))
for c in G['comps']:
    for a in c['attrs']:
        if a['key']=='Designator' and a['vv']:
            b=box(a['x'],a['y'],a['val'],a['fs'],a.get('rot',0),factor=0.72)
            b=(b[0]-0.15,b[1]-0.15,b[2]+0.15,b[3]+0.15)
            obst.append(('des',a['val'],b))
# bodies
BODY={}
for c in G['comps']:
    d=c['d']; fp=c['fp']; x,y=c['x'],c['y']
    if fp=='C0402' or fp=='R0402':
        BODY[d]=(x-0.95,y-0.42,x+0.95,y+0.42)
    elif fp=='C0805' or fp=='R0805':
        BODY[d]=(x-1.65,y-0.8,x+1.65,y+0.8)
BODY.update({
 'C22':(68.9,2.4,73.1,6.6),'C25':(12.1,29.65,16.35,33.85),
 'D1':(9.9,36.6,15.5,39.5),'D2':(91.35,55.8,96.6,61.05),
 'J1':(4.2,36.1,8.5,40.1),'J3':(90.2,41.2,97.8,49.0),
 'SW1':(0.9,17.6,11.8,33.2),'SW2':(37.8,4.0,51.1,17.3),'SW3':(52.7,16.1,59.1,22.5),
 'U1':(45.5,41.0,68.8,60.8),'U2':(73.8,32.0,86.2,44.2),'U3':(73.8,7.8,92.0,28.0),
 'U4':(28.8,55.0,47.2,68.5),'U5':(4.2,40.2,28.8,56.0),'U6':(12.8,12.2,35.5,30.3),
 'U7':(70.3,58.9,89.7,65.5),
})
for d,b in BODY.items():
    if d in [c['d'] for c in G['comps']]:
        obst.append(('body',d,b))
# proposed placements: (id,text,x,y,rot)
labels=[]
vals={'C1':'1uF','C2':'1uF','C3':'100nF','C4':'100nF','C5':'100nF','C6':'10uF','C7':'10uF','C8':'100nF',
 'C18':'100nF','C19':'100nF','C20':'100nF','C21':'100nF','C22':'100uF','C23':'100nF','C24':'100nF','C25':'100uF','C26':'100nF',
 'R1':'10kΩ','R2':'10kΩ','R3':'330Ω','R4':'10kΩ','R5':'10kΩ','R6':'10kΩ','R7':'100kΩ','R8':'100kΩ','R9':'10kΩ','R10':'10kΩ'}
def add(id,t,x,y,rot=0,fs=0.6): labels.append({'id':id,'t':t,'x':x,'y':y,'rot':rot,'fs':fs})
# values initial
init=[
('C1','1uF',92.0,40.64),('C2','1uF',90.17,34.5),('C3','100nF',71.12,53.55),('C4','100nF',71.12,49.75),
('C5','100nF',92.4,6.4),('C6','10uF',40.64,26.8),('C7','10uF',40.64,21.2),('C8','100nF',83.7,6.1),
('C18','100nF',52.07,5.2),('C19','100nF',57.15,5.2),('C20','100nF',62.23,5.2),('C21','100nF',41.91,37.65),
('C22','100uF',67.5,4.5),('C23','100nF',89.5,68.8),('C24','100nF',97.6,53.4),('C25','100uF',18.2,31.75),('C26','100nF',35.45,67.65),
('R1','10kΩ',71.12,45.55),('R2','10kΩ',71.12,41.75),('R3','330Ω',87.63,52.95),('R4','10kΩ',54.61,11.4),
('R5','10kΩ',59.69,11.4),('R6','10kΩ',64.77,11.4),('R7','100kΩ',38.1,39.25),('R8','100kΩ',38.1,35.35),
('R9','10kΩ',95,10.9),('R10','10kΩ',95,14.95),
]
for id,t,x,y in init: add(id,t,x,y)
# polarity marks
add('C22+','+',68.85,3.05,fs=0.7); add('C22-','-',73.15,3.05,fs=0.7)
add('C25+','+',11.85,31.75,fs=0.7); add('C25-','-',16.65,31.75,fs=0.7)
add('D1K','K',10.3,39.8,fs=0.6); add('D1A','A',15.1,39.8,fs=0.6)
add('D2+','+',96.55,54.35,fs=0.7); add('D2-','-',91.53,61.45,fs=0.7)
if __name__=='__main__':
    for L in labels:
        b=box(L['x'],L['y'],L['t'],L['fs'],L['rot'])
        if b[0]<0.4 or b[2]>99.6 or b[1]<0.4 or b[3]>69.6:
            print('EDGE',L['id'],L['t'],[round(v,2) for v in b])
        cols=[]
        for typ,name,ob in obst:
            if ov(b,ob,0.08): cols.append((typ,name,[round(v,1) for v in ob]))
        if cols: print('HIT',L['id'],L['t'],'@',L['x'],L['y'],'box',[round(v,2) for v in b],'->',cols[:5])
    # labels mutual overlap
    for i in range(len(labels)):
        for j in range(i+1,len(labels)):
            a=box(labels[i]['x'],labels[i]['y'],labels[i]['t'],labels[i]['fs'],labels[i]['rot'])
            b=box(labels[j]['x'],labels[j]['y'],labels[j]['t'],labels[j]['fs'],labels[j]['rot'])
            if ov(a,b,0.08): print('OVERLAP',labels[i]['id'],labels[j]['id'])
    print('total labels',len(labels))

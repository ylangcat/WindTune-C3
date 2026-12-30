# -*- coding: utf-8 -*-
import json, math, sys
import r26, b26
d=json.load(open('live_s11.json',encoding='utf-8'))['value']
# find ids to remove by geometry
def find_line(net,L,x1,y1,x2,y2,w=None):
    hits=[]
    for l in d['lines']:
        if l['net']==net and l['L']==L: pass
        else:
            # net in dump lines?
            pass
    # dump lines has no net? check
    return hits

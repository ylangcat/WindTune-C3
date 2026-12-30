# -*- coding: utf-8 -*-
import json, b26
live = json.load(open('live_now.json'))['value']
POS = b26.POS
del_comps = b26.CAPS0805 + ['U4']
new_caps = []
for d in b26.CAPS0805:
    x, y, r = POS[d]
    ns = [p['net'] for p in sorted(b26.LOCAL[d], key=lambda p: p['n'])]
    new_caps.append({'d': d, 'x': x, 'y': y, 'rot': r, 'nets': {'1': ns[0], '2': ns[1]}})
x, y, r = POS['U4']
new_u4 = {'d': 'U4', 'x': x, 'y': y, 'rot': r, 'nets': {'1': 'GND', '2': '+3V3', '3': 'SCL', '4': 'SDA'}}
moves = [{'id': c['id'], 'd': c['d'], 'x': round(POS[c['d']][0], 3), 'y': round(POS[c['d']][1], 3), 'rot': POS[c['d']][2]}
         for c in live['comps'] if c['d'] not in del_comps]
assert len(moves) == 28 and len(del_comps) == 12
jpads = [p['id'] for p in live['pads'] if (p['net'] or '').startswith('SPK') and 33 < p['y'] < 35]
assert len(jpads) == 4
ops = {'moves': moves, 'delComps': del_comps, 'newCaps': new_caps, 'newU4': new_u4, 'jpadIds': jpads,
       'sysLib': '0819f05c4eef4c71ace90d822a990e87',
       'capDev': 'aa6f916383374785be390c4ddc7bf610', 'u4Dev': '4487ccc3214b48468e87d407f24a3054'}
js = r'''
const ops = __OPS__;
const M = 39.3700787;
const out = {steps: []};
const sysLib = ops.sysLib;
async function safe(name, fn){ try{ const r = await fn(); out.steps.push(name+':ok'); return r; }catch(e){ out.steps.push(name+':ERR '+String(e).slice(0,200)); return null; } }
// 1) clear strings / vias / lines
let strs = await eda.pcb_PrimitiveString.getAll() || [];
if (strs.length) await safe('delStrings', ()=>eda.pcb_PrimitiveString.delete(strs.map(s=>s.primitiveId)));
let vias = await eda.pcb_PrimitiveVia.getAll() || [];
if (vias.length) await safe('delVias', ()=>eda.pcb_PrimitiveVia.delete(vias.map(v=>v.primitiveId)));
let lines = await eda.pcb_PrimitiveLine.getAll() || [];
if (lines.length) await safe('delLines', ()=>eda.pcb_PrimitiveLine.delete(lines.map(l=>l.primitiveId)));
// 2) delete J2 orphan pads
await safe('delJ2pads', ()=>eda.pcb_PrimitivePad.delete(ops.jpadIds));
// 3) delete replaced comps
let comps = await eda.pcb_PrimitiveComponent.getAll() || [];
const delIds = comps.filter(c=>ops.delComps.includes(c.designator)).map(c=>c.primitiveId);
await safe('delComps', ()=>eda.pcb_PrimitiveComponent.delete(delIds));
// 4) move kept comps
let moved = 0, moveErr = [];
for (const m of ops.moves){
  try { await eda.pcb_PrimitiveComponent.modify(m.id, {x: m.x*M, y: m.y*M, rotation: m.rot}); moved++; }
  catch(e){ moveErr.push(m.d+':'+String(e).slice(0,80)); }
}
out.steps.push('moved:'+moved+'/'+ops.moves.length+' errs:'+moveErr.join('|'));
// 5) create new comps
async function place(devUuid, x, y, rot, des, nets){
  const c = await eda.pcb_PrimitiveComponent.create({libraryUuid: sysLib, uuid: devUuid}, 1, x*M, y*M, rot||0, false);
  const id = c.primitiveId || (c.getState_PrimitiveId && c.getState_PrimitiveId());
  let pins = [];
  try { pins = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(id) || []; } catch(e){ out.steps.push('pinsERR '+des+' '+String(e).slice(0,100)); }
  for (const p of pins){
    const nn = nets[String(p.padNumber)];
    if (nn) { try { await eda.pcb_PrimitivePad.modify(p.primitiveId, {net: nn}); } catch(e){ out.steps.push('netERR '+des+'.'+p.padNumber+' '+String(e).slice(0,80)); } }
  }
  // designator attribute
  let attrs = (await eda.pcb_PrimitiveAttribute.getAll() || []).filter(a=>a.parentPrimitiveId===id);
  const da = attrs.find(a=>a.key==='Designator');
  if (da){
    try { await eda.pcb_PrimitiveAttribute.modify(da.primitiveId, {value: des, x: x*M, y: (y+1.55)*M, fontSize: 0.7*M, lineWidth: 0.1*M}); } catch(e){ out.steps.push('desERR '+des+' '+String(e).slice(0,100)); }
  }
  try { await eda.pcb_PrimitiveComponent.modify(id, {designator: des}); } catch(e){ out.steps.push('cdesERR '+des+' '+String(e).slice(0,80)); }
  return {id, pins: pins.map(p=>p.padNumber+':'+p.net)};
}
out.newIds = {};
for (const nc of ops.newCaps){
  try { const r = await place(ops.capDev, nc.x, nc.y, nc.rot, nc.d, nc.nets); out.newIds[nc.d] = r.id; }
  catch(e){ out.steps.push('newCapERR '+nc.d+' '+String(e).slice(0,150)); }
}
try { const r = await place(ops.u4Dev, ops.newU4.x, ops.newU4.y, ops.newU4.rot, 'U4', ops.newU4.nets); out.newIds['U4'] = r.id; out.u4 = r; }
catch(e){ out.steps.push('newU4ERR '+String(e).slice(0,150)); }
out.saved = await safe('save', ()=>eda.pcb_EditorControl.save() || eda.dmt_EditorControl.save());
let c2 = await eda.pcb_PrimitiveComponent.getAll() || [];
out.counts = {comps: c2.length, pads: (await eda.pcb_PrimitivePad.getAll()||[]).length, lines: (await eda.pcb_PrimitiveLine.getAll()||[]).length, vias: (await eda.pcb_PrimitiveVia.getAll()||[]).length, strs: (await eda.pcb_PrimitiveString.getAll()||[]).length};
return out;
'''
js = js.replace('__OPS__', json.dumps(ops, ensure_ascii=False))
open('APPLY1.js', 'w', encoding='utf-8').write(js)
print('wrote APPLY1.js', len(js))

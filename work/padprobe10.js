const U=39.3700787, mm=v=>+(v/U).toFixed(3);
const comps=await eda.pcb_PrimitiveComponent.getAll();
const own=comps.map(c=>({id:c.primitiveId,d:c.designator})).sort((a,b)=>b.id.length-a.id.length);
const dc=pid=>{for(const c of own){if((pid||'').indexOf(c.id)===0)return c.d;}return '?';};
const all=await eda.pcb_PrimitivePad.getAll();
const stat={};
for(const p of all){
  if(p.layer!==12) continue;
  const d=dc(p.primitiveId||p.componentId||'');
  const pad=p.pad;
  const key=d;
  stat[key]=stat[key]||{n:0,padIsArray:Array.isArray(pad),sample:null,pads:[]};
  stat[key].n++;
  stat[key].padIsArray=Array.isArray(pad);
  const s=JSON.stringify(pad);
  stat[key].pads.push(s);
}
const one=all.find(p=>p.layer===12);
const probe={padType:one.padType, specialPad:one.specialPad, metallization:one.metallization,
  padRaw:one.pad, padJSON:JSON.stringify(one.pad), holeRaw:one.hole, holeJSON:JSON.stringify(one.hole),
  isArray:Array.isArray(one.pad), ctor:one.pad&&one.pad.constructor&&one.pad.constructor.name};
const uniq={};
for(const k in stat){
  const set={}; for(const s of stat[k].pads) set[s]=(set[s]||0)+1;
  uniq[k]={n:stat[k].n, values:set};
}
return {probe, byComp:uniq};

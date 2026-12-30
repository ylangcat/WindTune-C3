const M=39.3700787;
const NEW={'C18':[53.82,6.35], 'D1':[12.70,36.59], 'SW2':[44.45,4.30]};
const log=[], err=[];
const all=await eda.pcb_PrimitiveString.getAll();
for(const s of all){
  if(s.layer!==3) continue;
  const t=NEW[s.text]; if(!t) continue;
  try{ await eda.pcb_PrimitiveString.modify(s.primitiveId,{x:t[0]*M, y:t[1]*M});
       log.push(s.text+' -> '+t.join(',')); }
  catch(e){ err.push(s.text+' '+String(e).slice(0,90)); }
  await new Promise(z=>setTimeout(z,200));
}
await new Promise(z=>setTimeout(z,300));
const chk=(await eda.pcb_PrimitiveString.getAll()).filter(s=>s.layer===3 && NEW[s.text]);
return {log,err,chk:chk.map(s=>({t:s.text,x:+(s.x/M).toFixed(3),y:+(s.y/M).toFixed(3)}))};

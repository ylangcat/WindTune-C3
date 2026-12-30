const PCB='5a0ce3175f7b723a', SCH='e98faaf326b0ff2a';
// 1) 原理图网表
await eda.dmt_EditorControl.openDocument(SCH);
await eda.dmt_EditorControl.waitForDocumentReady(SCH,30000);
await new Promise(r=>setTimeout(r,500));
const txt=String(await eda.sch_Netlist.getNetlist('Protel2'));
const sch={}; // net -> [D.P]
const lines=txt.split(/\r?\n/); let cur=null, expectName=false;
for(const raw of lines){
  const ln=raw.trim();
  if(ln==='('){ expectName=true; cur=null; continue; }
  if(ln===')'){ cur=null; continue; }
  if(expectName){ if(ln!==''){ cur=ln; sch[cur]=[]; expectName=false; } continue; }
  if(cur){
    const m=ln.match(/^([A-Z]{1,3}\d+)-([0-9A-Za-z]+)\s/);
    if(m){ sch[cur].push(m[1]+'.'+m[2]); }
  }
}
// 2) PCB 焊盘
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,400));
const comps=await eda.pcb_PrimitiveComponent.getAll();
const pads=await eda.pcb_PrimitivePad.getAll();
const own=comps.map(c=>({id:c.primitiveId,d:c.designator})).sort((a,b)=>b.id.length-a.id.length);
const dc=pid=>{ for(const c of own){ if(pid.indexOf(c.id)===0) return c.d; } return null; };
const pcb={}; // D.P -> net
for(const p of pads){ const d=dc(p.primitiveId); if(d){ pcb[d+'.'+String(p.padNumber)]=p.net||''; } }
// 3) 比对（仅比较 PCB 上有元件对象的网络/脚）
const dset=new Set(comps.map(c=>c.designator));
let nets=0, pins=0; const diffs=[], pending=[];
for(const [net,ps] of Object.entries(sch)){
  const inPcb=ps.filter(x=>dset.has(x.split('.')[0]));
  if(!inPcb.length) continue;
  nets++; 
  for(const x of inPcb){
    pins++;
    if(!(x in pcb)){ pending.push(x+' 缺焊盘'); continue; }
    const got=pcb[x]||'(NC)';
    if(got!==net) diffs.push(x+' 原理图='+net+' PCB='+got);
  }
}
// PCB 有而原理图无的焊盘
for(const [x,net] of Object.entries(pcb)){ if(net && !Object.values(sch).some(a=>a.includes(x))) diffs.push(x+' PCB='+net+' 原理图无'); }
const netsTotal=Object.keys(sch).length, pinsTotal=Object.values(sch).reduce((a,b)=>a+b.length,0);
return {schNets:nets, schPins:pins, netsTotal, pinsTotal, pcbComps:comps.length, pcbPads:pads.length, diffs, pending};

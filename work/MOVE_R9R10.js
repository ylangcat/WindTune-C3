const PCB='5a0ce3175f7b723a'; const M=39.3700787; const log=[];
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,400));
// 1) delete old PAM_L/PAM_R/MONO segments
const delIds=['6ae0ccdf645570b9','633920b96e9dc472','f3c0253c2da08c1e','0be26262162c9192','65305ef14a479324','8171e1692a760726','f0330702a5609837'];
try{ const r=await eda.pcb_PrimitiveLine.delete(delIds); log.push('delLines '+JSON.stringify(r).slice(0,100)); }catch(e){ log.push('delErr '+String(e).slice(0,160)); }
await new Promise(r=>setTimeout(r,300));
// 2) move R9 / R10 next to C1 / C2
for(const [id,nx,ny,nm] of [['acdd594c5332cf67',93.40,35.90,'R9'],['65baa3ace5f9d884',93.40,38.90,'R10']]){
  try{ await eda.pcb_PrimitiveComponent.modify(id,{x:nx*M,y:ny*M,rotation:0}); log.push('moved '+nm); }catch(e){ log.push(nm+' ERR '+String(e).slice(0,160)); }
  await new Promise(r=>setTimeout(r,250));
}
// 3) new traces
const segs=[['PAM_L',1,90.30,35.90,92.40,35.90,0.25],
            ['PAM_R',1,90.30,38.90,92.40,38.90,0.25],
            ['MONO',1,94.40,35.90,94.40,38.90,0.25],
            ['MONO',1,94.40,35.90,94.40,11.98,0.25],
            ['MONO',1,94.40,11.98,97.30,9.08,0.25]];
for(const s of segs){
  try{ await eda.pcb_PrimitiveLine.create(s[0],s[1],s[2]*M,s[3]*M,s[4]*M,s[5]*M,s[6]*M,false); log.push('seg '+s[0]+' ok'); }
  catch(e){ log.push('seg '+s[0]+' ERR '+String(e).slice(0,130)); }
  await new Promise(r=>setTimeout(r,130));
}
// 4) silk strings
const strs=[['cb8879bebe2242f1',90.40,37.00,'1uF-C1'],['9359223024baced0',90.40,40.10,'1uF-C2'],
            ['dfb8170f3178a32a',95.45,34.95,'10k-R9'],['362631f9f3815059',95.45,37.95,'10k-R10']];
for(const [id,x,y,nm] of strs){
  try{ const r=await eda.pcb_PrimitiveString.modify(id,{x:x*M,y:y*M}); log.push('str '+nm+' '+JSON.stringify(r).slice(0,60)); }
  catch(e){ log.push('str '+nm+' ERR '+String(e).slice(0,130)); }
  await new Promise(r=>setTimeout(r,130));
}
// 5) designators
for(const [id,x,y,nm] of [['acdd594c5332cf67e2',95.45,36.55,'R9-des'],['65baa3ace5f9d884e2',95.45,39.55,'R10-des']]){
  try{ const r=await eda.pcb_PrimitiveAttribute.modify(id,{x:x*M,y:y*M}); log.push('attr '+nm+' '+JSON.stringify(r).slice(0,60)); }
  catch(e){ log.push('attr '+nm+' ERR '+String(e).slice(0,130)); }
  await new Promise(r=>setTimeout(r,130));
}
await new Promise(r=>setTimeout(r,500));
// 6) rebuild pours
let rb=null,rbe=null;
try{ rb=(await eda.pcb_PrimitivePour.rebuildAllCopperRegions()).length; }catch(e){ rbe=String(e).slice(0,150); }
await new Promise(r=>setTimeout(r,3000));
// 7) DRC + save
let drc=await eda.pcb_Drc.checkDetailed({includeGroups:true});
let sv=null; try{ sv=await eda.pcb_Document.save(); }catch(e){ sv='ERR '+String(e).slice(0,100); }
await new Promise(r=>setTimeout(r,500));
// 8) readback
const comps=await eda.pcb_PrimitiveComponent.getAll();
const read={};
for(const c of comps){ if(['R9','R10','C1','C2','C22'].includes(c.designator)){ const pins=await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId)||[]; read[c.designator]={x:+(c.x/M).toFixed(2),y:+(c.y/M).toFixed(2),rot:c.rotation,pins:pins.map(p=>p.padNumber+':'+p.net+'@'+ (p.x/M).toFixed(2)+','+(p.y/M).toFixed(2))}; } }
const lines=(await eda.pcb_PrimitiveLine.getAll()).filter(l=>['PAM_L','PAM_R','MONO'].includes(l.net)).map(l=>l.net+':('+(l.startX/M).toFixed(2)+','+(l.startY/M).toFixed(2)+')->('+(l.endX/M).toFixed(2)+','+(l.endY/M).toFixed(2)+') w'+(l.lineWidth/M).toFixed(2));
const objs=(await eda.pcb_PrimitiveObject.getAll()).length;
return {log,rb,rbe,drcTotal:drc.totalCount,groups:(drc.groups||[]).map(g=>({n:g.name,c:g.count})),saved:sv,read,lines,objs};

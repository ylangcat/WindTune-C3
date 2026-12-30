const PCB='5a0ce3175f7b723a'; const M=39.3700787; const log=[];
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,300));
for(const id of ['15597872d7a4b1d4','0307c64a4b73bde9']){
  try{ const r=await eda.pcb_PrimitiveLine.delete([id]); log.push(id+' -> '+JSON.stringify(r)); }catch(e){ log.push(id+' ERR '+String(e).slice(0,120)); }
  await new Promise(r=>setTimeout(r,200));
}
await new Promise(r=>setTimeout(r,300));
const ls=await eda.pcb_PrimitiveLine.getAll();
const zeroMono=ls.filter(l=>l.net==='MONO'&&Math.hypot(l.startX-l.endX,l.startY-l.endY)<0.02).length;
let drc=await eda.pcb_Drc.checkDetailed({includeGroups:true});
let sv=await eda.pcb_Document.save();
return {log,total:ls.length,zeroMono,drcTotal:drc.totalCount,groups:(drc.groups||[]).map(g=>({n:g.name,c:g.count})),saved:sv};

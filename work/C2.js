const PCB='5a0ce3175f7b723a';
await eda.pcb_Document.save();
await eda.dmt_EditorControl.closeDocument(PCB);
await new Promise(r=>setTimeout(r,2200));
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,7000));
try{ await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); }catch(e){}
await new Promise(r=>setTimeout(r,13000));
await eda.pcb_Document.save();
const d=await eda.pcb_Drc.checkDetailed({});
const U=39.3700787, mm=v=>+(v/U).toFixed(2);
const idx={};
for(const p of await eda.pcb_PrimitivePad.getAll()) idx[p.primitiveId]='焊盘 n'+p.padNumber+' '+p.net;
for(const l of await eda.pcb_PrimitiveLine.getAll()) idx[l.primitiveId]='线 '+l.net+' L'+l.layer+' ('+mm(l.startX)+','+mm(l.startY)+')->('+mm(l.endX)+','+mm(l.endY)+')';
for(const v of await eda.pcb_PrimitiveVia.getAll()) idx[v.primitiveId]='孔 '+v.net+' ('+mm(v.x)+','+mm(v.y)+')';
return {drc:d.totalCount, list:(d.violations||[]).map(x=>({e:x.errorType,r:x.ruleName,x:mm(x.position.x),y:mm(x.position.y),d1:idx[x.obj1]||x.obj1Type,d2:idx[x.obj2]||x.obj2Type}))};

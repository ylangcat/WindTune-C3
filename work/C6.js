const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.closeDocument(PCB);
await new Promise(r=>setTimeout(r,2000));
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,5000));
const U=39.3700787, mm=v=>+(v/U).toFixed(3);
const ps=(await eda.pcb_PrimitivePad.getAll()).filter(p=>(p.primitiveId||'').indexOf('bf26f3e942faeb8d')===0);
const c=(await eda.pcb_PrimitiveComponent.getAll()).find(x=>x.designator==='U3');
const d=await eda.pcb_Drc.checkDetailed({});
return {pad1:ps.filter(p=>String(p.padNumber)==='1').map(p=>({x:mm(p.x),y:mm(p.y)})), n:ps.length,
  fp:c&&c.footprint, comp:c&&{x:mm(c.x),y:mm(c.y)}, drc:d.totalCount};

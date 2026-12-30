const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,900));
const M = 39.3700787;
const comps = await eda.pcb_PrimitiveComponent.getAll();
const lines = await eda.pcb_PrimitiveLine.getAll();
const d2 = comps.find(c=>c.designator==='D2');
// 每个 D2 焊盘：同网络的线端点是否落在焊盘上
const ends = [];
for (const l of lines) { ends.push([l.startX,l.startY,l.net]); ends.push([l.endX,l.endY,l.net]); }
const pads = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(d2.primitiveId);
const tol = 0.15*M;
const report = pads.map(p=>{
  const same = ends.filter(([x,y,n])=>n===p.net && Math.abs(x-p.x)<tol && Math.abs(y-p.y)<tol).length;
  const other = ends.filter(([x,y,n])=>n!==p.net && n && Math.abs(x-p.x)<tol+0.2*M && Math.abs(y-p.y)<tol+0.2*M).map(([x,y,n])=>n);
  return { pad:String(p.padNumber), net:p.net||'-', sameNetEnds:same, foreignNearby:other };
});
let drc=null, drcErr=null;
try { drc = await eda.pcb_Drc.check(false,false,false); } catch(e){ drcErr=String(e).slice(0,200); }
return { report, drc, drcErr };

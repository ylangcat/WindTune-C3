const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
const M = 39.3700787; // mm -> mil
const W = 100*M, H = 70*M;
const log = [];
let r = null, e = null;
try {
  r = await eda.pcb_PrimitivePolyline.create({
    net: '', layer: 11, lineWidth: 5,
    polygon: { points: [[0,0],[W,0],[W,H],[0,H]] }
  });
} catch(err) { e = String(err); }
log.push({ outline: r ? true : false, e });

// 放置：单位 mm（从板左上角往下量），转 mil
const P = {
  U5:[16,52], J1:[7,36], SW1:[27,40], U6:[24,10],
  U1:[50,46], U7:[48,30], U4:[70,56],
  U2:[86,36], U3:[80,10], SW2:[52,4], D2:[93,62], TP1:[97,44],
  R1:[79,44], R2:[79,40], R3:[60,38],
  R4:[44,8], R5:[48,8], R6:[58,4],
  R7:[30,50], R8:[30,46],
  C1:[72,30], C2:[72,26],
  C3:[79,52], C4:[66,50],
  C5:[60,50], C6:[36,42], C7:[36,46], C8:[72,16],
  C18:[42,12], C19:[46,6], C20:[62,8],
  C21:[34,46], C22:[68,20], C23:[42,32], C24:[88,58]
};
const comps = await eda.pcb_PrimitiveComponent.getAll();
const errs = [];
for (const c of comps) {
  const p = P[c.designator];
  if (!p) { errs.push({d:c.designator, note:'no position'}); continue; }
  try {
    const rr = await eda.pcb_PrimitiveComponent.modify(c.primitiveId, { x: p[0]*M, y: p[1]*M });
    if (rr === false) errs.push({ d:c.designator, failed:true });
  } catch(err) { errs.push({ d:c.designator, err:String(err) }); }
}
await eda.pcb_Document.save().catch(()=>{});
await new Promise(x=>setTimeout(x,1500));
const after = await eda.pcb_PrimitiveComponent.getAll();
return { log, errs, placed: after.map(c=>({d:c.designator, x:Math.round(c.x/M*10)/10, y:Math.round(c.y/M*10)/10})) };

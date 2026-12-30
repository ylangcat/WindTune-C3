const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,400));
const flat=[118, 0, "L", 3829, 0, 3839, 2, 3849, 4, 3859, 7, 3869, 11, 3878, 16, 3887, 21, 3895, 28, 3902, 35, 3909, 42, 3916, 50, 3921, 59, 3926, 68, 3930, 78, 3933, 88, 3935, 98, 3937, 108, 3937, 118, 3937, 2648, 3935, 2658, 3933, 2668, 3930, 2678, 3926, 2688, 3921, 2697, 3916, 2706, 3909, 2714, 3902, 2721, 3895, 2728, 3887, 2735, 3878, 2740, 3869, 2745, 3859, 2749, 3849, 2752, 3839, 2754, 3829, 2755, 3819, 2756, 108, 2755, 98, 2754, 88, 2752, 78, 2749, 68, 2745, 59, 2740, 50, 2735, 42, 2728, 35, 2721, 28, 2714, 21, 2706, 16, 2697, 11, 2688, 7, 2678, 4, 2668, 2, 2658, 0, 2648, 0, 2638, 0, 108, 2, 98, 4, 88, 7, 78, 11, 68, 16, 59, 21, 50, 28, 42, 35, 35, 42, 28, 50, 21, 59, 16, 68, 11, 78, 7, 88, 4, 98, 2, 108, 0, 118, 0];
const out={};
const pl=await eda.pcb_PrimitivePolyline.getAll();
const p=pl.find(q=>q.layer===11);
try{
  const poly=await eda.pcb_MathPolygon.createPolygon(flat);
  out.polySrcLen=poly.getSource().length;
  await eda.pcb_PrimitivePolyline.modify(p.primitiveId,{polygon:poly});
  await new Promise(r=>setTimeout(r,600));
  const pl2=await eda.pcb_PrimitivePolyline.getAll();
  const p2=pl2.find(q=>q.layer===11);
  out.afterLen=p2.polygon.polygon.length;
  out.head=p2.polygon.polygon.slice(0,10);
  out.ids=pl2.map(q=>[q.primitiveId,q.layer,q.polygon.polygon.length]);
}catch(e){ out.err=String(e).slice(0,300); }
return out;

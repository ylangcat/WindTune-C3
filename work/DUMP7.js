const PCB='5a0ce3175f7b723a'; const M=39.3700787;
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,400));
const props=o=>{const r={};for(const k of Object.keys(o)){if(k.startsWith('_')||k==='async')continue;const v=o[k];if(typeof v!=='function'&&(v===null||typeof v!=='object'))r[k]=v;}return r;};
const comps=[];
for(const c of await eda.pcb_PrimitiveComponent.getAll()){
  const cc=props(c); let pins=[];
  try{ pins=(await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(cc.primitiveId)).map(p=>({id:p.primitiveId,n:p.padNumber,net:p.net,x:p.x,y:p.y,rot:p.rotation,pad:p.pad,hole:p.hole,layer:p.layer})); }catch(e){}
  comps.push({id:cc.primitiveId,d:cc.designator,x:cc.x,y:cc.y,rot:cc.rotation,layer:cc.layer,name:cc.name,value:cc.value||'',pins});
}
const attrs=(await eda.pcb_PrimitiveAttribute.getAll()||[]).map(a=>({id:a.primitiveId,parent:a.parentPrimitiveId,key:a.key,x:a.x,y:a.y,fs:a.fontSize,lw:a.lineWidth,text:a.value||a.text||''}));
const pads=(await eda.pcb_PrimitivePad.getAll()).map(p=>({id:p.primitiveId,n:p.padNumber,net:p.net,x:p.x,y:p.y,rot:p.rotation,pad:p.pad,hole:p.hole,layer:p.layer}));
const lines=(await eda.pcb_PrimitiveLine.getAll()).map(l=>{const p=props(l);return {id:p.primitiveId,net:p.net,layer:p.layer,x1:p.startX,y1:p.startY,x2:p.endX,y2:p.endY,w:p.lineWidth};});
const vias=(await eda.pcb_PrimitiveVia.getAll()).map(v=>({id:v.primitiveId,net:v.net,x:v.x,y:v.y,d:v.diameter,hole:v.holeDiameter}));
const pours=(await eda.pcb_PrimitivePour.getAll()).length;
const objs=(await eda.pcb_PrimitiveObject.getAll()).map(o=>({id:o.primitiveId,L:o.layer,x:o.topLeftX,y:o.topLeftY,w:o.width,h:o.height,mir:o.mirror,rot:o.rotation,fn:o.fileName||''}));
const strs=(await eda.pcb_PrimitiveString.getAll()).map(s=>({id:s.primitiveId,t:s.text,x:s.x,y:s.y,L:s.layer,fs:s.fontSize,rot:s.rotation}));
let drc=await eda.pcb_Drc.checkDetailed({includeGroups:true});
return {comps,attrs,pads,lines,vias,pours,objs,strs,drcTotal:drc.totalCount,groups:(drc.groups||[]).map(g=>({n:g.name,c:g.count}))};

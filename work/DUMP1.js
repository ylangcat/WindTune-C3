const PCB='5a0ce3175f7b723a'; const M=39.3700787;
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,500));
const comps=await eda.pcb_PrimitiveComponent.getAll();
const pads=await eda.pcb_PrimitivePad.getAll();
const lines=await eda.pcb_PrimitiveLine.getAll();
const vias=await eda.pcb_PrimitiveVia.getAll();
const pours=await eda.pcb_PrimitivePour.getAll();
const regs=await eda.pcb_PrimitiveRegion.getAll();
const strs=await eda.pcb_PrimitiveString.getAll();
const objs=await eda.pcb_PrimitiveObject.getAll();
const out={
 comps:comps.map(c=>({d:c.designator,x:c.x,y:c.y,rot:c.rotation,layer:c.layer,id:c.primitiveId})),
 pads:pads.map(p=>({id:p.primitiveId,comp:p.component||p.componentDesignator||null,d:p.designator||null,n:p.number!=null?p.number:p.netPadNumber,net:p.net,x:p.x,y:p.y,shape:p.shape,w:p.width,h:p.height,rot:p.rotation,hole:p.holeRadius||p.holeSize||0,layer:p.layer})),
 lines:lines.map(l=>({id:l.primitiveId,net:l.net,layer:l.layer,x1:l.x1,y1:l.y1,x2:l.x2,y2:l.y2,w:l.width})),
 vias:vias.map(v=>({id:v.primitiveId,net:v.net,x:v.x,y:v.y,d:v.diameter,hole:v.holeDiameter})),
 pours:pours.map(p=>({id:p.primitiveId,net:p.net,layer:p.layer,poly:p.complexPolygon?.polygon||p.polygon})),
 regs:regs.map(r=>({id:r.primitiveId,layer:r.layer,rule:r.rule,poly:r.complexPolygon?.polygon||r.polygon})),
 strs:strs.map(s=>({id:s.primitiveId,t:s.text,x:s.x,y:s.y,layer:s.layer,fs:s.fontSize})),
 objs:objs.length
};
return out;

await eda.dmt_EditorControl.openDocument('5a0ce3175f7b723a');
await eda.dmt_EditorControl.waitForDocumentReady('5a0ce3175f7b723a',30000);
await new Promise(r=>setTimeout(r,300));
const props=o=>{const r={};for(const k of Object.keys(o)){if(k.startsWith('_')||k==='async')continue;const v=o[k];if(typeof v!=='function'&&typeof v!=='object')r[k]=v;}return r;};
const comps=await eda.pcb_PrimitiveComponent.getAll();
const out={comps:[],lines:[],vias:[],pours:[],regs:[],strs:[],objs:[]};
for(const c of comps){
  const cc=props(c);
  let pins=[];
  try{ pins=(await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(cc.primitiveId)).map(p=>({id:p.primitiveId,n:p.padNumber,net:p.net,x:p.x,y:p.y,rot:p.rotation,pad:p.pad,hole:p.hole,layer:p.layer})); }catch(e){ pins='ERR '+e; }
  out.comps.push({id:cc.primitiveId,d:cc.designator,x:cc.x,y:cc.y,rot:cc.rotation,layer:cc.layer,name:cc.name,uniqueId:cc.uniqueId,pins});
}
out.lines=(await eda.pcb_PrimitiveLine.getAll()).map(l=>{const p=props(l);return {id:p.primitiveId,net:p.net,layer:p.layer,x1:p.startX,y1:p.startY,x2:p.endX,y2:p.endY,w:p.lineWidth};});
out.vias=(await eda.pcb_PrimitiveVia.getAll()).map(v=>{const p=props(v);return {id:p.primitiveId,net:p.net,x:p.x,y:p.y,d:p.diameter,hole:p.holeDiameter};});
out.pours=(await eda.pcb_PrimitivePour.getAll()).map(p=>props(p));
out.regs=(await eda.pcb_PrimitiveRegion.getAll()).map(p=>props(p));
out.strs=(await eda.pcb_PrimitiveString.getAll()).map(s=>{const p=props(s);return {id:p.primitiveId,t:p.text,x:p.x,y:p.y,layer:p.layer,fs:p.fontSize,rot:p.rotation};});
out.objs=(await eda.pcb_PrimitiveObject.getAll()).map(o=>{const p=props(o);return {id:p.primitiveId,L:p.layer,x:p.topLeftX,y:p.topLeftY,w:p.width,h:p.height,mir:p.mirror,rot:p.rotation,fn:p.fileName};});
try{ out.poly=(await eda.pcb_PrimitivePolyline.getAll()).map(p=>props(p)); }catch(e){ out.poly='ERR '+e; }
try{ out.keep=(await eda.pcb_PrimitiveRegion.getAll()).map(p=>props(p)); }catch(e){}
return out;

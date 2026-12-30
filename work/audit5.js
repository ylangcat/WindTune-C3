const PCB='5a0ce3175f7b723a'; const M=39.3700787;
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,400));
const props=o=>{const r={};for(const k of Object.keys(o)){if(k.startsWith('_')||k==='async')continue;const v=o[k];if(typeof v!=='function'&&(v===null||typeof v!=='object'))r[k]=v;}return r;};
const comps=[]; 
for(const c of await eda.pcb_PrimitiveComponent.getAll()){
  const cc=props(c); let pins=[];
  try{ pins=(await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(cc.primitiveId)).map(p=>({n:p.padNumber,net:p.net,x:p.x,y:p.y,rot:p.rotation,pad:p.pad})); }catch(e){ pins='ERR '+e; }
  comps.push({id:cc.primitiveId,d:cc.designator,val:cc.value||cc.name||'',name:cc.name||'',x:cc.x,y:cc.y,rot:cc.rotation,layer:cc.layer,footprint:cc.footprint||'',pins});
}
const pads=(await eda.pcb_PrimitivePad.getAll()).map(p=>({id:p.primitiveId,n:p.padNumber,net:p.net,x:p.x,y:p.y,rot:p.rotation,pad:p.pad,hole:p.hole,layer:p.layer}));
const strs=(await eda.pcb_PrimitiveString.getAll()).map(s=>({id:s.primitiveId,t:s.text,x:s.x,y:s.y,L:s.layer,fs:s.fontSize}));
let drc=await eda.pcb_Drc.checkDetailed({includeGroups:true});
const groups=(drc.groups||[]).map(g=>({n:g.name,c:g.count}));
return {comps,pads,strs,drcTotal:drc.totalCount,groups};

await eda.dmt_EditorControl.openDocument('5a0ce3175f7b723a');
await eda.dmt_EditorControl.waitForDocumentReady('5a0ce3175f7b723a',30000);
await new Promise(r=>setTimeout(r,300));
const pads=(await eda.pcb_PrimitivePad.getAll()).map(p=>({id:p.primitiveId,n:p.padNumber,net:p.net,x:p.x,y:p.y,rot:p.rotation,pad:p.pad,hole:p.hole,layer:p.layer}));
const pours=(await eda.pcb_PrimitivePour.getAll()).map(p=>{const o={};for(const k of Object.keys(p)){if(k.startsWith('_'))continue;const v=p[k];if(typeof v!=='function'&&k!=='async')o[k]=(typeof v==='object')?JSON.stringify(v).slice(0,200):v;}return o;});
const regs=(await eda.pcb_PrimitiveRegion.getAll()).map(p=>{const o={};for(const k of Object.keys(p)){if(k.startsWith('_'))continue;const v=p[k];if(typeof v!=='function'&&k!=='async')o[k]=(typeof v==='object')?JSON.stringify(v).slice(0,300):v;}return o;});
const objs=(await eda.pcb_PrimitiveObject.getAll()).map(o=>({id:o.primitiveId,L:o.layer,x:o.topLeftX,y:o.topLeftY,w:o.width,h:o.height,mir:o.mirror,fn:o.fileName}));
return {pads,pours,regs,objs};

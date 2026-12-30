const M=39.3700787, X=v=>v*M;
const log=[];
const lines=await eda.pcb_PrimitiveLine.getAll();
const kill=new Set(['3cc3803bb6b1ce3f','0a09e887d882e6b7','5f936576e6326ae9','e1326f40761a3c49','f8233084f12b0cef','b43cf3ff5087d086','5892d7580c241180','0dec19786323187b','3db407b9b274c781','831e8592c36aafaf','8826d1a93260c8dc','f44079deff3ef5b1','1e8f20af2fe1daff','831e8592c36aafaf']);
for(const l of lines){
  if(kill.has(l.primitiveId) || /^SPK_/.test(l.net||'')){
    try{ await eda.pcb_PrimitiveLine.delete(l.primitiveId); }catch(e){}
  }
}
await new Promise(r=>setTimeout(r,800));
log.push('deleted');
const S=[
 ['+5V',2,76.07,11.07,75.45,10.32,0.51],
 ['+5V',2,75.45,10.32,75.45,6.1,0.51],
 ['+5V',1,76.07,11.07,73.36,13.91,0.51],
 ['+5V',1,73.36,13.91,62.86,13.91,0.51],
 ['MONO',1,81.15,11.07,83.69,11.07,0.25],
 ['MONO',1,83.69,11.07,83.21,15.75,0.25],
 ['MONO',1,83.21,15.75,67.04,15.75,0.25],
 ['SPK_L-',1,76.07,24.49,72.87,24.49,0.25],
 ['SPK_L-',1,72.87,24.49,64.79,32.57,0.25],
 ['SPK_L-',1,64.79,32.57,64.79,35.35,0.25],
 ['SPK_L+',1,78.61,24.49,77.46,23.2,0.25],
 ['SPK_L+',1,77.46,23.2,71.65,23.2,0.25],
 ['SPK_L+',1,71.65,23.2,62.29,32.57,0.25],
 ['SPK_L+',1,62.29,32.57,62.29,35.35,0.25],
 ['SPK_R+',2,81.15,24.49,70.5,35.26,0.25],
 ['SPK_R+',2,70.5,35.26,68.64,35.26,0.25],
 ['SPK_R+',1,68.64,35.26,68.22,35.35,0.25],
 ['SPK_R+',1,68.22,35.35,67.29,35.35,0.25],
 ['SPK_R-',1,83.69,24.49,75.37,32.94,0.25],
 ['SPK_R-',1,75.37,32.94,73.14,32.94,0.25],
 ['SPK_R-',1,73.14,32.94,70.72,35.35,0.25],
 ['SPK_R-',1,70.72,35.35,69.79,35.35,0.25],
];
let n=0;
for(const [net,lay,x1,y1,x2,y2,w] of S){
  try{ await eda.pcb_PrimitiveLine.create(net,lay,X(x1),X(y1),X(x2),X(y2),w*M); n++; }
  catch(e){ log.push({err:String(e).slice(0,80), net}); }
}
log.push({created:n});
await new Promise(r=>setTimeout(r,900));
try{ await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); }catch(e){}
await new Promise(r=>setTimeout(r,5000));
try{ await eda.pcb_Document.save(); }catch(e){}
const PCB='5a0ce3175f7b723a';
try{ await eda.dmt_EditorControl.closeDocument(PCB); }catch(e){}
await new Promise(r=>setTimeout(r,2000));
try{ await eda.dmt_EditorControl.openDocument(PCB); }catch(e){}
try{ await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000); }catch(e){}
await new Promise(r=>setTimeout(r,5000));
const d=await eda.pcb_Drc.checkDetailed({});
const t={};for(const x of (d.violations||[])){const k=x.errorType+'|'+x.obj1Type+'/'+x.obj2Type;t[k]=(t[k]||0)+1;}
return {log, drc:d.totalCount, kinds:t};

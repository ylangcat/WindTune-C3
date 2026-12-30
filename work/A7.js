const U=39.3700787, mm=v=>+(v/U).toFixed(2);
const pads=await eda.pcb_PrimitivePad.getAll();
const j2=pads.filter(p=>{const x=p.x/U,y=p.y/U;return x>55&&x<75&&y>26&&y<38;}).map(p=>({id:p.primitiveId,n:p.padNumber,layer:p.layer,x:mm(p.x),y:mm(p.y),net:p.net||'',pad:JSON.stringify(p.pad),hole:p.hole?JSON.stringify(p.hole):''}));
const pours=await eda.pcb_PrimitivePour.getAll();
const pid=pours[0]&&pours[0].primitiveId;
let rb=null;
try{ rb=await eda.pcb_PrimitivePour.rebuildCopperRegion(pid); }catch(e){ rb=String(e).slice(0,120); }
await new Promise(r=>setTimeout(r,12000));
try{ await eda.pcb_PrimitivePour.rebuildCopperRegion(pid); }catch(e){}
await new Promise(r=>setTimeout(r,12000));
await eda.pcb_Document.save();
const pd=await eda.pcb_PrimitivePoured.getAll();
const bb=pd.map(x=>{const pg=x.complexPolygon&&x.complexPolygon.polygon; return {id:x.primitiveId,keys:Object.keys(x).slice(0,14),polyType:pg&&pg[0],n:pg?pg.length:0};});
return {j2, pourId:pid, rb:JSON.stringify(rb).slice(0,80), poured:bb};

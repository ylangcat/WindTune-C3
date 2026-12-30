const PCB='5a0ce3175f7b723a'; const U=39.3700787;
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
const imgs=await eda.pcb_PrimitiveImage.getAll();
const tgt=imgs.filter(i=>i.layer===1||i.layer===5);
const out={moved:[],before:[]};
for(const im of tgt){ out.before.push({id:im.primitiveId,L:im.layer,x:im.x,y:im.y}); }
// shift by -0.70 mm (test direction)
const dy=-0.70*U;
for(const im of tgt){
  try{ await eda.pcb_PrimitiveImage.modify(im.primitiveId,{y:im.y+dy}); out.moved.push({id:im.primitiveId,L:im.layer,ny:im.y+dy}); }
  catch(e){ out.moved.push({id:im.primitiveId,err:String(e).slice(0,200)}); }
}
await new Promise(r=>setTimeout(r,800));
try{ const chk=await eda.pcb_PrimitiveImage.getAll(); out.after=chk.map(i=>({id:i.primitiveId,L:i.layer,x:i.x,y:i.y})); }catch(e){ out.cerr=String(e).slice(0,150); }
try{ const d=await eda.pcb_Drc.checkDetailed({}); out.drc=d.totalCount; out.viol=(d.violations||[]).map(v=>({rule:v.ruleName,type:v.errorType,pos:v.position&&{x:+(v.position.x/U).toFixed(2),y:+(v.position.y/U).toFixed(2)},t1:v.obj1Type,t2:v.obj2Type})); }catch(e){ out.drcErr=String(e).slice(0,200); }
return out;

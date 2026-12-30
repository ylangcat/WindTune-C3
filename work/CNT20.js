const PCB='5a0ce3175f7b723a', U=39.3700787;
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,250));
const out={};
const safe=async(fn)=>{ try{ return (await fn())||[]; }catch(e){ return []; } };
const comps=await safe(()=>eda.pcb_PrimitiveComponent.getAll());
const pads=await safe(()=>eda.pcb_PrimitivePad.getAll());
const lines=await safe(()=>eda.pcb_PrimitiveLine.getAll());
const vias=await safe(()=>eda.pcb_PrimitiveVia.getAll());
const pours=await safe(()=>eda.pcb_PrimitivePour.getAll());
const strs=await safe(()=>eda.pcb_PrimitiveString.getAll());
const imgs=await safe(()=>eda.pcb_PrimitiveImage.getAll());
out.counts={comps:comps.length,pads:pads.length,lines:lines.length,vias:vias.length,pours:pours.length,strs:strs.length,images:imgs.length};
out.imgs=imgs.map(i=>({L:i.layer,x:+(i.x/U).toFixed(3),y:+(i.y/U).toFixed(3),w:+(i.width/U).toFixed(3),h:+(i.height/U).toFixed(3)}));
out.j2=strs.filter(s=>s.text==='J2'&&s.layer===3).map(s=>({id:s.primitiveId,x:+(s.x/U).toFixed(2),y:+(s.y/U).toFixed(2)}));
try{
  const d=await eda.pcb_Drc.checkDetailed({});
  out.drcTotal=d.totalCount;
  const b={}; for(const v of (d.violations||[])){ const k=v.errorType+'|'+(v.obj1Type==='Board Outline'||v.obj2Type==='Board Outline'?'BoardOutline':(/Pad/i.test((v.obj1Type||'')+(v.obj2Type||''))?'Pad':'Image')); b[k]=(b[k]||0)+1; }
  out.brk=b;
}catch(e){ out.drcErr=String(e).slice(0,150); }
return out;

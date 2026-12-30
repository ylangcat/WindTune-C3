const out={};
try{ const p=await eda.pcb_PrimitivePour.getAll(); out.pours=(p||[]).map(x=>({id:x.primitiveId,layer:x.layer,net:x.net||'',name:x.pourName||'',keys:Object.keys(x)})); }catch(e){out.e1=String(e)}
try{ const p=await eda.pcb_PrimitivePoured.getAll(); out.poured=(p||[]).map(x=>({id:x.primitiveId,layer:x.layer,net:x.net||'',keys:Object.keys(x)})); }catch(e){out.e2=String(e)}
try{ const p=await eda.pcb_PrimitiveRegion.getAll(); out.regions=(p||[]).length; }catch(e){}
return out;

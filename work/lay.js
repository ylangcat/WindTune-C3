const out={};
try { out.layers = (await eda.pcb_Layer.getAll()).map(l=>({id:l.id,name:l.name,type:l.type})); } catch(e){ out.err=String(e); }
try { const pours = await eda.pcb_PrimitivePour.getAll(); out.pours = pours.map(p=>({id:p.primitiveId,layer:p.layer,net:p.net||'',keys:Object.keys(p)})); } catch(e){ out.pourErr=String(e); }
try { let p2 = await eda.pcb_PrimitivePoured.getAll(); out.poured = p2.length; } catch(e){ out.pouredErr=String(e); }
return out;

const out={};
for(const k of ['pcb_PrimitivePolyline','pcb_PrimitiveArc','pcb_PrimitivePour','pcb_PrimitiveRegion']){
  try{ out[k]=Object.keys(eda[k]); }catch(e){ out[k]=String(e); }
}
try{ out.polyCreate=String(eda.pcb_PrimitivePolyline.create).slice(0,600); }catch(e){ out.polyCreate=String(e); }
try{ out.arcCreate=String(eda.pcb_PrimitiveArc.create).slice(0,600); }catch(e){ out.arcCreate=String(e); }
try{ out.pourAll=JSON.stringify(await eda.pcb_PrimitivePour.getAll()).slice(0,1500); }catch(e){ out.pourAll=String(e); }
return out;

const out={};
for(const k of ['get','getDocumentSource','search','getGeometry']){ try{ out[k]=String(eda.lib_Footprint[k]).slice(0,500); }catch(e){} }
try{
  const cs=await eda.pcb_PrimitiveComponent.getAll()||[];
  const c=cs.find(x=>x.designator==='C23');
  out.fp=c.footprint;
  const r=await eda.lib_Footprint.getDocumentSource(c.footprint.uuid,c.footprint.libraryUuid);
  out.doc=typeof r==='string'?r.slice(0,1500):JSON.stringify(r).slice(0,1500);
}catch(e){ out.err=String(e).slice(0,300); }
return out;

const proj=await eda.dmt_Project.getCurrentProjectInfo();
const id={projectId:proj.uuid,schematicName:'FM主板原理图_主图',pageName:'P1'};
const out={proj:proj.uuid};
for(const d of ['C4','C24']){
  try{ out[d]=await eda.sch_SourcePrimitiveComponent.get({...id,designator:d}); }catch(e){ out[d]='ERR '+String(e); }
}
try{ const g=await eda.lib_Symbol.getGeometry({libraryUuid:'0819f05c4eef4c71ace90d822a990e87',uuid:'e75b1dc3e8dc517c'}); out.geom=g; }catch(e){ out.geomErr=String(e).slice(0,200); }
return out;

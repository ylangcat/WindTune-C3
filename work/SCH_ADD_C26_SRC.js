const proj=await eda.dmt_Project.getCurrentProjectInfo();
const id={projectId:proj.uuid,schematicName:'FM主板原理图_主图',pageName:'P1'};
const g=await eda.sch_SourcePrimitiveComponent.get({...id,designator:'C4'});
const props=Object.assign({},g.properties);
for(const k of ['Symbol','SymbolName','Device','DeviceName','Devices','Footprint','FootprintName','Footprints','Unique ID','Designator']) delete props[k];
delete props['Convert to PCB'];
props['Convert to PCB']='no';
const r=await eda.sch_SourcePrimitiveComponent.add({...id,libraryUuid:'0819f05c4eef4c71ace90d822a990e87',name:'CL05B104KO5NNNC',x:1050,y:960,designator:'C26',rotation:0,mirror:false,properties:props});
let check=null;
try{ await new Promise(r=>setTimeout(r,1200)); check=await eda.sch_SourcePrimitiveComponent.get({...id,designator:'C26'}); }catch(e){ check='ERR '+String(e); }
return {add:r, check};

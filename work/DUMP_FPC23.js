const cs=await eda.pcb_PrimitiveComponent.getAll()||[];
const c=cs.find(x=>x.designator==='C23');
const r=await eda.lib_Footprint.getDocumentSource(c.footprint.uuid,c.footprint.libraryUuid);
return {name:c.footprint.name,uuid:c.footprint.uuid,doc:r};

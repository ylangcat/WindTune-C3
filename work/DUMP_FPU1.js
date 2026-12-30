const cs=await eda.pcb_PrimitiveComponent.getAll()||[];
const c=cs.find(x=>x.designator==='U1');
const r=await eda.lib_Footprint.getDocumentSource(c.footprint.uuid,c.footprint.libraryUuid);
return {name:c.footprint.name,uuid:c.footprint.uuid,rot:c.rotation,x:c.x,y:c.y,doc:r};

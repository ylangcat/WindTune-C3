const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
const comps = await eda.sch_PrimitiveComponent.getAll();
const u1 = comps.find(c=>c.designator==='U1');
const p = await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(u1.primitiveId);
let ss = [];
try { ss = (await eda.lib_Device.search('SS12D00'))||[]; } catch(e){}
return {
  u1pins: p.map(x=>({n:x.pinNumber,nm:x.pinName,x:x.x,y:x.y})),
  ss: ss.filter(x=>((x.footprint||{}).name||'').includes('SS12')).slice(0,4).map(x=>({n:x.name,u:x.uuid,lib:x.libraryUuid,fp:x.footprint.name}))
};

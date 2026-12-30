const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
await new Promise(r=>setTimeout(r,600));
const out = { sym:null, libKeys:null, fpKeys:null };
const all = await eda.sch_PrimitiveComponent.getAll();
const u5 = all.find(c=>(c.designator||'')==='U5');
if (u5) {
  let pins=[]; try { pins = await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(u5.primitiveId); } catch(e){}
  out.sym = { name:u5.name, footprint:u5.footprint, pins: (pins||[]).map(p=>{
    const o={}; for (const k of Object.keys(p)) { const v=p[k]; if (typeof v!=='object'||v===null) o[k]=v; } return o; }) };
}
try { out.libKeys = Object.keys(eda).filter(k=>/^lib_/.test(k)); } catch(e){}
return out;

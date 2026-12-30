const proj = await eda.dmt_Project.getCurrentProjectInfo();
const id = { projectId: proj.uuid, schematicName: 'FM主板原理图_主图', pageName: 'P1' };
const out = {};
try { out.get = await eda.sch_SourcePrimitiveAttribute.get({ ...id }); } catch(e) { out.getErr = String(e).slice(0,140); }
try { out.keys = out.get ? (Array.isArray(out.get)? 'array:'+out.get.length : Object.keys(out.get)) : null; } catch(e) {}
if (Array.isArray(out.get)) out.sample = out.get.slice(0,4);
else if (out.get && typeof out.get === 'object') out.sample = JSON.stringify(out.get).slice(0,500);
return out;

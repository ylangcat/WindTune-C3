const proj = await eda.dmt_Project.getCurrentProjectInfo();
const id = { projectId: proj.uuid, schematicName: 'FM主板原理图_主图', pageName: 'P1' };
const LIB = '0819f05c4eef4c71ace90d822a990e87';
const byId = async (u) => {
  const r = await eda.lib_Device.searchByProperties ? null : null;
  return null;
};
const getItem = async (name) => {
  const r = await eda.lib_Device.search(name);
  return (r||[]).find(x=>x.name===name) || (r||[])[0];
};
const names = {
  U7: 'SN74AHCT125N', R3: 'RC0805FR-07330RL', D2: 'WS2812B-V5', SW2: 'EC12E1220301',
  R10: 'TPM2S103P110R', R100: 'CR0805-JW-104ELF', C100N: 'CL05B104KO5NNNC',
  C100U: '100uF 10V 4*7'
};
const items = {};
for (const [k,n] of Object.entries(names)) items[k] = await getItem(n);

const plan = [
  ['U7','U7',450,1100],['R3','R3',250,1050],['D2','D2',750,1050],['SW2','SW2',250,1360],
  ['R4','R10',120,1240],['R5','R10',200,1240],['R6','R10',280,1240],
  ['R7','R100',900,1240],['R8','R100',900,1340],['C22','C100U',850,1050],
  ['C18','C100N',120,1450],['C19','C100N',200,1450],['C20','C100N',280,1450],['C21','C100N',1000,1300]
];
const out = [];
for (const [des, key, x, y] of plan) {
  const it = items[key];
  if (!it) { out.push({des, err:'item not found: '+key}); continue; }
  const comp = { name: it.name, uuid: it.uuid, libraryUuid: it.libraryUuid || LIB };
  const r = await eda.sch_SourcePrimitiveComponent.add({ ...id, component: comp, x, y, rotation: 0 });
  out.push({ des, ok: r.ok, fp: (it.footprint||{}).name, err: r.ok ? null : r.error });
}
await eda.sch_SourceDocument.waitForPersistReady({ projectId: proj.uuid, timeoutMs: 60000 }).catch(()=>{});
return { found: Object.fromEntries(Object.entries(items).map(([k,v])=>[k, v && v.name])), out };

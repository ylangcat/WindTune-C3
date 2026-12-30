const proj = await eda.dmt_Project.getCurrentProjectInfo();
const id = { projectId: proj.uuid, schematicName: 'FM主板原理图_主图', pageName: 'P1' };
const getItem = async (name) => { const r = await eda.lib_Device.search(name); return (r||[]).find(x=>x.name===name) || null; };
const map = {
  AHCT:'SN74AHCT125N', R330:'RC0805FR-07330RL', WS:'WS2812B-V5', EC12:'EC12E1220301',
  R10K:'TPM2S103P110R', R100K:'CR0805-JW-104ELF', C100N:'CL05B104KO5NNNC', C100U:'100uF 10V 4*7'
};
const items = {};
for (const [k,n] of Object.entries(map)) items[k] = await getItem(n);

const plan = [
  ['U7','AHCT',450,1100],['R3','R330',250,1050],['D2','WS',750,1050],['SW2','EC12',250,1360],
  ['R4','R10K',120,1240],['R5','R10K',200,1240],['R6','R10K',280,1240],
  ['R7','R100K',900,1240],['R8','R100K',900,1340],['C22','C100U',850,1050],
  ['C18','C100N',120,1450],['C19','C100N',200,1450],['C20','C100N',280,1450],['C21','C100N',1000,1300]
];
const out = [];
for (const [des,key,x,y] of plan) {
  const it = items[key]; if(!it){ out.push({des,err:'no item '+key}); continue; }
  const r = await eda.sch_SourcePrimitiveComponent.add({ ...id, libraryUuid: it.libraryUuid, name: it.name, x, y, designator: des, rotation: 0 });
  out.push({ des, ok: r.ok, err: r.ok?null:r.error });
}
await eda.sch_SourceDocument.waitForPersistReady({ projectId: proj.uuid, timeoutMs: 60000 }).catch(()=>{});
return out;

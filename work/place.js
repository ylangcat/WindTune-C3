const proj = await eda.dmt_Project.getCurrentProjectInfo();
const id = { projectId: proj.uuid, schematicName: 'FM主板原理图_主图', pageName: 'P1' };
const LIB = '0819f05c4eef4c71ace90d822a990e87';

const c100n = await eda.lib_Device.search('CL05B104KO5NNNC');
const cn = (c100n||[])[0];

const plan = [
  ['U7',  'f4d0d43c7f50436bb9ddfc20a8a49106', 450, 1100],  // SN74AHCT125N PDIP-14
  ['R3',  '22212dbbfda6465cad2d209cc044412b', 250, 1050],  // 330R 0805
  ['D2',  '702cece2de0d4bc1955a7ad95ad60e11', 750, 1050],  // WS2812B 5050
  ['SW2', 'f6d4adfe2838431ca1a7c646a0c42fa9', 250, 1360],  // EC12E1220301
  ['R4',  '0f958c6b6d3b44109d4e93a33f81af16', 120, 1240],  // 10k 0805
  ['R5',  '0f958c6b6d3b44109d4e93a33f81af16', 200, 1240],
  ['R6',  '0f958c6b6d3b44109d4e93a33f81af16', 280, 1240],
  ['R7',  '2055f7b52fa94fab8cd1199a043c586f', 900, 1240],  // 100k 0805
  ['R8',  '2055f7b52fa94fab8cd1199a043c586f', 900, 1340],
  ['C22', 'fed893cdf8b04b679a51a601125b6905', 850, 1050]   // 100uF 10V 4x7 TH
];
if (cn) { plan.push(['C18', cn.uuid, 120, 1450], ['C19', cn.uuid, 200, 1450], ['C20', cn.uuid, 280, 1450], ['C21', cn.uuid, 1000, 1300]); }

const out = [];
for (const [des, uuid, x, y] of plan) {
  try {
    const r = await eda.sch_SourcePrimitiveComponent.add({ ...id, component: { uuid, libraryUuid: LIB }, x, y, rotation: 0 });
    out.push({ des, ok: r.ok, err: r.ok ? null : r.error });
  } catch(e) { out.push({ des, err: String(e) }); }
}
await eda.sch_SourceDocument.waitForPersistReady({ projectId: proj.uuid, timeoutMs: 60000 }).catch(()=>{});
return { c100n: cn && { n: cn.name, u: cn.uuid }, out };

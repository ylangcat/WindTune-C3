const proj = await eda.dmt_Project.getCurrentProjectInfo();
const id = { projectId: proj.uuid, schematicName: 'FM主板原理图_主图', pageName: 'P1' };

// [x, y, dir, net]  dir: L=-x R=+x U=-y D=+y
const L=[], R=[], U=[], D=[];
const push = (arr,x,y,net)=>arr.push([x,y,net]);

// --- U7 SN74AHCT125 ---
[[400,1130,'GND'],[400,1120,'RGB_1A'],[400,1110,'RGB_DIN'],[400,1100,'GND'],[400,1090,'GND'],[400,1070,'GND']].forEach(([x,y,n])=>push(L,x,y,n));
[[500,1080,'GND'],[500,1090,'GND'],[500,1110,'GND'],[500,1120,'GND'],[500,1130,'+5V']].forEach(([x,y,n])=>push(R,x,y,n));

// --- R3 330R ---
push(L,230,1050,'RGB_DATA'); push(R,270,1050,'RGB_1A');
// --- D2 WS2812B ---
push(L,700,1060,'+5V'); push(R,800,1050,'GND'); push(R,800,1060,'RGB_DIN');
// --- SW1 SS12D00 ---
push(D,300,480,'VBAT_PROT'); push(D,310,480,'VSYS');
// --- SW2 EC12 ---
push(U,240,1335,'ENC_A'); push(U,260,1335,'ENC_B'); push(L,210,1370,'ENC_SW'); push(R,290,1370,'GND');
// --- 上拉/滤波 ---
push(L,100,1240,'+3V3'); push(R,140,1240,'ENC_A');
push(L,180,1240,'+3V3'); push(R,220,1240,'ENC_B');
push(L,260,1240,'+3V3'); push(R,300,1240,'ENC_SW');
push(L,100,1450,'ENC_A'); push(R,140,1450,'GND');
push(L,180,1450,'ENC_B'); push(R,220,1450,'GND');
push(L,260,1450,'ENC_SW'); push(R,300,1450,'GND');
// --- 电池分压 ---
push(L,880,1240,'VBAT'); push(R,920,1240,'VBAT_SENSE');
push(L,880,1340,'VBAT_SENSE'); push(R,920,1340,'GND');
push(L,980,1300,'VBAT_SENSE'); push(R,1020,1300,'GND');
// --- 100uF ---
push(L,835,1050,'+5V'); push(R,865,1050,'GND');
// --- U1 剩余 GPIO ---
push(R,555,685,'ENC_A'); push(L,445,715,'ENC_B'); push(L,445,705,'ENC_SW');

const res = { L:L.length, R:R.length, U:U.length, D:D.length, errs: [] };
const doOne = async (x,y,dx,dy,net) => {
  const ex = x + dx*20, ey = y + dy*20;
  const w = await eda.sch_SourcePrimitiveWire.add({ ...id, line:[x,y,ex,ey], net });
  const l = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...id, x:ex, y:ey, net });
  if (!w.ok) res.errs.push({net, at:[x,y], w:w.error});
  if (!l.ok) res.errs.push({net, at:[x,y], l:l.error});
};
for (const [x,y,n] of L) await doOne(x,y,-1,0,n);
for (const [x,y,n] of R) await doOne(x,y, 1,0,n);
for (const [x,y,n] of U) await doOne(x,y, 0,-1,n);
for (const [x,y,n] of D) await doOne(x,y, 0, 1,n);

await eda.sch_SourceDocument.waitForPersistReady({ projectId: proj.uuid, timeoutMs: 60000 }).catch(()=>{});
return res;

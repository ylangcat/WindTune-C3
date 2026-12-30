const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
const U = 39.3700787, mm = v => +(v/U).toFixed(2);
try { await eda.sch_Document.waitForAllDocsConsistent(); } catch(e){}
// 1) 网表
let t='';
for (let i=0;i<4;i++){ t=String(await eda.sch_Netlist.getNetlist('Protel2')); if(t.length>50) break; await new Promise(r=>setTimeout(r,1000)); }
// 2) 切 PCB
const PCB='5a0ce3175f7b723a';
try { await eda.dmt_EditorControl.openDocument(PCB); } catch(e){}
try { await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000); } catch(e){}
await new Promise(r=>setTimeout(r,900));
async function pinsOf(cid){ for(let i=0;i<4;i++){ try{ const p=await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(cid); if(Array.isArray(p)) return p; }catch(e){} await new Promise(r=>setTimeout(r,350)); } return []; }
let compN=0, padN=0, assignedN=0, ncPads=[];
for (const c of await eda.pcb_PrimitiveComponent.getAll()) { compN++; const ps=await pinsOf(c.primitiveId); padN+=ps.length;
  for (const p of ps) { if (p.net) assignedN++; else ncPads.push(c.designator+'.'+p.padNumber); } }
const lines = await eda.pcb_PrimitiveLine.getAll();
const ant = lines.filter(l=>l.net==='ANT').map(l=>({L:l.layer,w:mm(l.lineWidth),a:[mm(l.startX),mm(l.startY)],b:[mm(l.endX),mm(l.endY)]}));
let antLen=0; for (const s of ant) antLen += Math.hypot(s.b[0]-s.a[0], s.b[1]-s.a[1]);
// J3 周边 8mm 内所有线（含底层 GND 走线）
const j3 = (await eda.pcb_PrimitiveComponent.getAll()).find(c=>c.designator==='J3');
const jx=mm(j3.x), jy=mm(j3.y);
const near = lines.filter(l=>{
  const mx=(mm(l.startX)+mm(l.endX))/2, my=(mm(l.startY)+mm(l.endY))/2;
  return Math.hypot(mx-jx,my-jy)<9;
}).map(l=>({n:l.net||'(none)',L:l.layer,w:mm(l.lineWidth),a:[mm(l.startX),mm(l.startY)],b:[mm(l.endX),mm(l.endY)]}));
// 3) 铺铜 / 区域 / 过孔 / DRC
const pours = await eda.pcb_PrimitivePour.getAll();
const vias = await eda.pcb_PrimitiveVia.getAll();
let regions=null, rerr=null;
try { regions = await eda.pcb_PrimitiveRegion.getAll(); } catch(e){ rerr=e.message; }
let det=null; try { det = await eda.pcb_Drc.checkDetailed({}); } catch(e){ det={err:e.message}; }
return { compN, padN, assignedN, ncCount:ncPads.length, ncPads, ant, antLen:+antLen.toFixed(2),
  near, pours: pours.map(p=>({id:p.primitiveId, net:p.net, layer:p.layer})),
  viaN: vias.length, regions: regions? regions.map(r=>({id:r.primitiveId, keys:Object.keys(r)})) : rerr,
  drc: det && {state:det.state, total:det.totalCount, v:(det.violations||[]).slice(0,8)}, raw:t.length };

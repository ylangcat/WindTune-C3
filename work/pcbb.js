const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,900));
const M = 39.3700787;
const res = {};
// 板框：尝试多种来源
try { res.outlineApi = await eda.pcb_PrimitiveBoardOutline.getAll(); } catch(e) { res.outlineApiErr = String(e).slice(0,120); }
try { const lines = await eda.pcb_PrimitiveLine.getAll(); res.lineCount = lines.length; res.linesOn11 = lines.filter(l=>l.layer===11).map(l=>({s:[Math.round(l.startX/M*10)/10,Math.round(l.startY/M*10)/10], e:[Math.round(l.endX/M*10)/10,Math.round(l.endY/M*10)/10]})); } catch(e){ res.lineErr=String(e).slice(0,120); }
// 焊盘网络
const comps = await eda.pcb_PrimitiveComponent.getAll();
const pads = {};
for (const c of comps) {
  const ps = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId);
  pads[c.designator] = ps.map(p=>({n:String(p.padNumber), net:p.net||'-'}));
}
res.pads = pads;
return res;

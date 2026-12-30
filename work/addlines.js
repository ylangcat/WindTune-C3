const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,900));
const M = 39.3700787, mm = v => v*M;
const seg = async (net, layer, x1,y1,x2,y2,w) => {
  try {
    const r = await eda.pcb_PrimitiveLine.create({ net, layer, startX:mm(x1), startY:mm(y1), endX:mm(x2), endY:mm(y2), lineWidth:w });
    return !!r && r!==false ? 'ok' : 'fail';
  } catch(e) { return String(e).slice(0,120); }
};
const res = [];
res.push(['VSYS', await seg('VSYS',1, 13.47,31.75, 13.47,33.60, 20)]);
res.push(['VSYS', await seg('VSYS',1, 13.47,33.60, 15.52,33.60, 20)]);
res.push(['VSYS', await seg('VSYS',1, 15.52,33.60, 15.52,32.67, 20)]);
res.push(['BAT_NEG', await seg('BAT_NEG',2, 7.62,38.10, 7.62,44.25, 20)]);
res.push(['BAT_NEG', await seg('BAT_NEG',2, 7.62,44.25, 28.23,44.25, 20)]);
await eda.pcb_Document.save().catch(()=>{});
await new Promise(r=>setTimeout(r,900));
const lines = await eda.pcb_PrimitiveLine.getAll();
return { res, vsys: lines.filter(l=>l.net==='VSYS').length, batneg: lines.filter(l=>l.net==='BAT_NEG').length };

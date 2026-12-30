const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,900));
const M = 39.3700787, mm = v => v*M;
const log = [];
const comps0 = await eda.pcb_PrimitiveComponent.getAll();
const lines0 = await eda.pcb_PrimitiveLine.getAll();
const at = (a,b,t=0.4)=>Math.abs(a-b)<t;

// 1) 删除 R11
const r11 = comps0.find(c=>c.designator==='R11');
if (r11) { const r = await eda.pcb_PrimitiveComponent.delete(r11.primitiveId); log.push({delR11: r!==false}); }
// 2) 删除 VSYS_BULK 全部走线
let n=0;
for (const l of lines0.filter(l=>l.net==='VSYS_BULK')) { await eda.pcb_PrimitiveLine.delete(l.primitiveId); n++; }
log.push({delBulk:n});
// 3) 删除指定 GND 段（按端点匹配）
const kill = [[8.62,38.1,7.62,38.1],[14.97,31.75,8.62,38.1],[28.23,44.25,28.23,41.08],[28.23,44.25,33.38,49.39]];
let m=0;
for (const l of lines0.filter(l=>l.net==='GND')) {
  const s=[l.startX/M,l.startY/M], e=[l.endX/M,l.endY/M];
  for (const [x1,y1,x2,y2] of kill) {
    if ((at(s[0],x1)&&at(s[1],y1)&&at(e[0],x2)&&at(e[1],y2)) || (at(s[0],x2)&&at(s[1],y2)&&at(e[0],x1)&&at(e[1],y1))) {
      await eda.pcb_PrimitiveLine.delete(l.primitiveId); m++; break;
    }
  }
}
log.push({delGnd:m});
await new Promise(r=>setTimeout(r,600));

// 4) 改焊盘网络
const comps = await eda.pcb_PrimitiveComponent.getAll();
const setNet = async (des, pad, net) => {
  const c = comps.find(x=>x.designator===des); if(!c) return {des, err:'no comp'};
  const ps = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId);
  const p = ps.find(x=>String(x.padNumber)===String(pad));
  if (!p) return {des, pad, err:'no pad'};
  if ((p.net||'')===net) return {des, pad, skip:true};
  await eda.pcb_PrimitivePad.modify(p.primitiveId, { net });
  return { des, pad, from:p.net||'-', to:net };
};
log.push(await setNet('C25','1','VSYS'));
log.push(await setNet('J1','2','BAT_NEG'));
log.push(await setNet('U5','3','BAT_NEG'));
await new Promise(r=>setTimeout(r,600));

// 5) 补线：C25-1 绕开 GND 焊盘接 VSYS
const seg = async (net, layer, x1,y1,x2,y2,w) => {
  const r = await eda.pcb_PrimitiveLine.create({ net, layer, x1:mm(x1), y1:mm(y1), x2:mm(x2), y2:mm(y2), lineWidth:w });
  return r!==false;
};
const a1 = await seg('VSYS',1, 13.47,31.75, 13.47,33.60, 20);
const a2 = await seg('VSYS',1, 13.47,33.60, 15.52,33.60, 20);
const a3 = await seg('VSYS',1, 15.52,33.60, 15.52,32.67, 20);
log.push({c25wire:[a1,a2,a3]});
// 6) BAT_NEG：J1-2 -> U5-3（走底层，从模块下方穿过）
const b1 = await seg('BAT_NEG',2, 7.62,38.10, 7.62,44.25, 20);
const b2 = await seg('BAT_NEG',2, 7.62,44.25, 28.23,44.25, 20);
log.push({batneg:[b1,b2]});
await eda.pcb_Document.save().catch(()=>{});
await new Promise(r=>setTimeout(r,1200));
return log;

const log=[], err=[];
try{ await eda.pcb_PrimitiveLine.delete('377a623aa37c5f22'); log.push('del GND 竖线 92.19'); }
catch(e){ err.push(String(e).slice(0,100)); }
await new Promise(r=>setTimeout(r,800));
// 复核 C5.2 到 GND 过孔的链路
const L=await eda.pcb_PrimitiveLine.getAll()||[];
const g=L.filter(l=>l.net==='GND'&&l.layer===1&&Math.abs(l.startX/39.3700787-92.19)<0.1);
return {log,err,remain:g.map(l=>({a:[+(l.startX/39.3700787).toFixed(2),+(l.startY/39.3700787).toFixed(2)],b:[+(l.endX/39.3700787).toFixed(2),+(l.endY/39.3700787).toFixed(2)]}))};

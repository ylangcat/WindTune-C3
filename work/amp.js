const PCB = '5a0ce3175f7b723a';
try { await eda.dmt_EditorControl.openDocument(PCB); } catch(e){}
try { await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000); } catch(e){}
await new Promise(r=>setTimeout(r,900));
const U = 39.3700787, mm = v => +(v/U).toFixed(2), mil = v => Math.round(v);
const comps = await eda.pcb_PrimitiveComponent.getAll();
const lines = await eda.pcb_PrimitiveLine.getAll();

// 每网线宽分布
const rep = {};
for (const l of lines) {
  const k = l.net || '(NONE)';
  (rep[k] = rep[k] || []).push({ w: mil(l.lineWidth), L: l.layer,
    a:[mm(l.startX),mm(l.startY)], b:[mm(l.endX),mm(l.endY)], id:l.primitiveId });
}
const netStat = [];
for (const k of Object.keys(rep)) {
  const ws = [...new Set(rep[k].map(x=>x.w))].sort((a,b)=>a-b);
  netStat.push({ net:k, n:rep[k].length, widths:ws, min:Math.min(...ws), max:Math.max(...ws) });
}
netStat.sort((a,b)=> b.max-a.max);

// 关键电源网，逐段列出
const POWER = ['VBAT','BAT_NEG','VBAT_PROT','D_SW','VSYS','+5V','+3V3','GND','SPK_L+','SPK_L-','SPK_R+','SPK_R-','OUTL','OUTR'];
const powerSegs = {};
for (const k of POWER) if (rep[k]) powerSegs[k] = rep[k].map(x=>({w:x.w,L:x.L,a:x.a,b:x.b}));
// 元件位置
const pos = comps.map(c=>({d:c.designator, x:mm(c.x), y:mm(c.y), r:c.rotation, n:(c.footprint&&(c.footprint.name||c.footprint))||''}));
const u3 = null;
return { netStat, powerSegs, pos, nLines: lines.length };

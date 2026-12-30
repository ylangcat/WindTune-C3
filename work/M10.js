// 迭代收敛：每轮把 DRC 报的违规线收窄，直到间距违规清零
const M = 39.3700787;
const TARGET = {
  'GND':0.6,'+5V':0.8,'+3V3':0.7,'VSYS':1.0,'VBAT':1.0,'VBAT_PROT':1.0,'BAT_NEG':0.8,
  'SPK_L+':0.8,'SPK_L-':0.8,'SPK_R+':0.8,'SPK_R-':0.8
};

let lines = await eda.pcb_PrimitiveLine.getAll() || [];
const lineSet = new Set(lines.map(l => l.primitiveId));
const rounds = [];

for (let round = 1; round <= 6; round++) {
  const d = await eda.pcb_Drc.checkDetailed({});
  const vs = (d.violations || []).filter(x => x.errorType === 'Safe Spacing');
  if (!vs.length) { rounds.push({ round, left: 0, note: 'clear' }); break; }

  const ids = new Set();
  for (const v of vs) {
    if (lineSet.has(v.obj1)) ids.add(v.obj1);
    if (lineSet.has(v.obj2)) ids.add(v.obj2);
  }
  lines = await eda.pcb_PrimitiveLine.getAll() || [];
  const map = {};
  for (const l of lines) map[l.primitiveId] = l;

  const ch = [];
  for (const id of ids) {
    const l = map[id];
    if (!l) continue;
    const cur = l.lineWidth / M;
    const nw = Math.max(0.25, Math.round(cur * 0.70 * 1000) / 1000);
    if (nw < cur - 0.004) {
      try {
        await eda.pcb_PrimitiveLine.modify(id, { lineWidth: nw * M });
        ch.push(l.net + ' ' + cur.toFixed(2) + '->' + nw.toFixed(2));
      } catch (e) { ch.push('ERR ' + id); }
    }
  }
  rounds.push({ round, violations: vs.length, changed: ch.length, sample: ch.slice(0, 10) });
  if (!ch.length) break;
  await new Promise(r => setTimeout(r, 250));
}

const d2 = await eda.pcb_Drc.checkDetailed({});
const left = (d2.violations || []).filter(x => x.errorType === 'Safe Spacing');

lines = await eda.pcb_PrimitiveLine.getAll() || [];
const st = {};
for (const l of lines) {
  const t = TARGET[l.net];
  if (t === undefined) continue;
  const w = l.lineWidth / M;
  if (!st[l.net]) st[l.net] = { n:0, ok:0, min:99, max:0 };
  st[l.net].n++;
  st[l.net].min = Math.min(st[l.net].min, w);
  st[l.net].max = Math.max(st[l.net].max, w);
  if (w >= t - 0.001) st[l.net].ok++;
}
const summary = Object.keys(st).map(k => ({ net:k, cnt:st[k].n, ok:st[k].ok, minW:+st[k].min.toFixed(2), maxW:+st[k].max.toFixed(2) }));

return { rounds, leftSpacing: left.length, leftObjs: left.slice(0,8).map(x => x.obj1Type + '|' + x.obj2Type), summary, lineCount: lines.length };

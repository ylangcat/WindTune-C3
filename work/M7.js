// 电源/大电流网络统一加粗
const M = 39.3700787;
const TARGET = {
  'GND': 0.60, '+5V': 0.80, '+3V3': 0.70,
  'VSYS': 1.00, 'VBAT': 1.00, 'VBAT_PROT': 1.00, 'BAT_NEG': 0.80,
  'SPK_L+': 0.80, 'SPK_L-': 0.80, 'SPK_R+': 0.80, 'SPK_R-': 0.80
};

const lines = await eda.pcb_PrimitiveLine.getAll() || [];
const jobs = [];
for (const l of lines) {
  const t = TARGET[l.net];
  if (t === undefined) continue;
  const cur = l.lineWidth / M;
  if (cur >= t - 0.001) continue;
  jobs.push({ id: l.primitiveId, net: l.net, cur: +cur.toFixed(3), tgt: t });
}

const log = [], err = [];
const B = 40;
for (let i = 0; i < jobs.length; i += B) {
  const chunk = jobs.slice(i, i + B);
  for (const j of chunk) {
    try {
      await eda.pcb_PrimitiveLine.modify(j.id, { lineWidth: j.tgt * M });
    } catch (e) { err.push(j.id + ' :: ' + String((e && e.message) || e)); }
  }
  log.push('batch' + (Math.floor(i / B) + 1) + ':' + chunk.length);
  await new Promise(r => setTimeout(r, 120));
}

const after = await eda.pcb_PrimitiveLine.getAll() || [];
const stat = {};
for (const l of after) {
  const t = TARGET[l.net];
  if (t === undefined) continue;
  const w = l.lineWidth / M;
  const k = l.net;
  if (!stat[k]) stat[k] = { n: 0, min: 99, max: 0 };
  stat[k].n++;
  stat[k].min = Math.min(stat[k].min, w);
  stat[k].max = Math.max(stat[k].max, w);
}
const summary = Object.keys(stat).map(k => ({ net: k, cnt: stat[k].n, minW: +stat[k].min.toFixed(3), maxW: +stat[k].max.toFixed(3) }));

return { totalJobs: jobs.length, log, errCount: err.length, err: err.slice(0, 8), summary, lineCount: after.length };

// 按几何约束收窄冲突段，保持不低于原宽度
const M = 39.3700787;
const PLAN = [{"id": "1e14a3b315187abf", "to": 0.254}, {"id": "598b47c1475ec814", "to": 0.513}, {"id": "12d2dff6b5395110", "to": 0.58}, {"id": "5b55c0b4ae0f8379", "to": 0.254}, {"id": "ae5b8557da956034", "to": 0.254}, {"id": "7126064e635e546a", "to": 0.254}, {"id": "6ddd9bb7935d87b5", "to": 0.386}, {"id": "5d0f2b6229876ce2", "to": 0.386}, {"id": "bd124eb0e0f506ef", "to": 0.456}, {"id": "478bc25b20c36255", "to": 0.521}, {"id": "469d3a3fcea31d7b", "to": 0.523}, {"id": "6acacf511fe61376", "to": 0.536}, {"id": "5e42d5b2f3c0974c", "to": 0.67}, {"id": "ed0ca5d703e636d1", "to": 0.323}, {"id": "ec5bd5f9921bf63c", "to": 0.468}, {"id": "f612f3e6b654aea5", "to": 0.702}, {"id": "b99bb2e0129e74bd", "to": 0.82}, {"id": "4268ade3762965b1", "to": 0.327}, {"id": "f719cd58210f0b8f", "to": 0.575}, {"id": "58c0700cba8f6a17", "to": 0.485}, {"id": "2a0ccf16b44decca", "to": 0.342}, {"id": "c446f18ca4e4264d", "to": 0.67}, {"id": "a4e52da2c786a61a", "to": 0.662}, {"id": "4e288d94f948fbac", "to": 0.81}, {"id": "c997db4fab4b0130", "to": 0.734}, {"id": "21274fe27c927aea", "to": 0.522}, {"id": "06b6d8b674523c2d", "to": 0.508}, {"id": "9945715f956c429d", "to": 0.508}, {"id": "f2da7971490775ee", "to": 0.481}, {"id": "163d90dc5124a8c5", "to": 0.67}, {"id": "0caa9e5320aaead1", "to": 0.508}];
const log = [], err = [];
for (const p of PLAN) {
  try {
    await eda.pcb_PrimitiveLine.modify(p.id, { lineWidth: p.to * M });
    log.push(p.id + ' -> ' + p.to);
  } catch (e) { err.push(p.id + ' :: ' + String((e && e.message) || e)); }
  await new Promise(r => setTimeout(r, 60));
}
const after = await eda.pcb_PrimitiveLine.getAll() || [];
const TARGET = { 'GND':0.6,'+5V':0.8,'+3V3':0.7,'VSYS':1.0,'VBAT':1.0,'VBAT_PROT':1.0,'BAT_NEG':0.8,
  'SPK_L+':0.8,'SPK_L-':0.8,'SPK_R+':0.8,'SPK_R-':0.8 };
const st = {};
for (const l of after) {
  const t = TARGET[l.net]; if (t === undefined) continue;
  const w = l.lineWidth / M;
  if (!st[l.net]) st[l.net] = { n:0, min:99, max:0, ok:0 };
  st[l.net].n++; st[l.net].min = Math.min(st[l.net].min,w); st[l.net].max = Math.max(st[l.net].max,w);
  if (w >= t - 0.001) st[l.net].ok++;
}
const summary = Object.keys(st).map(k => ({ net:k, cnt:st[k].n, ok:st[k].ok, minW:+st[k].min.toFixed(2), maxW:+st[k].max.toFixed(2) }));
return { done: log.length, errCount: err.length, err: err.slice(0,5), summary, lineCount: after.length };

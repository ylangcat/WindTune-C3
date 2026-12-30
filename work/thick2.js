const log = [];
const jobs = [
  // 电池负极回路（2A）10 -> 20 mil
  ['1bd8de05301596ae', 20, 'BAT_NEG 14.5mm'],
  ['6a38710ec3984a49', 20, 'BAT_NEG 8.7mm'],
  // VSYS 主干 10 -> 20 mil
  ['e36bd606bee76359', 20, 'VSYS 22.4mm'],
];
for (const [id, w, tag] of jobs) {
  try { await eda.pcb_PrimitiveLine.modify(id, { lineWidth: w }); log.push('ok   '+tag+' -> '+w+'mil'); }
  catch(e) { log.push('FAIL '+tag+' : '+e.message); }
}
return { log };

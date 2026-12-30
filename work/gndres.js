const U = 39.3700787, M = v => v*U;
const log = [];
// 把右上角 GND 岛从 (78.92,50.8) 垂直接回 y=38.1 主干（走廊空置，远离 ANT）
try {
  const r = await eda.pcb_PrimitiveLine.create('GND',1, M(78.92),M(50.8), M(78.92),M(38.1), 20);
  log.push('gndrestore '+(r?JSON.stringify(r):'ok'));
} catch(e){ log.push('gndrestore ERR '+e.message); }
return { log };

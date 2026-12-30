const M=39.3700787, log=[];
try{ await eda.pcb_PrimitiveLine.modify('ed0ca5d703e636d1',{lineWidth:0.36*M}); log.push('GND 0.492 -> 0.36'); }
catch(e){ log.push('err '+String(e).slice(0,60)); }
const l=(await eda.pcb_PrimitiveLine.getAll()).find(z=>z.primitiveId==='ed0ca5d703e636d1');
log.push(l?('now w='+(l.lineWidth/M).toFixed(3)):'gone');
return {log};

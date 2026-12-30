const U=39.3700787;
const log=[],err=[];
try{ await eda.pcb_PrimitiveLine.delete('ec5b0575c88cc651'); log.push('del 旧C5 GND 残线'); }
catch(e){ err.push(String(e&&e.message||e).slice(0,80)); }
await eda.pcb_Document.save();
return {log,err};

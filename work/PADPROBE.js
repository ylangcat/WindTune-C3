const U=39.3700787, mm=v=>+(v/U).toFixed(3);
const pads=await eda.pcb_PrimitivePad.getAll();
const get=(x,y)=>pads.find(p=>Math.abs(p.x-x*U)<2 && Math.abs(p.y-y*U)<2);
const p4=get(48.7502,52.07);
const log=[];
try{ await eda.pcb_PrimitivePad.modify(p4.primitiveId,{net:''}); log.push('mod net empty ok'); }catch(e){ log.push('ERR '+String(e&&e.message||e).slice(0,200)); }
const after=await eda.pcb_PrimitivePad.get(p4.primitiveId);
log.push({net:after.net});
return {id:p4.primitiveId, before:p4.net, log};

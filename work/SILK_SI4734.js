await eda.dmt_EditorControl.openDocument('5a0ce3175f7b723a');
await eda.dmt_EditorControl.waitForDocumentReady('5a0ce3175f7b723a',30000);
await new Promise(r=>setTimeout(r,400));
const M=39.3700787;
const log=[];
try{ const r=await eda.pcb_PrimitiveString.modify('edf6aa914cc6fe27',{text:'FM · MW · SW · LW'}); log.push('title '+(r&&r.ok!==false)); }catch(e){ log.push('title ERR '+String(e).slice(0,120)); }
try{ const r=await eda.pcb_PrimitiveString.modify('79349ff20199540b',{text:'Si4734'}); log.push('chip '+(r&&r.ok!==false)); }catch(e){ log.push('chip ERR '+String(e).slice(0,120)); }
try{ const r=await eda.pcb_PrimitiveString.create(3, 86.10*M, 43.90*M, '1=ANT', 'default', 0.70*M, 0.12*M, 0, 0, false, 0, false, false); log.push('mark '+(r&&r.ok!==false)); }catch(e){ log.push('mark ERR '+String(e).slice(0,120)); }
await new Promise(r=>setTimeout(r,500));
let sv=await eda.pcb_Document.save(); log.push('save '+JSON.stringify(sv).slice(0,60));
await new Promise(r=>setTimeout(r,600));
const ss=await eda.pcb_PrimitiveString.getAll();
const chk=ss.filter(s=>/Si4734|MW|1=ANT|RDA5807|88/.test(s.text)).map(s=>({id:s.primitiveId,t:s.text,x:+(s.x/M).toFixed(2),y:+(s.y/M).toFixed(2),L:s.layer,fs:+(s.fontSize/M).toFixed(2),font:s.fontFamily}));
let drc=await eda.pcb_Drc.checkDetailed({includeGroups:false});
return {log,chk,drcTotal:drc.totalCount,count:ss.length};

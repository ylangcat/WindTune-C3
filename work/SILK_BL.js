const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,400));
const M=39.3700787, log=[];
try{ const r=await eda.pcb_PrimitiveString.modify('76ce5a1de92b9358',{x:2.10*M,y:4.32*M,fontSize:2.05*M,lineWidth:0.15*M}); log.push('L1 '+(r&&r.ok!==false)); }catch(e){ log.push('L1 ERR '+String(e).slice(0,120)); }
try{ const r=await eda.pcb_PrimitiveString.modify('f92ce6f8931f96fc',{x:2.10*M,y:2.06*M,fontSize:2.05*M,lineWidth:0.15*M}); log.push('L2 '+(r&&r.ok!==false)); }catch(e){ log.push('L2 ERR '+String(e).slice(0,120)); }
try{ const r=await eda.pcb_PrimitiveString.create(3, 2.10*M, 0.72*M, 'Si4734 · 四波段 · LW / MW / SW / FM', '黑体', 1.15*M, 0.10*M, 3, 0, false, 0, false, false); log.push('L3 ok '+JSON.stringify(r).slice(0,60)); }catch(e){ log.push('L3 ERR '+String(e).slice(0,160)); }
await new Promise(r=>setTimeout(r,500));
let sv=await eda.pcb_Document.save(); log.push('save '+JSON.stringify(sv).slice(0,40));
await new Promise(r=>setTimeout(r,500));
const ss=await eda.pcb_PrimitiveString.getAll();
const chk=ss.filter(s=>/华夏|TIANYI|四波段|Si4734|WindTune|MW/.test(s.text)).map(s=>({id:s.primitiveId,t:s.text,x:+(s.x/M).toFixed(2),y:+(s.y/M).toFixed(2),fs:+(s.fontSize/M).toFixed(2),lw:+(s.lineWidth/M).toFixed(2),font:s.fontFamily,L:s.layer}));
let drc=await eda.pcb_Drc.checkDetailed({includeGroups:false});
return {log,chk,count:ss.length,drcTotal:drc.totalCount};

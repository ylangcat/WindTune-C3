const M=39.3700787, out={log:[]};
const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,400));
for(const id of ['dc3b8d4367267b18','310132393fe6d950']){
  try{ await eda.pcb_PrimitiveLine.delete([id]); out.log.push('del '+id); }catch(e){ out.log.push('ERR '+id+' '+String(e).slice(0,100)); }
}
// scan remaining lines in encoder zone with nets ENC_* / +3V3 / +5V that have no pad/endpoint? just count
const lines=await eda.pcb_PrimitiveLine.getAll()||[];
const mm=v=>+(v/M).toFixed(2);
out.enc=lines.filter(l=>['ENC_A','ENC_B','ENC_SW'].includes(l.net)).map(l=>({n:l.net,L:l.layer,x1:mm(l.startX),y1:mm(l.startY),x2:mm(l.endX),y2:mm(l.endY),w:mm(l.lineWidth)}));
out.stale=lines.filter(l=>l.net==='+3V3'&&l.layer===1&&l.startY>18.5&&l.startY<19.5&&l.endY>18.5&&l.endY<19.5).map(l=>({id:l.primitiveId,x1:mm(l.startX),y1:mm(l.startY),x2:mm(l.endX),y2:mm(l.endY)}));
out.n=lines.length;
await new Promise(r=>setTimeout(r,500));
try{ await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); out.log.push('rebuild'); }catch(e){ out.log.push('rebuildERR'); }
await new Promise(r=>setTimeout(r,20000));
try{ await eda.pcb_Document.save(); out.saved=true; }catch(e){ out.saved=String(e).slice(0,120); }
const d=await eda.pcb_Drc.checkDetailed({includeGroups:false});
out.drc=d.totalCount;
out.drcItems=(d.results||[]).slice(0,8).map(x=>({t:x.type||x.ruleName||x.errorType,x:mm(x.x||x.position&&x.position.x),y:mm(x.y||x.position&&x.position.y)}));
return out;

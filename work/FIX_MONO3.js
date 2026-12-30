const PCB='5a0ce3175f7b723a'; const M=39.3700787; const log=[];
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,400));
// 删除刚才的直连 MONO 竖线/横线，改为：与 +5V 并行段右移 1.2mm（边距 0.575->1.775mm），两端 45° 小折
try{ const r=await eda.pcb_PrimitiveLine.delete(['590a147638d113fe','c30aff8a86729fad']); log.push('del '+JSON.stringify(r).slice(0,80)); }catch(e){ log.push('delErr '+String(e).slice(0,160)); }
await new Promise(r=>setTimeout(r,300));
const segs=[['MONO',1,94.40,35.90,94.40,26.80,0.25],
            ['MONO',1,94.40,26.80,95.60,25.60,0.25],
            ['MONO',1,95.60,25.60,95.60,4.8063,0.25],
            ['MONO',1,95.60,4.8063,94.40,3.6063,0.25],
            ['MONO',1,94.40,3.6063,91.8256,3.6063,0.25]];
for(const s of segs){
  try{ await eda.pcb_PrimitiveLine.create(s[0],s[1],s[2]*M,s[3]*M,s[4]*M,s[5]*M,s[6]*M,false); log.push('seg ok ('+s[2]+','+s[3]+')->('+s[4]+','+s[5]+')'); }
  catch(e){ log.push('segErr '+String(e).slice(0,160)); }
  await new Promise(r=>setTimeout(r,180));
}
await new Promise(r=>setTimeout(r,300));
let rb=null,rbe=null;
try{ rb=(await eda.pcb_PrimitivePour.rebuildAllCopperRegions()).length; }catch(e){ rbe=String(e).slice(0,200); }
await new Promise(r=>setTimeout(r,3500));
let drc=await eda.pcb_Drc.checkDetailed({includeGroups:true});
let sv=null; try{ sv=await eda.pcb_Document.save(); }catch(e){ sv='ERR '+String(e).slice(0,120); }
await new Promise(r=>setTimeout(r,600));
const lines=(await eda.pcb_PrimitiveLine.getAll()).map(l=>({id:l.primitiveId,net:l.net,L:l.layer,x1:l.startX/M,y1:l.startY/M,x2:l.endX/M,y2:l.endY/M,w:l.lineWidth/M}));
const mono=lines.filter(l=>l.net==='MONO').map(l=>`${l.id} (${l.x1.toFixed(4)},${l.y1.toFixed(4)})->(${l.x2.toFixed(4)},${l.y2.toFixed(4)}) w${l.w.toFixed(2)}`);
const objs=(await eda.pcb_PrimitiveObject.getAll()).length;
return {log,rb,rbe,drcTotal:drc.totalCount,groups:(drc.groups||[]).map(g=>({n:g.name,c:g.count})),violations:(drc.violations||[]).map(v=>v.ruleName+':'+v.errorType),saved:sv,nLines:lines.length,mono,objs};

const PCB='5a0ce3175f7b723a'; const M=39.3700787; const log=[];
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,400));
// 1) 删掉向右下角探出的两段斜线（V 字）
const delIds=['beac1fd767c1a49c','0dd941958914f1d0'];
try{ const r=await eda.pcb_PrimitiveLine.delete(delIds); log.push('del '+JSON.stringify(r).slice(0,120)); }catch(e){ log.push('delErr '+String(e).slice(0,200)); }
await new Promise(r=>setTimeout(r,300));
// 2) 拉直：x=94.40 竖直向下到 y=3.61，再横向并回原位线 (91.83,3.61)
const segs=[['MONO',1,94.40,11.98,94.40,3.61,0.25],
            ['MONO',1,91.83,3.61,94.40,3.61,0.25]];
for(const s of segs){
  try{ const r=await eda.pcb_PrimitiveLine.create(s[0],s[1],s[2]*M,s[3]*M,s[4]*M,s[5]*M,s[6]*M,false); log.push('seg ok '+JSON.stringify(r).slice(0,80)); }
  catch(e){ log.push('segErr '+String(e).slice(0,200)); }
  await new Promise(r=>setTimeout(r,150));
}
await new Promise(r=>setTimeout(r,300));
// 3) 重建铺铜
let rb=null,rbe=null;
try{ rb=(await eda.pcb_PrimitivePour.rebuildAllCopperRegions()).length; }catch(e){ rbe=String(e).slice(0,200); }
await new Promise(r=>setTimeout(r,3500));
// 4) DRC + 保存
let drc=await eda.pcb_Drc.checkDetailed({includeGroups:true});
let sv=null; try{ sv=await eda.pcb_Document.save(); }catch(e){ sv='ERR '+String(e).slice(0,120); }
await new Promise(r=>setTimeout(r,600));
// 5) 回读
const lines=(await eda.pcb_PrimitiveLine.getAll()).map(l=>({id:l.primitiveId,net:l.net,L:l.layer,x1:l.startX/M,y1:l.startY/M,x2:l.endX/M,y2:l.endY/M,w:l.lineWidth/M}));
const mono=lines.filter(l=>l.net==='MONO').map(l=>`(${l.x1.toFixed(2)},${l.y1.toFixed(2)})->(${l.x2.toFixed(2)},${l.y2.toFixed(2)}) w${l.w.toFixed(2)} L${l.L}`);
const objs=(await eda.pcb_PrimitiveObject.getAll()).length;
return {log,rb,rbe,drcTotal:drc.totalCount,groups:(drc.groups||[]).map(g=>({n:g.name,c:g.count})),violations:(drc.violations||[]).slice(0,12).map(v=>JSON.stringify(v).slice(0,220)),saved:sv,nLines:lines.length,mono,objs};

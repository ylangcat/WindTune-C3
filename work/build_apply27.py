# -*- coding: utf-8 -*-
import json, silk26, b26
ops=json.load(open('ops27.json',encoding='utf-8'))
DES={d:[round(x,3),round(y,3)] for d,(x,y) in silk26.DES.items()}
STR=[]
for s in silk26.S:
    STR.append({'t':s['t'],'x':round(s['x'],3),'y':round(s['y'],3),'fs':s['fs'],'lw':s['lw'],'L':s['L'],'rot':s.get('rot',0)})
comps={c['d']:c['id'] for c in json.load(open('live_s11.json',encoding='utf-8'))['value']['comps']}
payload={'rmLines':ops['rmLines'],'moves':[[comps[d],d,x,y,r] for d,x,y,r in ops['move']],
         'segs':[[n,L,*pts_flat,w] for (n,L,w,pts) in ops['new'] for pts_flat in [[v for p in pts for v in p]]],
         'viaNew':ops['viaNew'],'DES':DES,'STR':STR}
js='const ops='+json.dumps(payload,ensure_ascii=False)+';\n'+r'''
const M=39.3700787;
const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,400));
const out={steps:[]};
// 1) delete old lines
let dl=0,derr=[];
for(const id of ops.rmLines){
  try{ await eda.pcb_PrimitiveLine.delete([id]); dl++; }catch(e){ derr.push(id+':'+String(e).slice(0,50)); }
}
out.steps.push('delLines '+dl+'/'+ops.rmLines.length+' '+derr.join('|'));
// 2) move components (and their pads follow)
for(const mv of ops.moves){
  try{ await eda.pcb_PrimitiveComponent.modify(mv[0],{x:mv[2]*M,y:mv[3]*M,rotation:mv[4]}); out.steps.push('moved '+mv[1]); await new Promise(r=>setTimeout(r,250)); }
  catch(e){ out.steps.push('moveERR '+mv[1]+' '+String(e).slice(0,100)); }
}
await new Promise(r=>setTimeout(r,400));
// 3) new lines
let lok=0,lerr=[];
for(const s of ops.segs){
  try{ await eda.pcb_PrimitiveLine.create(s[0],s[1],s[2]*M,s[3]*M,s[4]*M,s[5]*M,s[6]*M,false); lok++; }
  catch(e){ lerr.push(s[0]+' '+String(e).slice(0,90)); }
  await new Promise(r=>setTimeout(r,120));
}
out.steps.push('newLines '+lok+'/'+ops.segs.length+' '+lerr.slice(0,3).join('|'));
// 4) replace via
try{ await eda.pcb_PrimitiveVia.delete(['15c45c7dc5a2e7d4']); out.steps.push('delVia'); }catch(e){ out.steps.push('delViaERR '+String(e).slice(0,80)); }
try{ await eda.pcb_PrimitiveVia.create(ops.viaNew.net,ops.viaNew.x*M,ops.viaNew.y*M,ops.viaNew.drill*M,ops.viaNew.d*M); out.steps.push('newVia'); }catch(e){ out.steps.push('viaERR '+String(e).slice(0,100)); }
// 5) silk strings rebuild
let olds=await eda.pcb_PrimitiveString.getAll()||[];
for(const s of olds){ try{ await eda.pcb_PrimitiveString.delete(s.primitiveId); }catch(e){} }
await new Promise(r=>setTimeout(r,400));
let sok=0,serr=[];
for(const s of ops.STR){
  try{ await eda.pcb_PrimitiveString.create(s.L,s.x*M,s.y*M,s.t,'default',s.fs*M,s.lw*M,3,s.rot||0,false,0,false,false); sok++; }
  catch(e){ serr.push(s.t+':'+String(e).slice(0,40)); }
}
out.steps.push('strs '+sok+'/'+ops.STR.length+' '+serr.slice(0,3).join('|'));
// 6) designators
let comps=await eda.pcb_PrimitiveComponent.getAll()||[];
let attrs=await eda.pcb_PrimitiveAttribute.getAll()||[];
let aok=0;
for(const c of comps){
  const p=ops.DES[c.designator]; if(!p) continue;
  const da=attrs.find(a=>a.parentPrimitiveId===c.primitiveId&&a.key==='Designator');
  if(!da) continue;
  try{ await eda.pcb_PrimitiveAttribute.modify(da.primitiveId,{x:p[0]*M,y:p[1]*M,fontSize:0.7*M,lineWidth:0.1*M}); aok++; }catch(e){}
}
out.steps.push('des '+aok);
// verify moved comps/pads
const chk={};
for(const c of comps){
  if(['R7','R8','C7','C21'].includes(c.designator)){
    const pins=await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId)||[];
    chk[c.designator]={x:+(c.x/M).toFixed(3),y:+(c.y/M).toFixed(3),rot:c.rotation,pins:pins.map(p=>({n:String(p.padNumber),net:p.net,x:+(p.x/M).toFixed(3),y:+(p.y/M).toFixed(3)}))};
  }
}
out.chk=chk;
// verify outline
const pls=await eda.pcb_PrimitivePolyline.getAll()||[];
const po=pls.find(q=>q.layer===11);
out.outlinePts=po&&po.polygon&&po.polygon.polygon?po.polygon.polygon.filter(v=>typeof v==='number').length/2:null;
out.counts={comps:comps.length,pads:(await eda.pcb_PrimitivePad.getAll()||[]).length,lines:(await eda.pcb_PrimitiveLine.getAll()||[]).length,vias:(await eda.pcb_PrimitiveVia.getAll()||[]).length,strs:(await eda.pcb_PrimitiveString.getAll()||[]).length};
// 7) rebuild pours & save
await new Promise(r=>setTimeout(r,500));
try{ await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); out.steps.push('rebuild'); }catch(e){ out.steps.push('rebuildERR '+String(e).slice(0,100)); }
await new Promise(r=>setTimeout(r,22000));
try{
  const dr=await eda.pcb_Drc.checkDetailed({includeGroups:false});
  out.drc=dr.totalCount; out.drcItems=(dr.violations||[]).map(v=>v.ruleName+'/'+v.errorType+' @'+(v.position||v.obj1Type||''));
}catch(e){ out.drcERR=String(e).slice(0,150); }
try{ await eda.pcb_Document.save(); out.saved=true; }catch(e){ out.saved=String(e).slice(0,120); }
return out;
'''
open('APPLY27.js','w',encoding='utf-8').write(js)
print('wrote APPLY27.js', len(js))

# -*- coding: utf-8 -*-
import json, silk26
DES={d:[round(x,3),round(y,3)] for d,(x,y) in silk26.DES.items()}
STR=[{'t':s['t'],'x':round(s['x'],3),'y':round(s['y'],3),'fs':s['fs'],'lw':s['lw'],'L':s['L'],'rot':s.get('rot',0)} for s in silk26.S]
payload={'DES':DES,'STR':STR}
js='const ops='+json.dumps(payload,ensure_ascii=False)+';\n'+r'''
const M=39.3700787, PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB); await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,400));
const out={steps:[]};
// 1) rebuild all strings
let olds=await eda.pcb_PrimitiveString.getAll()||[];
let deleted=0, derr=[];
for(const s of olds){
  try{ await eda.pcb_PrimitiveString.delete(s.primitiveId); deleted++; }catch(e){ derr.push(String(e).slice(0,40)); }
}
out.steps.push('delStrings '+deleted+'/'+olds.length+' '+derr.slice(0,2).join('|'));
await new Promise(r=>setTimeout(r,500));
let sok=0, serr=[];
for(const s of ops.STR){
  try{
    await eda.pcb_PrimitiveString.create(s.L,s.x*M,s.y*M,s.t,'default',s.fs*M,s.lw*M,3,s.rot||0,false,0,false,false);
    sok++;
  }catch(e){ serr.push(s.t+':'+String(e).slice(0,40)); }
  if(sok%5===0) await new Promise(r=>setTimeout(r,60));
}
await new Promise(r=>setTimeout(r,600));
const nowStrs=await eda.pcb_PrimitiveString.getAll()||[];
out.steps.push('newStrings '+nowStrs.length+'/'+ops.STR.length+' err='+serr.slice(0,3).join('|'));
// 2) designators: set all to rotation 0 and new positions
const comps=await eda.pcb_PrimitiveComponent.getAll()||[];
const attrs=await eda.pcb_PrimitiveAttribute.getAll()||[];
let dok=0, derr2=[], missing=[];
for(const c of comps){
  const p=ops.DES[c.designator]; if(!p){ missing.push(c.designator); continue; }
  const da=attrs.find(a=>a.parentPrimitiveId===c.primitiveId&&a.key==='Designator');
  if(!da){ missing.push(c.designator+'*'); continue; }
  try{
    await eda.pcb_PrimitiveAttribute.modify(da.primitiveId,{x:p[0]*M,y:p[1]*M,fontSize:0.7*M,lineWidth:0.1*M,rotation:0});
    dok++;
  }catch(e){ derr2.push(c.designator+':'+String(e).slice(0,50)); }
  await new Promise(r=>setTimeout(r,40));
}
out.steps.push('des '+dok+'/'+comps.length+' missing='+missing.join(',')+' err='+derr2.slice(0,3).join('|'));
await new Promise(r=>setTimeout(r,500));
// 3) readback
const attrs2=await eda.pcb_PrimitiveAttribute.getAll()||[];
const comps2=await eda.pcb_PrimitiveComponent.getAll()||[];
out.rotBad=[]; out.desPos={};
for(const c of comps2){
  const da=attrs2.find(a=>a.parentPrimitiveId===c.primitiveId&&a.key==='Designator');
  if(!da) continue;
  if((da.rotation||0)!==0) out.rotBad.push(c.designator+':'+da.rotation);
  out.desPos[c.designator]=[+(da.x/M).toFixed(2),+(da.y/M).toFixed(2),da.rotation||0];
}
const strs2=await eda.pcb_PrimitiveString.getAll()||[];
out.strCount=strs2.length; out.bottom=strs2.filter(s=>s.layer===4).map(s=>[s.text,+(s.x/M).toFixed(1),+(s.y/M).toFixed(1)]);
out.plus=[strs2.filter(s=>s.layer===3&&s.text==='+').map(s=>[+(s.x/M).toFixed(2),+(s.y/M).toFixed(2)])];
out.sampleStrs=strs2.filter(s=>['ESP32-C3','100kΩ','100nF','10kΩ','1uF','100uF','10uF'].includes(s.text)&&s.layer===3).map(s=>[s.text,+(s.x/M).toFixed(2),+(s.y/M).toFixed(2)]).slice(0,25);
// 4) save & drc
try{ const dr=await eda.pcb_Drc.checkDetailed({includeGroups:false}); out.drc=dr.totalCount; out.drcRules=(dr.violations||[]).map(v=>v.ruleName+'/'+v.errorType); }catch(e){ out.drcERR=String(e).slice(0,120); }
try{ await eda.pcb_Document.save(); out.saved=true; }catch(e){ out.saved=String(e).slice(0,100); }
out.counts={comps:comps2.length,pads:(await eda.pcb_PrimitivePad.getAll()||[]).length,lines:(await eda.pcb_PrimitiveLine.getAll()||[]).length,strs:strs2.length};
return out;
'''
open('APPLY_SILK28.js','w',encoding='utf-8').write(js)
print('wrote', len(js), 'strs', len(STR))

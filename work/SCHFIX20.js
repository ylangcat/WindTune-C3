const PAGE='e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE,30000);
await new Promise(r=>setTimeout(r,800));
const proj=await eda.dmt_Project.getCurrentProjectInfo();
const id={projectId:proj.uuid,schematicName:'FM主板原理图_主图',pageName:'P1'};
const log=[];
// 1) 删除 U1 4/5 脚（GPIO8/9）上的旧 SDA/SCL 导线
for(const pid of ['20c8309a080ef01d','e4b943e2bd136c47']){
  try{ const r=await eda.sch_SourcePrimitiveWire.remove({...id,primitiveId:pid}); log.push('del '+pid.slice(0,8)+' ok='+(r&&r.ok)); }
  catch(e){ log.push('delERR '+String(e).slice(0,120)); }
  await new Promise(r=>setTimeout(r,300));
}
// 2) 在 U1 3 脚（GPIO7）与 6 脚（GPIO10）上重连 SDA/SCL
for(const [y,net] of [[695,'SDA'],[665,'SCL']]){
  try{
    const w=await eda.sch_SourcePrimitiveWire.add({...id,line:[421,y,445,y],net}); log.push('wire '+net+' ok='+(w&&w.ok));
    const l=await eda.sch_SourcePrimitiveAttribute.addNetLabel({...id,x:421,y,net}); log.push('label '+net+' ok='+(l&&l.ok));
  }catch(e){ log.push('addERR '+net+' '+String(e).slice(0,120)); }
  await new Promise(r=>setTimeout(r,300));
}
// 3) C26 两脚补线：1=+3V3，2=GND
for(const [x1,x2,y,net,lx] of [[1006,1030,960,'+3V3',1018],[1070,1094,960,'GND',1082]]){
  try{
    const w=await eda.sch_SourcePrimitiveWire.add({...id,line:[x1,y,x2,y],net}); log.push('wire C26 '+net+' ok='+(w&&w.ok));
    const l=await eda.sch_SourcePrimitiveAttribute.addNetLabel({...id,x:lx,y,net}); log.push('label C26 '+net+' ok='+(l&&l.ok));
  }catch(e){ log.push('addERR C26 '+net+' '+String(e).slice(0,120)); }
  await new Promise(r=>setTimeout(r,300));
}
// 4) 落盘 + 画布一致 + 重开验证
let sav='n/a'; try{ sav=JSON.stringify(await eda.sch_Document.save()).slice(0,80); }catch(e){ sav='ERR '+String(e).slice(0,80); }
try{ await eda.sch_SourceDocument.waitForPersistReady({projectId:proj.uuid,timeoutMs:30000}); }catch(e){ log.push('persist '+String(e).slice(0,80)); }
try{ await eda.sch_Document.waitForAllDocsConsistent({timeoutMs:30000}); }catch(e){ log.push('consistent '+String(e).slice(0,80)); }
await new Promise(r=>setTimeout(r,1500));
try{ await eda.dmt_EditorControl.closeDocument(PAGE); }catch(e){}
await new Promise(r=>setTimeout(r,800));
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE,30000);
await new Promise(r=>setTimeout(r,1200));
const t=String(await eda.sch_Netlist.getNetlist('Protel2'));
const blocks=[...t.matchAll(/\(\r?\n([^\r\n]+)\r?\n([\s\S]*?)\r?\n\)/g)];
let nets=0,pins=0, bad=[], c26=[], sda=null, scl=null;
for(const b of blocks){
  const net=b[1].trim(); nets++;
  const ps=[...b[2].matchAll(/^([A-Z]{1,3}\d+)-([0-9A-Z]+)\b/gm)].map(m=>m[1]+'.'+m[2]);
  pins+=ps.length;
  if(/^U1\.(3|4|5|6)$/.test(ps.join(','))){}
  for(const p of ps){ if(/^U1\.(3|4|5|6)$/.test(p)) bad.push(net+':'+p); if(p.startsWith('C26')) c26.push(net+':'+p); }
  if(net==='SDA') sda=ps; if(net==='SCL') scl=ps;
}
return {log,sav,nets,pins,sda,scl,c26,u1pins:bad};

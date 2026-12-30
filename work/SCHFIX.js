// 原理图与 PCB 对齐：BAT_NEG 标签（J1.2 / U5.3）与 C25.1 的 VSYS_BULK -> VSYS
const PAGE='e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE,30000);
await new Promise(r=>setTimeout(r,1000));
const proj=await eda.dmt_Project.getCurrentProjectInfo();
const id={projectId:proj.uuid,schematicName:'FM主板原理图_主图',pageName:'P1'};
const jobs=[
  ['BAT_NEG (J1.2)','873df33789191471','BAT_NEG'],
  ['BAT_NEG (U5.3)','446d78e70cdb96ca','BAT_NEG'],
  ['VSYS (C25.1)','6319ca1f01362b6e','VSYS'],
];
const log=[],err=[];
for(const [name,pid,net] of jobs){
  try{ const r=await eda.sch_SourcePrimitiveAttribute.updateNetLabel({...id,primitiveId:pid,net}); log.push(name+' ok='+JSON.stringify(r).slice(0,80)); }
  catch(e){ err.push(name+' '+String(e).slice(0,150)); }
  await new Promise(r=>setTimeout(r,250));
}
await eda.sch_SourceDocument.waitForPersistReady({projectId:proj.uuid,timeoutMs:60000}).catch(()=>{});
await eda.sch_Document.waitForAllDocsConsistent({timeoutMs:30000}).catch(()=>{});
const t=String(await eda.sch_Netlist.getNetlist('Protel2'));
const lines=t.replace(/\r/g,'').split('\n').map(s=>s.trim()).filter(Boolean);
const i0=lines.indexOf('(');
const nets=lines.slice(i0).filter(s=>/^(BAT_NEG|VSYS|VSYS_BULK|GND)$/.test(s));
const pick={}; let cur=null;
for(const l of lines.slice(i0)){ if(l==='('){cur=null;continue;} if(l===')'){cur=null;continue;} if(cur===null){cur=l;pick[cur]=[];continue;} pick[cur].push(l.split(' ')[0]); }
const out={log,err};
for(const n of ['BAT_NEG','VSYS','VSYS_BULK']) out[n]=pick[n]||null;
out.GND_has= (pick['GND']||[]).filter(x=>/^(J1-2|U5-3)$/.test(x));
out.netCount=Object.keys(pick).length;
return out;

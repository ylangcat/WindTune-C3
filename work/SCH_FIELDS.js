const PAGE='e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE,30000);
await new Promise(r=>setTimeout(r,800));
const cs=await eda.sch_PrimitiveComponent.getAll();
const c4=cs.find(x=>x.designator==='C4');
const comp=c4.component;
const info={keys:Object.keys(c4), compType:typeof comp, compKeys: comp?Object.keys(comp):null, compStr:String(comp)};
try{ info.compJson=JSON.stringify(comp); }catch(e){ info.jerr=String(e); }
try{ info.uuid=comp.uuid; info.lib=comp.libraryUuid; }catch(e){ info.uerr=String(e); }
if(comp&&typeof comp==='object'){ for(const k of Object.keys(comp)){ let v=comp[k]; info['k_'+k]=typeof v==='object'?(v&&v.uuid?('obj uuid='+v.uuid+' name='+v.name):String(v)):String(v); } }
return info;

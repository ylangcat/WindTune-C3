await eda.dmt_EditorControl.openDocument('5a0ce3175f7b723a');
await eda.dmt_EditorControl.waitForDocumentReady('5a0ce3175f7b723a',30000);
await new Promise(r=>setTimeout(r,500));
let drc=await eda.pcb_Drc.checkDetailed({includeGroups:false});
const out={drcState:drc&&drc.state,total:drc&&drc.totalCount};
try{
  const fails=(drc.failedItems||drc.violations||[]).map(v=>({type:v.type||v.errorType||v.ruleName||v.title, msg:String(v.message||v.description||v.title||'').slice(0,160), net:v.net||null, layer:v.layer||null, x:v.x!=null?Math.round(v.x/39.3700787*100)/100:null, y:v.y!=null?Math.round(v.y/39.3700787*100)/100:null}));
  out.fails=fails.slice(0,30);
}catch(e){ out.err=String(e); out.raw=JSON.stringify(drc).slice(0,1200); }
try{ const ns=await eda.pcb_Net.getAll(); out.nets=ns.length; out.netSample=ns.slice(0,3).map(n=>JSON.stringify(n).slice(0,120)); }catch(e){ out.netErr=String(e).slice(0,100); }
return out;

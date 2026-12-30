const PAGE='e98faaf326b0ff2a';
const proj=await eda.dmt_Project.getCurrentProjectInfo();
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE,30000);
await new Promise(r=>setTimeout(r,800));
const out={};
const cs=await eda.sch_PrimitiveComponent.getAll();
out.comps=cs.length; out.c26=cs.filter(c=>c.designator==='C26').map(c=>({x:c.x,y:c.y,uid:c.uniqueId,aip:c.addIntoPcb}));
const ws=await eda.sch_PrimitiveWire.getAll();
out.wires=ws.length;
out.near=ws.filter(w=>{const l=w.line||[];for(let i=0;i<l.length;i+=2){if(l[i]>=990&&l[i]<=1115&&Math.abs(l[i+1]-960)<2)return true;}return false;}).map(w=>({id:w.primitiveId,net:w.net||'',line:w.line}));
const at=await eda.sch_PrimitiveAttribute.getAll();
out.attrsNear=at.filter(a=>a.x>=990&&a.x<=1115&&a.y>=940&&a.y<=980).map(a=>({k:a.key,v:String(a.value||'').slice(0,16),x:a.x,y:a.y,net:a.net||''}));
try{ const sw=await eda.sch_SourcePrimitiveWire.getAll({projectId:proj.uuid,schematicName:'FM主板原理图_主图',pageName:'P1'}); out.srcWires=(sw||[]).length; out.srcNear=(sw||[]).filter(w=>{const l=w.line||[];for(let i=0;i<l.length;i+=2){if(l[i]>=990&&l[i]<=1115&&Math.abs(l[i+1]-960)<2)return true;}return false;}).map(w=>({net:w.net,line:w.line,id:w.primitiveId})); }catch(e){ out.srcErr=String(e).slice(0,200); }
return out;

const PAGE='e98faaf326b0ff2a';
try{ await eda.dmt_EditorControl.closeDocument(PAGE); }catch(e){}
await new Promise(r=>setTimeout(r,2000));
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE,30000);
await new Promise(r=>setTimeout(r,2500));
let t=String(await eda.sch_Netlist.getNetlist('Protel2'));
const has=t.includes('C26');
let c26=null;
try{ const cs=await eda.sch_PrimitiveComponent.getAll(); const c=cs.find(x=>x.designator==='C26'); c26=c?{x:c.x,y:c.y,id:c.primitiveId}:null; }catch(e){ c26='ERR '+String(e).slice(0,100); }
const m=t.match(/\(\s*\+3V3[^)]*\)/); 
return {has,len:t.length,c26,v3:(m?m[0].replace(/\s+/g,' ').slice(0,400):null)};

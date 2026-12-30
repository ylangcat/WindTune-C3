const PAGE='e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE,30000);
await new Promise(r=>setTimeout(r,1500));
const out={};
for(const fn of ['sch_PrimitiveWire','sch_SourcePrimitiveWire','sch_SourcePrimitiveAttribute','sch_PrimitiveAttribute','sch_PrimitiveNetLabel']){
  try{ const o=eda[fn]; out[fn]=o?Object.keys(o):'no'; }catch(e){ out[fn]='ERR '+String(e).slice(0,80); }
}
try{ const w=await eda.sch_PrimitiveWire.getAll(); out.nW=w.length; out.wSample=w.slice(0,3).map(x=>({k:Object.keys(x)})); 
  out.wNear=w.filter(x=>Math.abs((x.startX??x.x1??0)-445)<60 && Math.abs((x.startY??x.y1??0)-695)<60).map(x=>{const o={};for(const k of Object.keys(x)){const v=x[k];if(typeof v!=='object'&&v!=null&&String(v).length<40)o[k]=v;}return o;});
}catch(e){ out.wErr=String(e).slice(0,150); }
try{ const a=await eda.sch_PrimitiveAttribute.getAll(); out.nA=a.length; out.aNear=a.filter(x=>Math.abs((x.x??0)-445)<60 && Math.abs((x.y??0)-695)<60).map(x=>{const o={};for(const k of ['primitiveId','key','value','x','y','net','name']){if(x[k]!=null)o[k]=x[k];}return o;}); }catch(e){ out.aErr=String(e).slice(0,150); }
return out;

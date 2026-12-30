const out=[];
for(const arg of [{apply:true},{force:true,apply:true},true]){
 try{ const r=await eda.pcb_Document.importChanges(arg); out.push({arg:JSON.stringify(arg),r:String(r).slice(0,80)}); }catch(e){ out.push({arg:JSON.stringify(arg),e:String(e).slice(0,120)}); }
}
await new Promise(x=>setTimeout(x,2500));
const d=await eda.pcb_Drc.checkDetailed({});
return {out,drc:d.totalCount};
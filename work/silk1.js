const M=39.3700787;
const log=[];
const del=['381949069451076f','4f1c788b5e798b0a','61870a98e6aeb640','6d71f25b6a2fdc07','5d305eb35c1d7bbb'];
for(const id of del){ try{ await eda.pcb_PrimitiveString.delete(id); log.push({del:id}); }catch(e){ log.push({err:String(e).slice(0,80),id}); } }
try{ await eda.pcb_PrimitiveString.modify('3c098165afeb71dc',{x:66.04*M,y:41.0*M}); log.push('move SPK 4-8R'); }catch(e){ log.push({mv:String(e).slice(0,100)}); }
await new Promise(r=>setTimeout(r,500));
const st=await eda.pcb_PrimitiveString.getAll();
log.push({n:st.length});
return log;

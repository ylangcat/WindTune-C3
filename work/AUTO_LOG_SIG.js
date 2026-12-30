let r={};
try{ const s=await eda.pcb_Document.getAutoJobStatus('autoroute-2'); r.status=s; }catch(e){ r.serr=String(e).slice(0,200); }
try{ const l=await eda.pcb_Document.getAutoJobLog('autoroute-2'); r.log=JSON.stringify(l).slice(0,1500); }catch(e){ r.lerr=String(e).slice(0,200); }
return r;

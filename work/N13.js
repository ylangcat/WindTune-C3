const r=[];
try{ await eda.pcb_Document.save(); r.push('saved'); }catch(e){ r.push('save err '+String(e).slice(0,80)); }
await new Promise(z=>setTimeout(z,1500));
return {r};

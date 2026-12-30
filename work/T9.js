const r=[];
try{ await eda.pcb_Document.save(); r.push('saved'); }catch(e){ r.push('save err '+String(e).slice(0,90)); }
await new Promise(z=>setTimeout(z,1200));
return {r};

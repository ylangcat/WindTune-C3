const docs=[];
try{ await eda.pcb_Document.save(); docs.push('saved'); }catch(e){ docs.push('err '+String(e).slice(0,60)); }
return {docs};

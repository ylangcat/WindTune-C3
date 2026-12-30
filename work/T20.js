const keys=Object.keys(eda).filter(k=>/net|doc|sch|dmt|project/i.test(k));
const out={keys};
try{
  const docs=await eda.dmt_Document.getAll();
  out.docs=(docs||[]).map(d=>({id:d.documentId||d.primitiveId,name:d.name||d.title,type:d.docType||d.type}));
}catch(e){ out.docsErr=String(e).slice(0,90); }
try{
  const pads=await eda.pcb_PrimitivePad.getAll();
  const c1=pads.filter(p=>p.net==='AUDIO_L');
  out.c1=p1(c1);
}catch(e){ out.c1Err=String(e).slice(0,90); }
function p1(a){ return a.map(p=>({id:p.primitiveId,net:p.net,n:p.padNumber,x:+(p.x/39.3700787).toFixed(2),y:+(p.y/39.3700787).toFixed(2)})); }
return out;

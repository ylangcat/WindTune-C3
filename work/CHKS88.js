const all=await eda.pcb_PrimitiveString.getAll();
await eda.pcb_Document.save();
return {total:all.length,L3:all.filter(s=>s.layer===3).length,L4:all.filter(s=>s.layer===4).length,txt:all.slice(0,40).map(s=>s.text)};

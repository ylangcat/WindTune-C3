try{ await eda.pcb_PrimitiveVia.delete('9c4d6ceb327ace1a'); }catch(e){}
await new Promise(r=>setTimeout(r,600));
return (await eda.pcb_PrimitiveVia.getAll()).length;
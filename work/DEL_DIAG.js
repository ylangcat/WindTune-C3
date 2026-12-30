const ids=['fa801d5c9688b7c1','d89ebb75e7e782e4','1d0387cd9a6f5384','1809bf282936a941'];
for(const id of ids){ try{ await eda.pcb_PrimitiveObject.delete([id]); }catch(e){} }
await new Promise(r=>setTimeout(r,300));
const left=await eda.pcb_PrimitiveObject.getAllPrimitiveId();
return {left:(left||[]).length};

const zs=await eda.pcb_PrimitiveRegion.getAll();
return zs.map(z=>({id:z.primitiveId,name:z.regionName,L:z.layer,rt:z.ruleType,lw:z.lineWidth}));

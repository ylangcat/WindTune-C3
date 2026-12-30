const U=39.3700787;
const zs=await eda.pcb_PrimitiveRegion.getAll();
return zs.map(z=>({id:z.primitiveId,layer:z.layer,ruleType:z.ruleType,
  keys:Object.keys(z),
  poly:JSON.stringify(z.complexPolygon).slice(0,900)}));

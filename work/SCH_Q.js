const PAGE='e98faaf326b0ff2a';
const cs=await eda.sch_PrimitiveComponent.getAll();
return cs.filter(c=>c.designator==='C26'||c.x>=980).map(c=>({d:c.designator,x:c.x,y:c.y,rot:c.rotation,id:c.primitiveId}));

const U=39.3700787, mm=v=>+(v/U).toFixed(4);
const comps=(await eda.pcb_PrimitiveComponent.getAll()).map(c=>({d:c.designator,x:mm(c.x),y:mm(c.y),rot:c.rotation||0,fp:(c.footprint&&c.footprint.name)||'',id:c.primitiveId}));
const near=comps.filter(c=>c.x>68&&c.x<99&&c.y>3&&c.y<32);
const pads=(await eda.pcb_PrimitivePad.getAll()).map(p=>({id:p.primitiveId,c:p.componentId?'comp':'free',n:String(p.padNumber),net:p.net||'',x:mm(p.x),y:mm(p.y),L:p.layer,pad:p.pad||null}));
const padsNear=pads.filter(p=>p.x>68&&p.x<99&&p.y>3&&p.y<32).sort((a,b)=>a.y-b.y||a.x-b.x);
return {near, padsNear, all:[...new Set(comps.map(c=>c.d))].sort()};

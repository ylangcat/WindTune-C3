const at=await eda.sch_PrimitiveAttribute.getAll();
const near=at.filter(a=>a.x>400&&a.x<500&&a.y>640&&a.y<720).map(a=>({id:a.primitiveId,key:a.key,val:a.value,net:a.net,x:Math.round(a.x*10)/10,y:Math.round(a.y*10)/10,pid:a.parentPrimitiveId||null}));
const keys={}; for(const a of near) keys[a.key]=(keys[a.key]||0)+1;
return {keys,near:near.filter(a=>!['Pin Name','Pin Number','Pin Type','Name','Footprint','Designator','Symbol','Device','Add into BOM','Convert to PCB','Channel ID','Group ID','Reuse Block','Description','PCB Layer','Supplier','Supplier Part','Manufacturer','Manufacturer Part','Supplier Footprint','LCSC Part Name','JLCPCB Part Class','Datasheet','Unique ID','3D Model','3D Model Title','3D Model Transform'].includes(a.key))};

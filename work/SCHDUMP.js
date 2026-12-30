const PAGE='e98faaf326b0ff2a';
const w=(await eda.sch_PrimitiveWire.getAll()).filter(x=>{const l=x.line||[];return l[0]>430&&l[0]<490&&l[1]>650&&l[1]<720;}).map(x=>({id:x.primitiveId,line:x.line,net:x.net}));
const a=(await eda.sch_PrimitiveAttribute.getAll()).filter(x=>x.x>430&&x.x<500&&x.y>650&&x.y<720).map(x=>({id:x.primitiveId,key:x.key,val:x.value,x:Math.round(x.x*10)/10,y:Math.round(x.y*10)/10,pid:x.parentPrimitiveId||null}));
return {w,a};

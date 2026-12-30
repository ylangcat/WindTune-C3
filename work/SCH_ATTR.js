const at=await eda.sch_PrimitiveAttribute.getAll();
const keys={}; for(const a of at){ keys[a.key]=(keys[a.key]||0)+1; }
const near=(x0,x1,y0,y1)=>at.filter(a=>a.x>=x0&&a.x<=x1&&a.y>=y0&&a.y<=y1).map(a=>({k:a.key,v:String(a.value||'').slice(0,30),x:Math.round(a.x*10)/10,y:Math.round(a.y*10)/10,net:a.net||'',id:a.primitiveId,pid:a.parentPrimitiveId||null}));
return {keys, c25:near(1120,1230,580,740), j1u5:near(20,260,640,830)};

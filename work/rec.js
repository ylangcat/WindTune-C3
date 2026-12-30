try{ await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); }catch(e){}
await new Promise(r=>setTimeout(r,9000));
const d=await eda.pcb_Drc.checkDetailed({});
const U=39.3700787,mm=v=>+(v/U).toFixed(2);
const t={};
for(const x of (d.violations||[])){const k=x.errorType+'|'+x.obj1Type+'/'+x.obj2Type; t[k]=(t[k]||0)+1;}
return {drc:d.totalCount, kinds:t, tt:(d.violations||[]).filter(x=>x.obj1Type==='Track'&&x.obj2Type==='Track').slice(0,6).map(x=>({x:mm(x.position.x),y:mm(x.position.y),o1:x.obj1,o2:x.obj2,md:x.minDistance,c:x.clearance}))};
await new Promise(r=>setTimeout(r,3500));
const d=await eda.pcb_Drc.checkDetailed({});
const U=39.3700787,mm=v=>+(v/U).toFixed(2);
return {n:d.totalCount,state:d.state,v:(d.violations||[]).map(x=>({e:x.errorType,x:mm(x.position.x),y:mm(x.position.y),o1:x.obj1Type,o2:x.obj2Type}))};
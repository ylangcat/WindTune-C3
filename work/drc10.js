await new Promise(r=>setTimeout(r,3000));
const d=await eda.pcb_Drc.checkDetailed({});
const items=(d.violations||[]).map(x=>({e:x.errorType,o1:x.obj1,o1t:x.obj1Type,o2:x.obj2,o2t:x.obj2Type,rule:x.ruleName,exp:x.explanation}));
return {n:d.totalCount,items};
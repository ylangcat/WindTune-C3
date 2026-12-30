const res=[];
for (let i=0;i<5;i++){
  let d=null;
  try { d = await eda.pcb_Drc.checkDetailed({}); } catch(e){ res.push(['err',e.message]); continue; }
  const ids=((d.violations)||[]).map(x=>x.obj1+'|'+x.obj2+'|'+x.errorType);
  res.push([d.state, d.totalCount, ids]);
  await new Promise(r=>setTimeout(r,1500));
}
let simple=null; try { simple = await eda.pcb_Drc.check(false,false,false); } catch(e){}
return { res, simple };

const M=39.3700787;
const log=[];
try{
  const r = await eda.pcb_PrimitiveString.create({text:'SMA ANT', x:93.5*M, y:51.5*M, layer:3, fontSize:0.86*M});
  log.push({ok:1, r:JSON.parse(JSON.stringify(r,(k,v)=>typeof v==='function'?'[fn]':v)).slice(0,300)});
}catch(e){ log.push({e:String(e).slice(0,300)}); }
await new Promise(r=>setTimeout(r,400));
const st=await eda.pcb_PrimitiveString.getAll();
log.push({n:st.length, last:st.slice(-2).map(s=>({t:s.text,x:s.x,y:s.y}))});
return log;

const log=[], err=[];
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
// 本次操作产生的零长度重复段 + MONO 残留悬空段
const KILL=[
  '8169e9fc325e578a','77d578a4572d499e','45d1388c38725741','987eef1a947b55a3',
  '7660b1d75cc0d96f','e4fbda12a3be9e44'
];
for(const id of KILL){
  try{ await eda.pcb_PrimitiveLine.delete(id); log.push('del '+id.slice(0,8)); }
  catch(e){ err.push('del '+id.slice(0,8)+': '+String(e).slice(0,60)); }
  await sleep(150);
}
await sleep(600);
const all=await eda.pcb_PrimitiveLine.getAll()||[];
return {log, err, totalLines: all.length};

// U3(PAM8403) 裸焊盘编号对齐原理图 8 脚符号：L-IN(75.006)=3, ⊥GND(77.605)=2, 5V-(91.255)=2
const jobs=[['6e8d7e6ca9fc0223','2','GND@77.605'],['905a1d8193c4da1f','3','MONO@75.006']];
const log=[];
for(const [id,num,tag] of jobs){
  try{ const r=await eda.pcb_PrimitivePad.modify(id,{padNumber:num}); log.push(tag+' -> '+num+' ok='+JSON.stringify(r).slice(0,60)); }
  catch(e){ log.push(tag+' ERR '+String(e).slice(0,120)); }
  await new Promise(r=>setTimeout(r,200));
}
const pads=await eda.pcb_PrimitivePad.getAll();
const chk=[];
for(const id of ['4c05ca18e075669e','d8c1efa9f52ae0d7','6e8d7e6ca9fc0223','d7ad2acae6d58abe','905a1d8193c4da1f','f833bc53cb970284','b4f7535a4f2ce827','e8bc14ab591f955b','598a3d09b97611c4']){
  const p=pads.find(x=>x.primitiveId===id);
  chk.push(p? {n:p.padNumber,net:p.net,x:+(p.x/39.3700787).toFixed(3),y:+(p.y/39.3700787).toFixed(3)} : {id,miss:true});
}
await eda.pcb_Document.save();
return {log,chk};

const U=39.3700787, log=[], err=[];
const pads=await eda.pcb_PrimitivePad.getAll();
// R9 = 0805 @ (95,12.5) rot180 -> pads: 1 PAM_L @96, 2 MONO @94
const r9=pads.filter(p=>Math.abs(p.x/U-96)<0.15 && Math.abs(p.y/U-12.5)<0.15);
const out={r9:r9.map(p=>({id:p.primitiveId,net:p.net,n:p.padNumber}))};
if(r9.length===1){
  const p=r9[0];
  try{
    await eda.pcb_PrimitivePad.modify(p.primitiveId,{net:p.net});   // 同值写入，只测可写性
    log.push('write same-net OK');
    const back=(await eda.pcb_PrimitivePad.getAll()).find(q=>q.primitiveId===p.primitiveId);
    out.after=back?{net:back.net}:null;
  }catch(e){ err.push('write: '+String(e).slice(0,120)); }
}
return {...out, log, err};

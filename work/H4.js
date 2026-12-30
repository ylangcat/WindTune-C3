const M=39.3700787, X=v=>v*M, mm=v=>+(v/M).toFixed(3);
const log=[], err=[];
const mod=async(id,x,y,rot,tag)=>{
  try{
    const p={x:X(x),y:X(y)};
    if(rot!==undefined) p.rotation=rot;
    await eda.pcb_PrimitiveComponent.modify(id,p);
    log.push(tag+' -> '+x+','+y+(rot!==undefined?' rot'+rot:''));
  }catch(e){ err.push(tag+': '+e); }
};
// C1 / C2 归位（恢复 AUDIO_L / AUDIO_R 端点）
await mod('ae04aa0c0def8ea8',90.17,40.64,0,'C1');
await mod('367491538665ffe9',90.17,35.56,0,'C2');
// R9 / R10 归位并旋转 180°，使 PAM 焊盘朝右、MONO 焊盘朝左
await mod('acdd594c5332cf67',66.04,15.748,180,'R9');
await mod('65baa3ace5f9d884',66.04,19.812,180,'R10');

const comps=await eda.pcb_PrimitiveComponent.getAll();
const own=comps.map(c=>({id:c.primitiveId,d:c.designator,x:mm(c.x),y:mm(c.y),rot:c.rotation})).sort((a,b)=>b.id.length-a.id.length);
const dc=pid=>{ for(const c of own){ if((pid||'').indexOf(c.id)===0) return c.d; } return '?'; };
const pads=(await eda.pcb_PrimitivePad.getAll()).map(p=>({
  c:dc(p.primitiveId||''),n:String(p.padNumber),net:p.net||'',x:mm(p.x),y:mm(p.y)}));
return {log,err,
  comps:own.filter(c=>['C1','C2','R9','R10'].includes(c.d)),
  pads:pads.filter(p=>['C1','C2','R9','R10'].includes(p.c)).sort((a,b)=>(a.c+a.n).localeCompare(b.c+b.n))};

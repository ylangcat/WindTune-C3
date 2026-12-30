const PCB='5a0ce3175f7b723a'; const U=39.3700787;
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
const imgs=await eda.pcb_PrimitiveImage.getAll();
const tgt=imgs.filter(i=>i.layer===1||i.layer===5);
const rows=[];
async function setY(y){
  for(const im of tgt){ await eda.pcb_PrimitiveImage.modify(im.primitiveId,{y:y}); }
  await new Promise(r=>setTimeout(r,500));
}
for(const d of [0,0.3,0.5,0.65,0.8,1.0,1.2]){
  await setY(475+d*U);
  let s={d,ok:null};
  try{ const r=await eda.pcb_Drc.checkDetailed({}); s.total=r.totalCount;
    s.outline=(r.violations||[]).filter(v=>v.obj1Type==='Board Outline'||v.obj2Type==='Board Outline').map(v=>({y:+(v.position.y/U).toFixed(2)}));
    s.thpad=(r.violations||[]).filter(v=>/Pad/i.test((v.obj1Type||'')+(v.obj2Type||''))).map(v=>({x:+(v.position.x/U).toFixed(2),y:+(v.position.y/U).toFixed(2)}));
  }catch(e){ s.err=String(e).slice(0,120); }
  rows.push(s);
}
await setY(475);
return rows;

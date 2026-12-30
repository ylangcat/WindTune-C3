const PCB='5a0ce3175f7b723a'; const U=39.3700787;
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
const imgs=await eda.pcb_PrimitiveImage.getAll();
const tgt=imgs.filter(i=>i.layer===1||i.layer===5);
const out={tests:[]};
async function setAll(opt){ for(const im of tgt){ await eda.pcb_PrimitiveImage.modify(im.primitiveId,opt); } await new Promise(r=>setTimeout(r,500)); }
const oldW=1120, oldH=500;
for(const cfg of [{dTop:0.40,h:11.6},{dTop:0.45,h:11.4},{dTop:0.5,h:11.2}]){
  const h=cfg.h, top=cfg.dTop+h, w=oldW*h/oldH;
  await setAll({y:top*U, height:h*U, width:w*U});
  let s={cfg,top:+top.toFixed(2),w:+w.toFixed(2)};
  try{ const r=await eda.pcb_Drc.checkDetailed({}); s.total=r.totalCount;
    s.outline=(r.violations||[]).filter(v=>v.obj1Type==='Board Outline'||v.obj2Type==='Board Outline').length;
    s.pad=(r.violations||[]).filter(v=>/Pad/i.test((v.obj1Type||'')+(v.obj2Type||''))).map(v=>({x:+(v.position.x/U).toFixed(2),y:+(v.position.y/U).toFixed(2)}));
    const c=await eda.pcb_PrimitiveImage.getAll();
    s.geo=c.filter(i=>i.layer===1||i.layer===5).map(i=>({L:i.layer,x:i.x,y:i.y,w:i.width,h:i.height}));
  }catch(e){ s.err=String(e).slice(0,200); }
  out.tests.push(s);
}
// restore original
await setAll({x:75,y:475,width:oldW,height:oldH});
return out;

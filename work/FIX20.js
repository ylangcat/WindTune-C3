const PCB='5a0ce3175f7b723a'; const U=39.3700787;
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
const out={img:[],silk:null,drc:null};
// 1) 沉金图形：缩到 26.0 x 11.6 mm，上移让下沿距板边 0.40 mm（避开板框与 +5V TH 焊盘）
const imgs=await eda.pcb_PrimitiveImage.getAll();
const tgt=imgs.filter(i=>i.layer===1||i.layer===5);
const top=12.0, h=11.6, w=25.988, x=1.905;
for(const im of tgt){
  await eda.pcb_PrimitiveImage.modify(im.primitiveId,{x:x*U,y:top*U,width:w*U,height:h*U});
  await new Promise(r=>setTimeout(r,250));
  out.img.push({L:im.layer,id:im.primitiveId,x,y:top,w,h});
}
// 2) 补 J2 位号丝印（原先缺）
let strs=await eda.pcb_PrimitiveString.getAll();
let j2=strs.find(s=>s.text==='J2'&&s.layer===3);
if(!j2){
  const r=await eda.pcb_PrimitiveString.create(3, 64.2*U, 30.3*U, 'J2', 'default', 0.8*U, 0.15*U, 5, 0, false, 0, false, false);
  j2=r;
  out.silk={created:true,id:r&&r.primitiveId,x:64.2,y:30.3,fs:0.8,lw:0.15};
}else{ out.silk={created:false,id:j2.primitiveId}; }
await new Promise(r=>setTimeout(r,600));
try{ await eda.pcb_Document.save(); out.saved=true; }catch(e){ out.saveErr=String(e).slice(0,150); }
await new Promise(r=>setTimeout(r,800));
strs=await eda.pcb_PrimitiveString.getAll();
out.strs=strs.length;
try{ const d=await eda.pcb_Drc.checkDetailed({}); out.drc=d.totalCount;
  const c={}; for(const v of (d.violations||[])){ const k=v.errorType+' | '+(v.obj1Type||v.obj2Type); c[k]=(c[k]||0)+1; }
  out.brk=c;
}catch(e){ out.drcErr=String(e).slice(0,200); }
return out;

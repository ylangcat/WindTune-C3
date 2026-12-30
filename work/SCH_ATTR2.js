const at=await eda.sch_PrimitiveAttribute.getAll();
const rel=at.filter(a=>a.key==='Relevance'||a.key==='L'||a.key==='Name');
const w=await eda.sch_PrimitiveWire.getAll();
const wv=w.filter(x=>x.net==='VSYS_BULK'||x.net==='VSYS');
const out={relCount:at.filter(a=>a.key==='Relevance').length,
 rel:at.filter(a=>a.key==='Relevance').slice(0,12).map(a=>({x:Math.round(a.x*10)/10,y:Math.round(a.y*10)/10,v:String(a.value).slice(0,20),net:a.net||'',id:a.primitiveId,pid:a.parentPrimitiveId||null})),
 w: wv.map(x=>({id:x.primitiveId,net:x.net,line:x.line})),
 wkeys: w[0]?Object.keys(w[0]):null};
// net label primitives?
const classes={};
for(const n of ['sch_PrimitiveNetLabel','sch_PrimitiveNetFlag','sch_PrimitiveNetPort','sch_PrimitiveOffSheet','sch_PrimitiveJunction','sch_PrimitiveText']){
  try{ const o=eda[n]; const g=o&&o.getAll?await o.getAll():null; classes[n]=g?g.length:'noGetAll'; }catch(e){ classes[n]='ERR'; }
}
out.classes=classes;
return out;

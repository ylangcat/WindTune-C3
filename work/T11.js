const M=39.3700787, X=v=>v*M;
const pts=[[40.64,29.51],[40.3,29.4],[41.4,29.2],[40.64,23.16],[41.6,20.6]];
const out=[];
for(const p of pts){
  const r=await eda.pcb_Document.getPrimitiveAtPoint(X(p[0]),X(p[1]));
  const arr=Array.isArray(r)?r:(r?[r]:[]);
  out.push({at:p, n:arr.length, d:arr.map(z=>z?({t:z.primitiveType,id:String(z.primitiveId).slice(0,16),txt:z.text||'',L:z.layer}):null)});
}
// C6/C7 附近所有顶层丝印文本
const near=(await eda.pcb_PrimitiveString.getAll()).filter(s=>s.layer===3).map(s=>({t:s.text,x:+(s.x/M).toFixed(2),y:+(s.y/M).toFixed(2),fs:+(s.fontSize/M).toFixed(2)})).filter(s=>s.x>38&&s.x<45&&s.y>20&&s.y<31);
return {out, near};

const M=39.3700787, X=v=>v*M;
const pts=[[40.0,29.2],[40.4,29.0],[41.2,28.6],[40.6,29.4],[43.2,27.9],[42.5,24.0],[41.6,22.0]];
const out=[];
for(const p of pts){
  try{
    const r=await eda.pcb_Document.getPrimitiveAtPoint(X(p[0]),X(p[1]));
    const arr=Array.isArray(r)?r:(r?[r]:[]);
    out.push({at:p, n:arr.length, d:arr.map(z=>z?({t:z.primitiveType,id:z.primitiveId,txt:z.text||'',L:z.layer}):null)});
  }catch(e){ out.push({at:p,err:String(e).slice(0,80)}); }
}
const strs=(await eda.pcb_PrimitiveString.getAll()).filter(s=>s.layer===3 && (s.text==='C6'||s.text==='C7'));
return {out, mine:strs.map(s=>({id:s.primitiveId,t:s.text,x:+(s.x/M).toFixed(2),y:+(s.y/M).toFixed(2),fs:+(s.fontSize/M).toFixed(3),lw:+(s.lineWidth/M).toFixed(3)}))};

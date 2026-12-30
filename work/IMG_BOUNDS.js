const U=39.3700787, PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
const out={};
for(const [nm,api] of [['img','pcb_PrimitiveImage'],['pic','pcb_PrimitivePicture']]){
  if(!eda[api]) { out[nm]='noapi'; continue; }
  try{
    const arr=(await eda[api].getAll())||[];
    out[nm]=arr.map(s=>{
      const o={};
      for(const k in s){ const t=typeof s[k]; if(t!=='object'&&t!=='function') o[k]=s[k]; }
      o._k=Object.keys(s);
      const cp=s.complexPolygon;
      let desc=null;
      try{ desc=JSON.stringify(cp).slice(0,300); }catch(e){}
      return {o,cpKeys:cp?Object.keys(cp):null, cpSample:desc};
    });
  }catch(e){ out[nm]='ERR '+String(e).slice(0,120); }
}
return out;

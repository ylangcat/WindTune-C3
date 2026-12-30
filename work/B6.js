const out={};
try{
  const f=await eda.lib_Footprint.get('af35700933b3566c');
  out.fp=JSON.parse(JSON.stringify(f,(k,v)=>typeof v==='function'?'[fn]':v));
}catch(e){ out.getErr=String(e).slice(0,150); }
try{
  const s=await eda.lib_Footprint.getDocumentSource('af35700933b3566c');
  out.srcType=typeof s;
  out.src=typeof s==='string'? s.slice(0,3000) : JSON.parse(JSON.stringify(s,(k,v)=>typeof v==='function'?'[fn]':v));
}catch(e){ out.srcErr=String(e).slice(0,150); }
return out;

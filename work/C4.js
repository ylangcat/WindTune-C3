const out={};
const tryIt=async(name,fn)=>{ try{ const r=await fn(); out[name]={ok:1,v:(typeof r==='string')?r.slice(0,600):JSON.parse(JSON.stringify(r,(k,v)=>typeof v==='function'?'[fn]':v))}; }catch(e){ out[name]={ok:0,e:String(e).slice(0,200)}; } };
await tryIt('search', ()=>eda.lib_Footprint.search('MODULE_PAM8403'));
await tryIt('getObj', ()=>eda.lib_Footprint.get({uuid:'af35700933b3566c'}));
await tryIt('srcObj', ()=>eda.lib_Footprint.getDocumentSource({uuid:'af35700933b3566c'}));
return out;

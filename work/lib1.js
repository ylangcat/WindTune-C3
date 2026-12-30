const out={};
async function t(name, fn){ try{ const r=await fn(); out[name]={ok:true,n:Array.isArray(r)?r.length:typeof r,sample:Array.isArray(r)?r.slice(0,6):r}; }catch(e){ out[name]={ok:false,e:String(e).slice(0,200)}; } }
await t('kw_pam8403', ()=>eda.lib_Device.search('PAM8403'));
await t('kw_mod', ()=>eda.lib_Device.search('PAM8403 功放模块'));
await t('kw_bat', ()=>eda.lib_Device.batchSearchDevices(['PAM8403','功放模块']));
return out;

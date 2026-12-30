const out={};
async function t(n, fn){ try{ const r=await fn(); out[n]=(r||[]).slice(0,8).map(x=>({name:x.name,fp:x.footprintName,desc:(x.description||'').slice(0,50),l:x.supplierId})); }catch(e){ out[n]=String(e).slice(0,100); } }
await t('XH2P', ()=>eda.lib_Device.search('XH2.5 2P 卧式'));
await t('XH2P2', ()=>eda.lib_Device.search('CONN-SMD_2P-P2.50'));
await t('AMP', ()=>eda.lib_Device.search('音频功放模块 3W'));
await t('PAMMOD', ()=>eda.lib_Device.search('PAM8403模块'));
return out;

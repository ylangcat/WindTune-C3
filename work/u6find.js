const q = async (k) => { try { const r = await eda.lib_Device.search(k); return (r||[]).slice(0,8).map(x=>({n:x.name,u:x.uuid,lib:x.libraryUuid,lcsc:x.supplierId,fp:(x.footprint||{}).name, sym:(x.symbol||{}).name})); } catch(e){ return String(e).slice(0,80); } };
return { sx: await q('SX1308'), mt: await q('MT3608'), boost: await q('升压模块') };

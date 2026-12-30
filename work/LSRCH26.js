const out={};
try{ const r=await eda.lib_Device.searchByProperties({supplierId:'C14663'}, undefined, undefined, undefined, 5, 1); out.c14663=(r||[]).slice(0,3).map(x=>({name:x.name,fp:x.footprintName||x.footprint,uuid:x.uuid,lib:x.libraryUuid,sup:x.supplierId,props:(x.properties||[]).slice(0,14)})); }catch(e){ out.c14663e=String(e).slice(0,200); }
try{ const r=await eda.lib_Device.search('HDR-TH_4P-P2.54-V-M-1'); out.hdr=(r||[]).slice(0,8).map(x=>({name:x.name,fp:x.footprintName||x.footprint,uuid:x.uuid,lib:x.libraryUuid,sup:x.supplierId})); }catch(e){ out.hdre=String(e).slice(0,200); }
try{ const r=await eda.lib_Device.search('CL21B104KBCNNNC'); out.cl21=(r||[]).slice(0,6).map(x=>({name:x.name,fp:x.footprintName||x.footprint,uuid:x.uuid,lib:x.libraryUuid,sup:x.supplierId})); }catch(e){ out.cl21e=String(e).slice(0,200); }
return out;

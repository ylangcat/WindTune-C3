const out={};
for (const q of ['CL21B105','CL21A105','1uF 0805','C0805 1uF']) {
  try {
    const r = await eda.lib_Device.search(q);
    out[q] = (r||[]).slice(0,8).map(d=>({n:d.name, fp:d.footprint&&d.footprint.name, uuid:d.uuid, lu:d.footprint&&d.footprint.libraryUuid, lcsc:d.supplierId||d.lcsc||''}));
  } catch(e){ out[q]='ERR '+String(e).slice(0,120); }
}
return out;

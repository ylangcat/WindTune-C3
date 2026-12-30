const pick = async (k, fpPrefix) => {
  const r = await eda.lib_Device.search(k);
  const hit = (r||[]).filter(x => ((x.footprint||{}).name||'').startsWith(fpPrefix));
  return hit.slice(0,3).map(x=>({n:x.name,u:x.uuid,lcsc:x.supplierId,fp:(x.footprint||{}).name}));
};
return {
  r10k: await pick('10k 0805','R0805'),
  r100k: await pick('100k 0805','R0805'),
  c100u_th: await pick('100uF 10V','CAP-TH'),
  c100u_th2: await pick('铝电解 100uF','CAP-TH')
};

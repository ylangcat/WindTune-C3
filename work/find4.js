const r = await eda.lib_Device.search('100uF 10V 4x7');
const all = (await eda.lib_Device.search('100uF 10V'));
return {
  a: (r||[]).slice(0,5).map(x=>({n:x.name,u:x.uuid,lcsc:x.supplierId,fp:(x.footprint||{}).name})),
  b: (all||[]).map(x=>(x.footprint||{}).name).filter(f=>f&&f.includes('BD4')).slice(0,5)
};

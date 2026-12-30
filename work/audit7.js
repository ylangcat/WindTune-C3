const t = String(await eda.sch_Netlist.getNetlist('Protel2'));
const idx = t.lastIndexOf(']');
return { len: t.length, tail: t.slice(idx-1200) };

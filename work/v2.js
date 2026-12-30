const t = String(await eda.sch_Netlist.getNetlist('Protel2'));
const i = t.indexOf('(\r\n');
return { len:t.length, idx:i, tail: i>=0 ? t.slice(i, i+900) : t.slice(0,600) };

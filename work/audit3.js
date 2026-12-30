const t = String(await eda.sch_Netlist.getNetlist('Protel2'));
return { len: t.length, head: t.slice(0,1500), mid: t.slice(1500,4000) };

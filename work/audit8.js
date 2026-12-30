const t = String(await eda.sch_Netlist.getNetlist('Protel2'));
const start = t.indexOf('(\r\n');
const seg = start>=0 ? t.slice(start) : '';
const parts = seg.split(/\(\r\n/).filter(s=>s.trim());
const nets=[];
for (const p of parts){
  const body = p.replace(/\)\s*$/,'').trim();
  const lines = body.split(/\r?\n/).map(s=>s.trim()).filter(Boolean);
  if (!lines.length) continue;
  const name = lines[0];
  const pins=[];
  for (const l of lines.slice(1)){
    const m = l.match(/^([A-Za-z]+\d+)-(\S+)\s+/);
    if (m) pins.push(m[1]+'.'+m[2]);
  }
  nets.push({name,pins});
}
return { netCount: nets.length, nets };

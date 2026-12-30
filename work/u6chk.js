const U = 39.3700787, mm = v => +(v/U).toFixed(2);
const out = {};
for (const d of ['U6','U3','U7','U2','J2']) {
  const c = (await eda.pcb_PrimitiveComponent.getAll()).find(x=>x.designator===d);
  if (!c) { out[d]='not found'; continue; }
  let pads=[]; try { pads = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId); } catch(e){}
  out[d] = { at:[mm(c.x),mm(c.y)], rot:c.rotation, footprint:c.footprint||'', name:c.name||'',
             pads: pads.map(p=>({n:p.padNumber, net:p.net, at:[mm(p.x),mm(p.y)]})) };
}
// 网表里 U6 相关网络
let nl=''; try { nl = String(await eda.sch_Netlist.getNetlist('Protel2')); } catch(e){}
const start = nl.indexOf('(\r\n');
const parts = start>=0 ? nl.slice(start).split(/\)\(\r\n/).filter(s=>s.trim()) : [];
const u6nets = {};
for (const p of parts) {
  const ls = p.split('\r\n'); const net = (ls[0]||'').replace(/^\(/,'').trim();
  for (const l of ls.slice(1)) {
    const m = l.match(/^([A-Za-z]+\d+)-(\S+)\s+/);
    if (m && m[1]==='U6') { u6nets[net] = (u6nets[net]||[]).concat(m[2]); }
  }
}
out.netlistU6 = u6nets;
out.netlistTotal = parts.length;
return out;

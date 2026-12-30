const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
try { await eda.sch_Document.waitForAllDocsConsistent(); } catch(e){}
let t='';
for (let i=0;i<4;i++) {
  t = String(await eda.sch_Netlist.getNetlist('Protel2'));
  if (t.length>50) break;
  await new Promise(r=>setTimeout(r,1200));
}
const start = t.indexOf('(\r\n');
const parts = start>=0 ? t.slice(start).split(/\)\(\r\n/).filter(s=>s.trim()) : (t.indexOf('[\r\n')>=0 ? t.slice(t.indexOf('[\r\n')).split(/\]\r\n/).filter(s=>s.trim()) : []);
const nets=[];
for (const p of parts){
  const lines = p.split(/\r?\n/).map(s=>s.trim()).filter(Boolean);
  if (!lines.length) continue;
  const name = lines[0].replace(/^\(/,'');
  const pins=[];
  for (const l of lines.slice(1)){ const m=l.match(/^([A-Za-z]+\d+)-(\S+)\s+/); if(m) pins.push(m[1]+'.'+m[2]); }
  nets.push({name,pins});
}
const u6 = nets.filter(n=>n.pins.some(p=>p.startsWith('U6.')));
return { total: nets.length, u6, allNets: nets.map(n=>n.name), rawLen: t.length };

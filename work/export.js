const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(()=>{});
const t = String(await eda.sch_Netlist.getNetlist('Protel2'));
const i = t.indexOf('(\r\n');
const nets = i>=0 ? t.slice(i).split('(\r\n').filter(b=>b.trim()&&!b.includes('DESIGNATOR')) : [];
const clean = nets.map(b=>{
  const s = b.replace(/\s+/g,' ').trim().replace(/\)$/,'').trim();
  const parts = s.split(' ');
  const name = parts[0];
  const pins = [];
  for (let k=1;k<parts.length;k++){
    const m = parts[k].match(/^([A-Z]+\d+)-(.+)$/);
    if (m) pins.push(m[1]+'.'+m[2]);
  }
  return name + ': ' + pins.join(', ');
});
return { file: clean.join('\n'), count: clean.length };

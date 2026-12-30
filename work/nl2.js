await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(()=>{});
const t = String(await eda.sch_Netlist.getNetlist('Protel2'));
const i = t.indexOf('(\r\n');
const tail = i>=0 ? t.slice(i) : '(none)';
// 只返回网络块
const blocks = tail.split('(\r\n').filter(b=>b.includes('U1-'));
return blocks.map(b=>b.replace(/\r\n/g,' ').replace(/\s+/g,' ').trim()).join('\n');

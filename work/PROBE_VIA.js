const U=39.3700787, PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
const vs=(await eda.pcb_PrimitiveVia.getAll())||[];
const v=vs.find(q=>Math.abs(q.x/U-3)<0.05&&Math.abs(q.y/U-10)<0.05);
const o={}; if(v) for(const k in v){ const t=typeof v[k]; if(t!=='object'&&t!=='function') o[k]=v[k]; }
const all=vs.map(q=>({x:+(q.x/U).toFixed(1),y:+(q.y/U).toFixed(1),net:q.net}));
const inImg=all.filter(q=>q.x>=1.9&&q.x<=30.4&&q.y>=0&&q.y<=12.1);
return {v:o,keys:v?Object.keys(v):null,inImg};

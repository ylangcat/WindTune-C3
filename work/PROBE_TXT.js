const U=39.3700787, PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
const all=(await eda.pcb_PrimitiveString.getAll())||[];
const out=[];
for(const s of all){
  if(!['TIANYI FM · C3','WindTune C3','FM 88–108 MHz','华夏风韵，洛水天依','100nF','84'].includes(s.text) && !(s.text.startsWith('华夏')||s.text.startsWith('TIANYI')||s.text.startsWith('Wind')||s.text.startsWith('FM 88'))) continue;
  const o={};
  for(const k in s){ const t=typeof s[k]; if(t!=='object'&&t!=='function') o[k]=s[k]; }
  out.push(o);
}
let proto={}; try{ proto.m=Object.getOwnPropertyNames(Object.getPrototypeOf(eda.pcb_PrimitiveString)); }catch(e){}
return {out,proto};

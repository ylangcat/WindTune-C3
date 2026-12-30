const U=39.3700787, PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
const all=(await eda.pcb_PrimitiveString.getAll())||[];
const pick=all.filter(s=>['TIANYI FM · C3','FM 88–108 MHz','WindTune C3','SS34','100nF'].includes(s.text) && (s.layer===5 || s.text!=='100nF' || Math.abs(s.x/U-32.26)<1));
return pick.map(s=>{ const o={}; for(const k in s){ if(typeof s[k]!=='object') o[k]=s[k]; } return o; });

const names=[];
let o = eda.pcb_Document;
while (o && o !== Object.prototype) { names.push(...Object.getOwnPropertyNames(o)); o = Object.getPrototypeOf(o); }
const docNames=[];
let d = eda.dmt_EditorControl;
while (d && d !== Object.prototype) { docNames.push(...Object.getOwnPropertyNames(d)); d = Object.getPrototypeOf(d); }
return { pcbDoc:[...new Set(names)].filter(k=>k!=='constructor'), editor:[...new Set(docNames)].filter(k=>k!=='constructor') };

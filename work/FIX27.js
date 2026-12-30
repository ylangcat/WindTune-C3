const M=39.3700787, PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB); await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,400));
const out={steps:[]};
// delete corrupt lines
try{ await eda.pcb_PrimitiveLine.delete(['339f7efe7b6fb121','5bb823921167c434']); out.steps.push('delCorrupt ok'); }catch(e){ out.steps.push('delCorrupt ERR '+String(e).slice(0,100)); }
await new Promise(r=>setTimeout(r,300));
const target=[
 ['VBAT_SENSE',1,39.5,36.0,39.5,33.2,0.51],
 ['VBAT_SENSE',1,39.5,33.2,39.5,32.4,0.51],
 ['VBAT_SENSE',1,39.5,32.4,38.5,31.4,0.51],
 ['VBAT_SENSE',1,38.5,31.4,38.5,30.4,0.51],
 ['GND',1,37.5,33.2,37.2,33.2,0.25],
 ['GND',1,37.2,33.2,37.2,29.0,0.25],
 ['GND',1,21.3,29.0,37.2,29.0,0.25],
 ['GND',1,37.2,29.0,40.5,29.0,0.25],
];
for(const s of target){
  let r=null, err=null;
  try{ r=await eda.pcb_PrimitiveLine.create(s[0],s[1],s[2]*M,s[3]*M,s[4]*M,s[5]*M,s[6]*M,false); }catch(e){ err=String(e).slice(0,150); }
  await new Promise(r=>setTimeout(r,250));
  out.steps.push({s:s[0]+' ('+s[2]+','+s[3]+')-('+s[4]+','+s[5]+')',ret:r?JSON.stringify(r).slice(0,80):null,err});
}
// readback region lines
const ls=await eda.pcb_PrimitiveLine.getAll()||[];
out.n=ls.length;
out.reg=ls.filter(l=>['VBAT_SENSE','GND','VBAT','+5V'].includes(l.net)&&Math.abs(l.lineWidth/M)<1.2).filter(l=>{
  const x1=l.startX/M,y1=l.startY/M,x2=l.endX/M,y2=l.endY/M;
  return (x1>=20&&x1<=56&&y1>=24&&y1<=38)||(x2>=20&&x2<=56&&y2>=24&&y2<=38);
}).map(l=>({net:l.net,L:l.layer,a:[+(l.startX/M).toFixed(2),+(l.startY/M).toFixed(2)],b:[+(l.endX/M).toFixed(2),+(l.endY/M).toFixed(2)],w:+(l.lineWidth/M).toFixed(2)}));
out.weird=ls.filter(l=>l.lineWidth/M>1.2||l.lineWidth/M<0.2).map(l=>({net:l.net,w:l.lineWidth/M,a:[l.startX/M,l.startY/M],b:[l.endX/M,l.endY/M]}));
return out;

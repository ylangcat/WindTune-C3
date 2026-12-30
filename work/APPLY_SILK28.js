const ops={"DES": {"J1": [2.55, 37.85], "D1": [17.3, 38.95], "SW1": [6.35, 18.8], "U5": [13.3, 54.55], "C25": [14.22, 34.35], "C6": [20.0, 30.15], "C22": [48.5, 31.65], "U6": [25.5, 27.65], "SW2": [45.3, 17.6], "SW3": [58.0, 20.95], "R4": [57.0, 11.55], "R5": [63.5, 11.55], "R6": [70.0, 11.55], "C18": [57.0, 6.35], "C19": [63.5, 6.35], "C20": [70.0, 6.35], "U1": [56.0, 62.2], "U4": [44.6, 63.65], "C26": [35.8, 62.35], "R1": [73.15, 56.3], "R2": [73.15, 53.7], "C3": [73.15, 51.1], "R3": [73.15, 48.5], "C4": [73.15, 45.9], "R7": [38.5, 37.45], "R8": [35.4, 33.8], "C21": [42.45, 30.75], "C7": [42.45, 27.95], "C23": [59.95, 67.05], "C24": [88.1, 54.1], "D2": [90.5, 56.1], "U7": [65.4, 63.9], "U2": [81.3, 44.6], "C1": [89.3, 36.95], "C2": [89.3, 40.05], "R9": [98.92, 14.5], "R10": [98.92, 18.0], "J3": [94.0, 49.5], "C5": [87.9, 4.5], "C8": [82.9, 4.5]}, "STR": [{"t": "WindTune C3", "x": 1.8, "y": 66.05, "fs": 3.0, "lw": 0.2, "L": 3, "rot": 0}, {"t": "FM 88–108 MHz", "x": 1.6, "y": 62.1, "fs": 2.6, "lw": 0.18, "L": 3, "rot": 0}, {"t": "华夏风韵，洛水天依", "x": 1.4, "y": 58.5, "fs": 2.6, "lw": 0.18, "L": 3, "rot": 0}, {"t": "TIANYI FM · C3", "x": 15.5, "y": 0.55, "fs": 2.6, "lw": 0.2, "L": 3, "rot": 0}, {"t": "+", "x": 4.95, "y": 36.0, "fs": 0.66, "lw": 0.13, "L": 3, "rot": 0}, {"t": "NEG", "x": 7.03, "y": 36.0, "fs": 0.55, "lw": 0.1, "L": 3, "rot": 0}, {"t": "BAT 3.7V", "x": 4.95, "y": 33.9, "fs": 0.66, "lw": 0.13, "L": 3, "rot": 0}, {"t": "K", "x": 15.95, "y": 38.05, "fs": 0.7, "lw": 0.13, "L": 3, "rot": 0}, {"t": "PWR", "x": 5.55, "y": 17.0, "fs": 0.76, "lw": 0.13, "L": 3, "rot": 0}, {"t": "TP4056", "x": 15.4, "y": 54.05, "fs": 1.0, "lw": 0.15, "L": 3, "rot": 0}, {"t": "USB-C", "x": 2.3, "y": 46.0, "fs": 0.66, "lw": 0.13, "L": 3, "rot": 90}, {"t": "OUT+", "x": 23.2, "y": 55.62, "fs": 0.55, "lw": 0.1, "L": 3, "rot": 0}, {"t": "BAT+", "x": 23.4, "y": 52.45, "fs": 0.55, "lw": 0.1, "L": 3, "rot": 0}, {"t": "BAT-", "x": 23.4, "y": 44.43, "fs": 0.55, "lw": 0.1, "L": 3, "rot": 0}, {"t": "OUT-", "x": 23.4, "y": 41.26, "fs": 0.55, "lw": 0.1, "L": 3, "rot": 0}, {"t": "SS34", "x": 23.95, "y": 37.05, "fs": 0.8, "lw": 0.13, "L": 3, "rot": 0}, {"t": "100uF", "x": 17.0, "y": 31.3, "fs": 0.8, "lw": 0.13, "L": 3, "rot": 0}, {"t": "10uF", "x": 22.15, "y": 28.3, "fs": 0.8, "lw": 0.13, "L": 3, "rot": 0}, {"t": "VIN", "x": 12.6, "y": 25.0, "fs": 0.66, "lw": 0.13, "L": 3, "rot": 0}, {"t": "OUT", "x": 36.85, "y": 25.0, "fs": 0.66, "lw": 0.13, "L": 3, "rot": 0}, {"t": "GND", "x": 15.1, "y": 9.0, "fs": 0.66, "lw": 0.13, "L": 3, "rot": 0}, {"t": "GND", "x": 33.9, "y": 9.0, "fs": 0.66, "lw": 0.13, "L": 3, "rot": 0}, {"t": "SX1308", "x": 23.7, "y": 8.95, "fs": 1.0, "lw": 0.15, "L": 3, "rot": 0}, {"t": "10uF", "x": 42.05, "y": 26.65, "fs": 0.8, "lw": 0.13, "L": 3, "rot": 0}, {"t": "100uF", "x": 46.15, "y": 25.8, "fs": 0.8, "lw": 0.13, "L": 3, "rot": 0}, {"t": "10kΩ", "x": 55.92, "y": 7.55, "fs": 0.75, "lw": 0.13, "L": 3, "rot": 0}, {"t": "100nF", "x": 55.65, "y": 2.55, "fs": 0.75, "lw": 0.13, "L": 3, "rot": 0}, {"t": "10kΩ", "x": 62.42, "y": 7.55, "fs": 0.75, "lw": 0.13, "L": 3, "rot": 0}, {"t": "100nF", "x": 62.15, "y": 2.55, "fs": 0.75, "lw": 0.13, "L": 3, "rot": 0}, {"t": "10kΩ", "x": 68.92, "y": 7.55, "fs": 0.75, "lw": 0.13, "L": 3, "rot": 0}, {"t": "100nF", "x": 68.65, "y": 2.55, "fs": 0.75, "lw": 0.13, "L": 3, "rot": 0}, {"t": "ENC", "x": 41.0, "y": 17.55, "fs": 0.9, "lw": 0.15, "L": 3, "rot": 0}, {"t": "KEY", "x": 57.65, "y": 22.2, "fs": 0.86, "lw": 0.13, "L": 3, "rot": 0}, {"t": "PAM8403", "x": 77.45, "y": 30.0, "fs": 0.86, "lw": 0.15, "L": 3, "rot": 0}, {"t": "ESP32-C3", "x": 52.7, "y": 63.2, "fs": 1.0, "lw": 0.15, "L": 3, "rot": 0}, {"t": "OLED", "x": 37.4, "y": 66.45, "fs": 0.9, "lw": 0.15, "L": 3, "rot": 0}, {"t": "GND", "x": 34.0, "y": 65.55, "fs": 0.55, "lw": 0.1, "L": 3, "rot": 0}, {"t": "+3V3", "x": 35.95, "y": 65.55, "fs": 0.55, "lw": 0.1, "L": 3, "rot": 0}, {"t": "SCL", "x": 39.35, "y": 65.55, "fs": 0.55, "lw": 0.1, "L": 3, "rot": 0}, {"t": "SDA", "x": 41.85, "y": 65.55, "fs": 0.55, "lw": 0.1, "L": 3, "rot": 0}, {"t": "100nF", "x": 33.85, "y": 59.2, "fs": 0.8, "lw": 0.13, "L": 3, "rot": 0}, {"t": "10kΩ", "x": 72.258, "y": 55.0, "fs": 0.8, "lw": 0.13, "L": 3, "rot": 0}, {"t": "10kΩ", "x": 72.258, "y": 52.4, "fs": 0.8, "lw": 0.13, "L": 3, "rot": 0}, {"t": "100nF", "x": 71.91, "y": 49.8, "fs": 0.8, "lw": 0.13, "L": 3, "rot": 0}, {"t": "330Ω", "x": 72.258, "y": 47.2, "fs": 0.8, "lw": 0.13, "L": 3, "rot": 0}, {"t": "100nF", "x": 71.91, "y": 44.6, "fs": 0.8, "lw": 0.13, "L": 3, "rot": 0}, {"t": "100kΩ", "x": 32.55, "y": 35.6, "fs": 0.8, "lw": 0.13, "L": 3, "rot": 0}, {"t": "100kΩ", "x": 32.55, "y": 32.45, "fs": 0.8, "lw": 0.13, "L": 3, "rot": 0}, {"t": "100nF", "x": 42.05, "y": 29.45, "fs": 0.8, "lw": 0.13, "L": 3, "rot": 0}, {"t": "74AHCT125", "x": 70.9, "y": 57.9, "fs": 0.9, "lw": 0.15, "L": 3, "rot": 0}, {"t": "100nF", "x": 62.15, "y": 68.65, "fs": 0.75, "lw": 0.13, "L": 3, "rot": 0}, {"t": "WS2812B", "x": 86.9, "y": 62.75, "fs": 0.86, "lw": 0.15, "L": 3, "rot": 0}, {"t": "DIN", "x": 86.0, "y": 56.55, "fs": 0.6, "lw": 0.1, "L": 3, "rot": 0}, {"t": "100nF", "x": 90.15, "y": 52.25, "fs": 0.8, "lw": 0.13, "L": 3, "rot": 0}, {"t": "RDA5807", "x": 78.5, "y": 45.65, "fs": 0.9, "lw": 0.15, "L": 3, "rot": 0}, {"t": "1uF", "x": 91.85, "y": 35.25, "fs": 0.75, "lw": 0.13, "L": 3, "rot": 0}, {"t": "1uF", "x": 91.85, "y": 38.55, "fs": 0.75, "lw": 0.13, "L": 3, "rot": 0}, {"t": "10kΩ", "x": 94.7, "y": 12.4, "fs": 0.75, "lw": 0.13, "L": 3, "rot": 0}, {"t": "10kΩ", "x": 94.7, "y": 15.95, "fs": 0.75, "lw": 0.13, "L": 3, "rot": 0}, {"t": "U3", "x": 73.6, "y": 17.6, "fs": 0.7, "lw": 0.1, "L": 3, "rot": 0}, {"t": "L-", "x": 74.75, "y": 28.6, "fs": 0.62, "lw": 0.1, "L": 3, "rot": 0}, {"t": "L+", "x": 77.4, "y": 28.6, "fs": 0.62, "lw": 0.1, "L": 3, "rot": 0}, {"t": "R+", "x": 87.8, "y": 28.6, "fs": 0.62, "lw": 0.1, "L": 3, "rot": 0}, {"t": "R-", "x": 90.45, "y": 28.6, "fs": 0.62, "lw": 0.1, "L": 3, "rot": 0}, {"t": "SPK 4-8Ω", "x": 80.2, "y": 28.6, "fs": 0.62, "lw": 0.1, "L": 3, "rot": 0}, {"t": "L-IN", "x": 75.01, "y": 10.3, "fs": 0.62, "lw": 0.1, "L": 4, "rot": 0}, {"t": "GND", "x": 77.61, "y": 10.3, "fs": 0.62, "lw": 0.1, "L": 4, "rot": 0}, {"t": "R-IN", "x": 80.27, "y": 10.3, "fs": 0.62, "lw": 0.1, "L": 4, "rot": 0}, {"t": "5V+", "x": 88.53, "y": 10.3, "fs": 0.62, "lw": 0.1, "L": 4, "rot": 0}, {"t": "5V-", "x": 91.25, "y": 10.3, "fs": 0.62, "lw": 0.1, "L": 4, "rot": 0}, {"t": "ANT", "x": 93.15, "y": 51.0, "fs": 0.66, "lw": 0.13, "L": 3, "rot": 0}, {"t": "100nF", "x": 83.85, "y": 2.35, "fs": 0.75, "lw": 0.13, "L": 3, "rot": 0}, {"t": "100nF", "x": 78.85, "y": 2.35, "fs": 0.75, "lw": 0.13, "L": 3, "rot": 0}]};

const M=39.3700787, PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB); await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,400));
const out={steps:[]};
// 1) rebuild all strings
let olds=await eda.pcb_PrimitiveString.getAll()||[];
let deleted=0, derr=[];
for(const s of olds){
  try{ await eda.pcb_PrimitiveString.delete(s.primitiveId); deleted++; }catch(e){ derr.push(String(e).slice(0,40)); }
}
out.steps.push('delStrings '+deleted+'/'+olds.length+' '+derr.slice(0,2).join('|'));
await new Promise(r=>setTimeout(r,500));
let sok=0, serr=[];
for(const s of ops.STR){
  try{
    await eda.pcb_PrimitiveString.create(s.L,s.x*M,s.y*M,s.t,'default',s.fs*M,s.lw*M,3,s.rot||0,false,0,false,false);
    sok++;
  }catch(e){ serr.push(s.t+':'+String(e).slice(0,40)); }
  if(sok%5===0) await new Promise(r=>setTimeout(r,60));
}
await new Promise(r=>setTimeout(r,600));
const nowStrs=await eda.pcb_PrimitiveString.getAll()||[];
out.steps.push('newStrings '+nowStrs.length+'/'+ops.STR.length+' err='+serr.slice(0,3).join('|'));
// 2) designators: set all to rotation 0 and new positions
const comps=await eda.pcb_PrimitiveComponent.getAll()||[];
const attrs=await eda.pcb_PrimitiveAttribute.getAll()||[];
let dok=0, derr2=[], missing=[];
for(const c of comps){
  const p=ops.DES[c.designator]; if(!p){ missing.push(c.designator); continue; }
  const da=attrs.find(a=>a.parentPrimitiveId===c.primitiveId&&a.key==='Designator');
  if(!da){ missing.push(c.designator+'*'); continue; }
  try{
    await eda.pcb_PrimitiveAttribute.modify(da.primitiveId,{x:p[0]*M,y:p[1]*M,fontSize:0.7*M,lineWidth:0.1*M,rotation:0});
    dok++;
  }catch(e){ derr2.push(c.designator+':'+String(e).slice(0,50)); }
  await new Promise(r=>setTimeout(r,40));
}
out.steps.push('des '+dok+'/'+comps.length+' missing='+missing.join(',')+' err='+derr2.slice(0,3).join('|'));
await new Promise(r=>setTimeout(r,500));
// 3) readback
const attrs2=await eda.pcb_PrimitiveAttribute.getAll()||[];
const comps2=await eda.pcb_PrimitiveComponent.getAll()||[];
out.rotBad=[]; out.desPos={};
for(const c of comps2){
  const da=attrs2.find(a=>a.parentPrimitiveId===c.primitiveId&&a.key==='Designator');
  if(!da) continue;
  if((da.rotation||0)!==0) out.rotBad.push(c.designator+':'+da.rotation);
  out.desPos[c.designator]=[+(da.x/M).toFixed(2),+(da.y/M).toFixed(2),da.rotation||0];
}
const strs2=await eda.pcb_PrimitiveString.getAll()||[];
out.strCount=strs2.length; out.bottom=strs2.filter(s=>s.layer===4).map(s=>[s.text,+(s.x/M).toFixed(1),+(s.y/M).toFixed(1)]);
out.plus=[strs2.filter(s=>s.layer===3&&s.text==='+').map(s=>[+(s.x/M).toFixed(2),+(s.y/M).toFixed(2)])];
out.sampleStrs=strs2.filter(s=>['ESP32-C3','100kΩ','100nF','10kΩ','1uF','100uF','10uF'].includes(s.text)&&s.layer===3).map(s=>[s.text,+(s.x/M).toFixed(2),+(s.y/M).toFixed(2)]).slice(0,25);
// 4) save & drc
try{ const dr=await eda.pcb_Drc.checkDetailed({includeGroups:false}); out.drc=dr.totalCount; out.drcRules=(dr.violations||[]).map(v=>v.ruleName+'/'+v.errorType); }catch(e){ out.drcERR=String(e).slice(0,120); }
try{ await eda.pcb_Document.save(); out.saved=true; }catch(e){ out.saved=String(e).slice(0,100); }
out.counts={comps:comps2.length,pads:(await eda.pcb_PrimitivePad.getAll()||[]).length,lines:(await eda.pcb_PrimitiveLine.getAll()||[]).length,strs:strs2.length};
return out;

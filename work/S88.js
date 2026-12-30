const U=39.3700787;
const ITEMS=[[3, 5.08, 36.58, "+", 0.66, 0.13, 0], [3, 7.62, 36.58, "-", 0.66, 0.13, 0], [3, 6.35, 33.78, "BAT 3.7V", 0.66, 0.13, 0], [3, 9.15, 35.78, "SS34", 0.76, 0.13, 0], [3, 6.35, 16.26, "PWR", 0.76, 0.13, 0], [3, 2.41, 48.26, "USB-C", 0.66, 0.13, 90], [3, 16.51, 58.93, "TP4056", 1.02, 0.13, 0], [3, 14.63, 11.18, "OUT", 0.71, 0.13, 0], [3, 33.63, 11.18, "VIN", 0.71, 0.13, 0], [3, 14.63, 29.46, "GND", 0.71, 0.13, 0], [3, 33.63, 29.46, "GND", 0.71, 0.13, 0], [3, 24.13, 32.0, "SX1308", 1.02, 0.13, 0], [3, 38.1, 58.42, "OLED", 0.91, 0.13, 0], [3, 44.45, 17.78, "ENC", 0.91, 0.13, 0], [3, 55.88, 24.89, "KEY", 0.86, 0.13, 0], [3, 57.15, 62.23, "ESP32-C3", 1.02, 0.13, 0], [3, 80.01, 46.48, "RDA5807", 1.02, 0.13, 0], [3, 68.45, 62.23, "74AHCT125", 0.91, 0.13, 0], [3, 93.98, 62.23, "WS2812B", 0.86, 0.13, 0], [3, 80.01, 29.84, "PAM8403", 0.86, 0.13, 0], [3, 66.0, 40.3, "SPK 4-8R", 0.66, 0.13, 0], [3, 62.291, 37.3, "L+", 0.66, 0.13, 0], [3, 64.79, 37.3, "L-", 0.66, 0.13, 0], [3, 67.29, 37.3, "R+", 0.66, 0.13, 0], [3, 69.789, 37.3, "R-", 0.66, 0.13, 0], [3, 89.41, 57.66, "DIN", 0.56, 0.13, 0], [3, 73.25, 29.05, "U3", 0.7, 0.1, 0], [3, 94.0, 50.95, "ANT", 0.66, 0.13, 0], [4, 75.006, 10.3, "L-IN", 0.62, 0.1, 0], [4, 77.605, 10.3, "GND", 0.62, 0.1, 0], [4, 80.274, 10.3, "R-IN", 0.62, 0.1, 0], [4, 88.534, 10.3, "5V+", 0.62, 0.1, 0], [4, 91.255, 10.3, "5V-", 0.62, 0.1, 0]];

const log=[],err=[];
let olds=await eda.pcb_PrimitiveString.getAll();
log.push('old '+olds.length);
for(const s of olds){
  try{ await eda.pcb_PrimitiveString.delete(s.primitiveId); }catch(e){ err.push('del '+s.text+': '+String(e&&e.message||e).slice(0,50)); }
  await new Promise(z=>setTimeout(z,45));
}
await new Promise(z=>setTimeout(z,600));
log.push('left '+(await eda.pcb_PrimitiveString.getAll()).length);
let n=0;
for(const [lay,x,y,t,fs,lw,rot] of ITEMS){
  try{ await eda.pcb_PrimitiveString.create(lay, x*U, y*U, t, 'default', fs*U, lw*U, 5, rot||0, false, 0, false, false); n++; }
  catch(e){ err.push('mk '+t+': '+String(e&&e.message||e).slice(0,60)); }
  await new Promise(z=>setTimeout(z,45));
}
await new Promise(z=>setTimeout(z,500));
const all=await eda.pcb_PrimitiveString.getAll();
await eda.pcb_Document.save();
return {log,err,created:n,total:all.length,L3:all.filter(s=>s.layer===3).length,L4:all.filter(s=>s.layer===4).length};

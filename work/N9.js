const M=39.3700787, X=v=>v*M;
const log=[], err=[];
// ---- 1) 重建被 SMA 底座夹住的那条 +5V 主干（0.25 -> 0.8，45 度斜接绕开 J3.1/J3.2） ----
const OLD='2a0ccf16b44decca';
const P=[[89.9142,51.3589,88.6000,50.0447],[88.6000,50.0447,88.6000,30.8284],[88.6000,30.8284,89.9142,29.5142]];
for(const s of P){
  try{ await eda.pcb_PrimitiveLine.create('+5V',2,X(s[0]),X(s[1]),X(s[2]),X(s[3]),X(0.8)); log.push('new '+s.join(',')); }
  catch(e){ err.push({new:s.join(','),e:String(e).slice(0,80)}); }
}
try{ await eda.pcb_PrimitiveLine.delete(OLD); log.push('del old 0.25'); }
catch(e){ err.push({del:OLD,e:String(e).slice(0,80)}); }
// ---- 2) 其余电源线加宽到几何允许上限 ----
const PLAN=[{"id": "1e14a3b315187abf", "net": "GND", "now": 0.254, "next": 0.296}, {"id": "e5878fd0d6143bbc", "net": "GND", "now": 0.42, "next": 0.486}, {"id": "12d2dff6b5395110", "net": "+3V3", "now": 0.406, "next": 0.49}, {"id": "bd124eb0e0f506ef", "net": "GND", "now": 0.319, "next": 0.366}, {"id": "478bc25b20c36255", "net": "GND", "now": 0.365, "next": 0.431}, {"id": "469d3a3fcea31d7b", "net": "+5V", "now": 0.523, "next": 0.71}, {"id": "6acacf511fe61376", "net": "+5V", "now": 0.375, "next": 0.446}, {"id": "5e42d5b2f3c0974c", "net": "+5V", "now": 0.469, "next": 0.58}, {"id": "ed0ca5d703e636d1", "net": "GND", "now": 0.323, "next": 0.492}, {"id": "ec5bd5f9921bf63c", "net": "GND", "now": 0.328, "next": 0.378}, {"id": "fdfab21594bc23b3", "net": "GND", "now": 0.42, "next": 0.542}, {"id": "629e2d7593d1950f", "net": "GND", "now": 0.42, "next": 0.542}, {"id": "4268ade3762965b1", "net": "+5V", "now": 0.327, "next": 0.583}, {"id": "f719cd58210f0b8f", "net": "+3V3", "now": 0.402, "next": 0.485}, {"id": "58c0700cba8f6a17", "net": "GND", "now": 0.339, "next": 0.396}, {"id": "21274fe27c927aea", "net": "+5V", "now": 0.365, "next": 0.432}, {"id": "aea12f91ee07940e", "net": "+3V3", "now": 0.49, "next": 0.592}, {"id": "f2da7971490775ee", "net": "+5V", "now": 0.481, "next": 0.583}];
for(const p of PLAN){
  try{ await eda.pcb_PrimitiveLine.modify(p.id,{lineWidth:p.next*M}); log.push(p.net+' '+p.now+'->'+p.next); }
  catch(e){ err.push({id:p.id,e:String(e).slice(0,60)}); }
}
const chk=(await eda.pcb_PrimitiveLine.getAll());
const span={};
for(const l of chk){ if(!/^(\+5V|\+3V3|GND)$/.test(l.net||'')) continue;
  const k=l.net; const w=+(l.lineWidth/M).toFixed(3);
  span[k]=span[k]||{}; span[k][w]=(span[k][w]||0)+1; }
return {n:chk.length, log, err, span};

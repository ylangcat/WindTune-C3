const MIL = 39.3700787;
const lines = await eda.pcb_PrimitiveLine.getAll();
const PWR = ['VBAT','BAT_NEG','VBAT_PROT','D_SW','VSYS','+5V','+3V3'];
const AUD = ['SPK_L+','SPK_L-','SPK_R+','SPK_R-'];
const res = { pwr:{}, aud:{}, gnd:null };
for (const k of PWR.concat(AUD)) {
  const segs = lines.filter(l=>l.net===k).map(l=>({
    id:l.primitiveId, L:l.layer, w:Math.round(l.lineWidth*10)/10,
    len:+(Math.hypot(l.endX-l.startX,l.endY-l.startY)/MIL).toFixed(1),
    a:[+(l.startX/MIL).toFixed(1), +(l.startY/MIL).toFixed(1)],
    b:[+(l.endX/MIL).toFixed(1), +(l.endY/MIL).toFixed(1)]
  })).sort((p,q)=>q.len-p.len);
  const obj = { n:segs.length, totalLen:+segs.reduce((s,x)=>s+x.len,0).toFixed(1),
    widths:[...new Set(segs.map(s=>s.w))].sort((a,b)=>a-b),
    thinLong: segs.filter(s=>s.w<=10.5 && s.len>=4) };
  if (PWR.includes(k)) res.pwr[k]=obj; else res.aud[k]=obj;
}
// GND 主干（只取长度>=8mm 的）
const g = lines.filter(l=>l.net==='GND').map(l=>({
  id:l.primitiveId, L:l.layer, w:Math.round(l.lineWidth*10)/10,
  len:+(Math.hypot(l.endX-l.startX,l.endY-l.startY)/MIL).toFixed(1),
  a:[+(l.startX/MIL).toFixed(1), +(l.startY/MIL).toFixed(1)],
  b:[+(l.endX/MIL).toFixed(1), +(l.endY/MIL).toFixed(1)]
})).filter(s=>s.len>=8).sort((p,q)=>p.w-q.w);
res.gnd = { n:g.length, list:g.slice(0,14) };
return res;

const M=39.3700787;
const FS=0.70*M, LW=0.10*M;
const PLAN=[{"d": "C1", "x": 90.17, "y": 39.469, "cost": 0.33, "dir": [0, -1], "gap": 0.55, "w": 0.97}, {"d": "R1", "x": 71.12, "y": 48.578, "cost": 0.33, "dir": [0, 1], "gap": 0.55, "w": 0.97}, {"d": "U7", "x": 89.413, "y": 62.23, "cost": 0.01, "dir": [1, 0], "gap": 0.3, "w": 0.97}];
const log=[];
for(const p of PLAN){
  try{ const t=await eda.pcb_PrimitiveString.create(3, p.x*M, p.y*M, p.d, 'default', FS, LW, 5, 0, false, 0, false, false);
    log.push(p.d+' -> '+(t&&t.getState_PrimitiveId?t.getState_PrimitiveId():JSON.stringify(t).slice(0,80))); }
  catch(e){ log.push(p.d+' ERR '+String(e).slice(0,100)); }
  await new Promise(z=>setTimeout(z,200));
}
const chk=(await eda.pcb_PrimitiveString.getAll()).filter(s=>s.text==='C1'||s.text==='R1'||s.text==='U7');
return {log, chk:chk.map(s=>({t:s.text,id:s.primitiveId,L:s.layer,fs:s.fontSize,lw:s.lineWidth,al:s.alignMode}))};

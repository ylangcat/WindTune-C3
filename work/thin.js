const U = 39.3700787, mm = v => +(v/U).toFixed(2), mil = v => Math.round(v);
const lines = await eda.pcb_PrimitiveLine.getAll();
const want = ['+5V','VSYS','D_SW','VBAT','VBAT_PROT','SPK_L+','SPK_L-','SPK_R+','SPK_R-','PAM_L','PAM_R','MONO','BAT_NEG'];
const out = {};
for (const k of want) {
  out[k] = lines.filter(l=>l.net===k).map(l=>({
    w: mil(l.lineWidth), L: l.layer,
    len: +((Math.hypot(l.endX-l.startX, l.endY-l.startY))/U).toFixed(1),
    a:[mm(l.startX),mm(l.startY)], b:[mm(l.endX),mm(l.endY)], id:l.primitiveId
  })).sort((p,q)=>p.w-q.w);
}
// U3 焊盘
const u3 = (await eda.pcb_PrimitiveComponent.getAll()).find(c=>c.designator==='U3');
let u3p=[]; try { const ps = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(u3.primitiveId); u3p = ps.map(p=>({n:String(p.padNumber), net:p.net, x:mm(p.x), y:mm(p.y)})); } catch(e){}
// U6 焊盘
const u6 = (await eda.pcb_PrimitiveComponent.getAll()).find(c=>c.designator==='U6');
let u6p=[]; try { const ps = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(u6.primitiveId); u6p = ps.map(p=>({n:String(p.padNumber), net:p.net, x:mm(p.x), y:mm(p.y)})); } catch(e){}
return { segs: out, u3: u3p, u6: u6p };

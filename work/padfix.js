const pads=await eda.pcb_PrimitivePad.getAll();
const ell = pads.filter(p=>Array.isArray(p.pad)&&p.pad[0]==='ELLIPSE'&&p.pad[1]>=1).slice(0,3).map(p=>p.pad);
const oval = pads.filter(p=>Array.isArray(p.pad)&&p.pad[0]==='OVAL').slice(0,2).map(p=>p.pad);
// 尝试修一个
const t = pads.find(p=>p.primitiveId==='bf26f3e942faeb8dpad2');
let modRes=null;
try{ modRes = await eda.pcb_PrimitivePad.modify('bf26f3e942faeb8dpad2', {pad:['ELLIPSE',66.9,66.9]}); }catch(e){ modRes=String(e).slice(0,200); }
await new Promise(r=>setTimeout(r,600));
const after = (await eda.pcb_PrimitivePad.getAll()).find(p=>p.primitiveId==='bf26f3e942faeb8dpad2');
return {ell, oval, before:t&&t.pad, modRes:modRes===undefined?'void':modRes, after:after&&after.pad};

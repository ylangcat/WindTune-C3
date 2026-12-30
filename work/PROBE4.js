const out={keys:Object.keys(eda.pcb_MathPolygon||{})};
try{ out.sig=String(eda.pcb_MathPolygon.createPolygon).slice(0,500); }catch(e){ out.e=String(e); }
const tries={};
// try raw flat polygon format
try{ const p=await eda.pcb_MathPolygon.createPolygon({polygon:[0,0,'L',0,100,100,100,100,0,0,0]}); tries.flat={ok:!!p, t:typeof p, s:JSON.stringify(p).slice(0,200)}; }catch(e){ tries.flat=String(e).slice(0,200); }
try{ const p=await eda.pcb_MathPolygon.createPolygon([[0,0],[100,0],[100,100],[0,100]]); tries.arr={ok:!!p, t:typeof p, s:JSON.stringify(p).slice(0,200)}; }catch(e){ tries.arr=String(e).slice(0,200); }
out.tries=tries;
return out;

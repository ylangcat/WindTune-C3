const U=39.3700787, mm=v=>+(v/U).toFixed(2);
const out={};
try{ out.pours=(await eda.pcb_PrimitivePour.getAll()).map(p=>({id:p.primitiveId,net:p.net,layer:p.layer,poly:p.complexPolygon&&p.complexPolygon.polygon})); }catch(e){ out.pe=String(e).slice(0,80); }
try{ const pd=await eda.pcb_PrimitivePoured.getAll(); out.poured=pd.length; out.pouredInfo=pd.slice(0,3).map(x=>({id:x.primitiveId,layer:x.layer,net:x.net||''})); }catch(e){ out.pde=String(e).slice(0,80); }
try{ out.regions=(await eda.pcb_PrimitiveRegion.getAll()).map(z=>({id:z.primitiveId,layer:z.layer,rt:JSON.stringify(z.ruleType),poly:z.complexPolygon&&z.complexPolygon.polygon})); }catch(e){}
// J2 焊盘层
const pads=await eda.pcb_PrimitivePad.getAll();
out.j2=pads.filter(p=>(p.primitiveId||'').indexOf('6')===0&&p.net&&/^SPK/.test(p.net)).map(p=>({id:p.primitiveId,n:p.padNumber,layer:p.layer,x:mm(p.x),y:mm(p.y),net:p.net}));
out.u3padLayer=(pads.find(p=>p.primitiveId==='bf26f3e942faeb8dpad5')||{}).layer;
return out;

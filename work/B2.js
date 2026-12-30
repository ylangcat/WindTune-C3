const U=39.3700787, mm=v=>+(v/U).toFixed(3);
let pins=[];
try{ pins=await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId('bf26f3e942faeb8d'); }catch(e){ return {err:String(e).slice(0,120)}; }
return {n:pins.length, pins:pins.map(p=>({id:p.primitiveId,num:String(p.padNumber),x:mm(p.x),y:mm(p.y),net:p.net||'',keys:Object.keys(p).slice(0,12)}))};

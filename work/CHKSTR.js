const s=await eda.pcb_PrimitiveString.getAll();
const M=39.3700787;
return {n:s.length, L3:s.filter(x=>x.layer===3).length, L4:s.filter(x=>x.layer===4).length, sample:s.slice(0,4).map(x=>x.text+'@'+(x.x/M).toFixed(2)+','+(x.y/M).toFixed(2))};
